"""Runs an adapter on a page and turns its facts into evidence-backed values (SPEC §5, §8)."""

import hashlib
import inspect
import re
from dataclasses import dataclass, replace
from datetime import datetime
from types import ModuleType

from pydantic import ValidationError

from builders import CREDITS_RE, ZERO_TUITION_RE
from facts import EXCERPT_MAX_WORDS, SCHOLARSHIP_FIELD, ExtractionError, Fact, ProgrammeEntry, ScholarshipEntry
from models import CURRENCIES, PERCENT_MAX, FieldEvidence, VerificationStatus
from page import Page, squash
from parsing import MONTHS, parse_duration_months, parse_duration_range

MAX_TUITION = 1_000_000
DISCONTINUED_RE = re.compile(r"\b(discontinued|no longer (?:offered|available|accepting applications))\b", re.I)
DISCONTINUED_SCAN_LINES = 60
DISCONTINUED_MAX_LINE = 160
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


@dataclass(frozen=True)
class Evidenced:
    fact: Fact
    evidence: FieldEvidence


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def evidence_path(fact: Fact) -> str:
    if fact.field == "duration_range":
        return "duration_months"
    if fact.field == "tuition":
        return "tuition_raw"
    if fact.field == "tuition_range":
        return "tuition_range_min"
    if fact.field == "other_fee":
        return f"other_fees.{slug(fact.value['label'])}"
    if fact.field == SCHOLARSHIP_FIELD:
        key = next(iter(fact.value))
        return f"scholarship.deadlines.{fact.value[key][0]['date']}" if key == "deadlines" else f"scholarship.{key}"
    if fact.field == "intake":
        key = next(k for k in fact.value if k != "id")
        return f"intakes.{fact.value['id']}.{key}"
    return fact.field


def _shows(amount: float, text: str) -> bool:
    """The amount is printed in `text`, in either US or European number format."""
    wanted = f"{amount:.10g}"
    return wanted in text.replace(",", "") or wanted in text.replace(".", "").replace(",", ".")


def _supports_scholarship(value: dict, text: str) -> bool:
    for key, item in value.items():
        if key in ("tuition_amount", "stipend_amount") and not _shows(item, text):
            return False
        if key == "tuition_percent" and f"{item:.10g}" not in text:
            return False
        if key == "deadlines" and not all(
            row["date"][:4] in text and MONTHS[int(row["date"][5:7]) - 1] in text.lower() for row in item
        ):
            return False
    return True


def _supports(fact: Fact) -> bool:
    """The excerpt itself must show the value (digits, name, month/year)."""
    text, value = fact.excerpt, fact.value
    if fact.field == "name":
        return str(value).lower() in text.lower()
    if fact.field == "tuition":
        if value["tuition_raw"] == 0:
            return bool(ZERO_TUITION_RE.search(text))
        return _shows(fact.printed or value["tuition_raw"], text)
    if fact.field == "tuition_range":
        return _shows(value["tuition_range_min"], text) and _shows(value["tuition_range_max"], text)
    if fact.field == "other_fee":
        return _shows(value["amount"], text)
    if fact.field == "tuition_note":
        return True
    if fact.field == SCHOLARSHIP_FIELD:
        return _supports_scholarship(value, text)
    if fact.field == "duration_months":
        return parse_duration_months(text) == value
    if fact.field == "duration_range":
        return parse_duration_range(text) == (value["duration_months_min"], value["duration_months_max"])
    if fact.field == "credits":
        m = CREDITS_RE.search(text)
        return bool(m) and int(m.group(1) or m.group(2)) == value
    key = next(k for k in value if k != "id")
    if key == "status":
        return str(value[key]) in text.lower()
    month = MONTHS[int(value[key][5:7]) - 1]
    return value[key][:4] in text and month in text.lower()


def _sane_amount(amount: float, currency: str | None) -> bool:
    return 0 < amount <= MAX_TUITION and currency in CURRENCIES


def _sane_scholarship(value: dict) -> bool:
    for key in ("tuition_amount", "stipend_amount"):
        if key in value and not _sane_amount(value[key], value.get("currency")):
            return False
    percent = value.get("tuition_percent")
    if "deadlines" in value and not value["deadlines"]:
        return False
    return bool(value) and (percent is None or 0 < percent <= PERCENT_MAX)


def _sane_credits(value: dict) -> bool:
    """A per_credits fee names a plausible credit count; no other basis carries one."""
    credits = value.get("tuition_basis_credits")
    if value["tuition_basis"] == "per_credits":
        return credits is not None and 0 < credits <= 600
    return credits is None


def _sane(fact: Fact) -> bool:
    value = fact.value
    if fact.field == "tuition":
        if value["tuition_raw"] == 0:
            return bool(ZERO_TUITION_RE.search(fact.excerpt))
        return _sane_amount(value["tuition_raw"], value["currency"]) and _sane_credits(value)
    if fact.field == "tuition_range":
        lo, hi = value["tuition_range_min"], value["tuition_range_max"]
        return _sane_amount(lo, value["currency"]) and _sane_amount(hi, value["currency"]) and lo <= hi
    if fact.field == "other_fee":
        return _sane_amount(value["amount"], value["currency"])
    if fact.field == SCHOLARSHIP_FIELD:
        return _sane_scholarship(value)
    if fact.field == "duration_months":
        return 0 < value <= 120
    if fact.field == "duration_range":
        return 0 < value["duration_months_min"] < value["duration_months_max"] <= 120
    if fact.field == "credits":
        return 0 < value <= 600
    return bool(value)


def _check(fact: Fact, page: Page) -> None:
    words = len(fact.excerpt.split())
    if not 0 < words <= EXCERPT_MAX_WORDS:
        raise ExtractionError(f"{fact.field}: excerpt has {words} words")
    if squash(fact.excerpt) not in page.text:
        raise ExtractionError(f"{fact.field}: excerpt not found in page")
    if not _sane(fact):
        raise ExtractionError(f"{fact.field}: implausible value")


TUITION_FIELDS = ("tuition", "tuition_range")
UNDATED_OK = ("tuition_note", "other_fee", SCHOLARSHIP_FIELD)


def _verified(fact: Fact, identity) -> bool:
    """Supported, nothing assumed; a fee needs a stated year and basis (confirmed zero needs neither)."""
    if fact.assumed or not _supports(fact):
        return False
    if fact.field in TUITION_FIELDS:
        if fact.value.get("tuition_raw") == 0:
            return True
        return fact.value["tuition_basis"] != "unknown" and fact.academic_year is not None
    if fact.field in UNDATED_OK:
        return True
    return identity is not None and fact.academic_year == identity.academic_year


def _run(extract, expected, identity, page: Page, retrieved_at: datetime) -> list[Evidenced]:
    try:
        facts = extract(page)
    except ExtractionError:
        raise
    except Exception as exc:  # adapters parse untrusted text; any surprise is a rejected extraction
        raise ExtractionError(f"adapter failed: {type(exc).__name__}") from exc
    missing = sorted(set(expected) - {"duration_months" if f.field == "duration_range" else f.field for f in facts})
    if missing:
        raise ExtractionError(f"expected fields missing: {', '.join(missing)}")
    out = []
    for fact in facts:
        cleaned = replace(fact, excerpt=CONTROL_CHARS.sub("", fact.excerpt))
        _check(cleaned, page)
        verified = _verified(cleaned, identity)
        status = VerificationStatus.verified if verified else VerificationStatus.unverified
        try:
            evidence = FieldEvidence(source_id=page.source_id, field_path=evidence_path(cleaned),
                                     excerpt=cleaned.excerpt, retrieved_at=retrieved_at,
                                     academic_year=cleaned.academic_year, verification_status=status)
        except ValidationError as exc:
            raise ExtractionError(f"{fact.field}: invalid evidence") from exc
        out.append(Evidenced(cleaned, evidence))
    return out


def run_adapter(adapter: ModuleType, page: Page, retrieved_at: datetime) -> list[Evidenced]:
    """Raises ExtractionError when expected fields are missing or any fact fails its checks."""
    return _run(adapter.extract, adapter.EXPECTED, getattr(adapter, "IDENTITY", None), page, retrieved_at)


def programme_entries(adapter: ModuleType) -> list[ProgrammeEntry]:
    """The programmes an adapter reads: its PROGRAMMES, or the single IDENTITY."""
    if hasattr(adapter, "PROGRAMMES"):
        return list(adapter.PROGRAMMES)
    identity = getattr(adapter, "IDENTITY", None)
    return [ProgrammeEntry(identity, tuple(adapter.EXPECTED), adapter.extract)] if identity else []


def scholarship_entries(adapter: ModuleType) -> list[ScholarshipEntry]:
    """The scholarships an adapter reads: its SCHOLARSHIPS, or the single SCHOLARSHIP."""
    if hasattr(adapter, "SCHOLARSHIPS"):
        return list(adapter.SCHOLARSHIPS)
    identity = getattr(adapter, "SCHOLARSHIP", None)
    return [ScholarshipEntry(identity, tuple(adapter.EXPECTED), adapter.extract)] if identity else []


@dataclass(frozen=True)
class Extracted:
    programmes: dict[str, list[Evidenced]]  # programme id -> facts
    scholarships: dict[str, list[Evidenced]]  # scholarship id -> facts
    errors: dict[str, str]  # entry id -> why its row was rejected; the other rows are still usable


def _extract_rows(adapter: ModuleType, page: Page, retrieved_at: datetime) -> Extracted:
    programmes: dict[str, list[Evidenced]] = {}
    scholarships: dict[str, list[Evidenced]] = {}
    errors: dict[str, str] = {}
    rows = [(e, programmes) for e in getattr(adapter, "PROGRAMMES", [])]
    rows += [(e, scholarships) for e in getattr(adapter, "SCHOLARSHIPS", [])]
    for entry, target in rows:
        try:
            target[entry.identity.id] = _run(entry.extract, entry.expected, entry.identity, page, retrieved_at)
        except ExtractionError as exc:
            errors[entry.identity.id] = str(exc)
    if not programmes and not scholarships:
        raise ExtractionError("; ".join(f"{pid}: {why}" for pid, why in errors.items()) or "no rows")
    return Extracted(programmes, scholarships, errors)


def extract_source(adapter: ModuleType, page: Page, retrieved_at: datetime) -> Extracted:
    """Raises ExtractionError when nothing is usable; with PROGRAMMES/SCHOLARSHIPS, one bad row never drops the others."""
    if hasattr(adapter, "PROGRAMMES") or hasattr(adapter, "SCHOLARSHIPS"):
        return _extract_rows(adapter, page, retrieved_at)
    facts = run_adapter(adapter, page, retrieved_at)
    rows = [f for f in facts if f.fact.field != SCHOLARSHIP_FIELD]
    awards = [f for f in facts if f.fact.field == SCHOLARSHIP_FIELD]
    programmes = {programme_entries(adapter)[0].identity.id: rows} if rows else {}
    scholarships = {scholarship_entries(adapter)[0].identity.id: awards} if awards else {}
    return Extracted(programmes, scholarships, {})


def is_discontinued(page: Page) -> bool:
    return any(len(line) <= DISCONTINUED_MAX_LINE and DISCONTINUED_RE.search(line)
               for line in page.lines[:DISCONTINUED_SCAN_LINES])


def adapter_fingerprint(adapter: ModuleType) -> str:
    """Hash of what an adapter reads (rows, expected fields) and, for real modules, its code."""
    rows = [(repr(e.identity), e.expected) for e in (*programme_entries(adapter), *scholarship_entries(adapter))]
    try:
        code = inspect.getsource(adapter)
    except (TypeError, OSError):
        code = ""
    return hashlib.sha256(repr((rows, code)).encode()).hexdigest()[:16]
