"""Runs an adapter on a page and turns its facts into evidence-backed values (SPEC §5, §8)."""

import re
from dataclasses import dataclass
from datetime import datetime
from types import ModuleType

from pydantic import ValidationError

from builders import CREDITS_RE
from facts import EXCERPT_MAX_WORDS, ExtractionError, Fact
from models import CURRENCIES, FieldEvidence, VerificationStatus
from page import Page, squash
from parsing import MONTHS, parse_duration_months

MAX_TUITION = 1_000_000
DISCONTINUED_RE = re.compile(r"\b(discontinued|no longer (?:offered|available|accepting applications))\b", re.I)
DISCONTINUED_SCAN_LINES = 60
DISCONTINUED_MAX_LINE = 160
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


@dataclass(frozen=True)
class Evidenced:
    fact: Fact
    evidence: FieldEvidence


def evidence_path(fact: Fact) -> str:
    if fact.field == "tuition":
        return "tuition_raw"
    if fact.field == "intake":
        key = next(k for k in fact.value if k != "id")
        return f"intakes.{fact.value['id']}.{key}"
    return fact.field


def _supports(fact: Fact) -> bool:
    """The excerpt itself must show the value (digits, name, month/year)."""
    text, value = fact.excerpt, fact.value
    if fact.field == "name":
        return str(value).lower() in text.lower()
    if fact.field == "tuition":
        return f"{value['tuition_raw']:.10g}" in text.replace(",", "")
    if fact.field == "duration_months":
        return parse_duration_months(text) == value
    if fact.field == "credits":
        m = CREDITS_RE.search(text)
        return bool(m) and int(m.group(1) or m.group(2)) == value
    key = next(k for k in value if k != "id")
    if key == "status":
        return str(value[key]) in text.lower()
    month = MONTHS[int(value[key][5:7]) - 1]
    return value[key][:4] in text and month in text.lower()


def _sane(fact: Fact) -> bool:
    value = fact.value
    if fact.field == "tuition":
        return 0 < value["tuition_raw"] <= MAX_TUITION and value["currency"] in CURRENCIES
    if fact.field == "duration_months":
        return 0 < value <= 120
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


def run_adapter(adapter: ModuleType, page: Page, retrieved_at: datetime) -> list[Evidenced]:
    """Raises ExtractionError when expected fields are missing or any fact fails its checks."""
    try:
        facts = adapter.extract(page)
    except ExtractionError:
        raise
    except Exception as exc:  # adapters parse untrusted text; any surprise is a rejected extraction
        raise ExtractionError(f"adapter failed: {type(exc).__name__}") from exc
    missing = sorted(set(adapter.EXPECTED) - {f.field for f in facts})
    if missing:
        raise ExtractionError(f"expected fields missing: {', '.join(missing)}")
    out = []
    for fact in facts:
        cleaned = Fact(fact.field, fact.value, CONTROL_CHARS.sub("", fact.excerpt), fact.academic_year, fact.assumed)
        _check(cleaned, page)
        verified = (not cleaned.assumed and cleaned.academic_year == adapter.IDENTITY.academic_year
                    and _supports(cleaned))
        status = VerificationStatus.verified if verified else VerificationStatus.unverified
        try:
            evidence = FieldEvidence(source_id=page.source_id, field_path=evidence_path(cleaned),
                                     excerpt=cleaned.excerpt, retrieved_at=retrieved_at,
                                     academic_year=cleaned.academic_year, verification_status=status)
        except ValidationError as exc:
            raise ExtractionError(f"{fact.field}: invalid evidence") from exc
        out.append(Evidenced(cleaned, evidence))
    return out


def is_discontinued(page: Page) -> bool:
    return any(len(line) <= DISCONTINUED_MAX_LINE and DISCONTINUED_RE.search(line)
               for line in page.lines[:DISCONTINUED_SCAN_LINES])
