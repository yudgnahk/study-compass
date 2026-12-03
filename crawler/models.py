"""Pydantic v2 models for SPEC §5/§6. Unknown is None, never 0; confirmed-zero tuition is 0 with status verified."""

import hashlib
import json
import re
from datetime import date, datetime
from enum import StrEnum
from typing import Annotated, Any
from zoneinfo import ZoneInfo

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, model_validator

CURRENCIES = frozenset({"AUD", "CAD", "CHF", "DKK", "EUR", "GBP", "NOK", "NZD", "SEK", "USD", "VND"})
ID_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"
PARTIAL_DATE_PATTERN = r"^\d{4}-\d{2}(-\d{2})?$"
ACADEMIC_YEAR_PATTERN = r"^\d{4}$"
EXCERPT_MAX_LENGTH = 300
PERCENT_MAX = 100


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DegreeLevel(StrEnum):
    master = "master"
    phd = "phd"


class TuitionBasis(StrEnum):
    full_programme = "full_programme"
    per_year = "per_year"
    per_semester = "per_semester"
    per_credit = "per_credit"
    per_credits = "per_credits"  # a fee for N credits, N in tuition_basis_credits
    unknown = "unknown"


class VerificationStatus(StrEnum):
    unverified = "unverified"
    verified = "verified"
    needs_review = "needs_review"
    stale = "stale"


class AwardType(StrEnum):
    tuition_fixed = "tuition_fixed"
    tuition_percent = "tuition_percent"
    tuition_waiver = "tuition_waiver"
    stipend = "stipend"
    mixed = "mixed"
    unknown = "unknown"


class StipendPeriod(StrEnum):
    month = "month"
    year = "year"
    total = "total"


class DatePrecision(StrEnum):
    day = "day"
    month = "month"


class IntakeStatus(StrEnum):
    upcoming = "upcoming"
    open = "open"
    closed = "closed"
    rolling = "rolling"
    unknown = "unknown"


class SourceKind(StrEnum):
    programme = "programme"
    tuition = "tuition"
    scholarship = "scholarship"
    admission = "admission"
    discovery = "discovery"


class SourceStatus(StrEnum):
    pending = "pending"
    ok = "ok"
    failed = "failed"
    stale = "stale"
    removed = "removed"


class FetchMode(StrEnum):
    http = "http"
    browser = "browser"


class BrowserUA(StrEnum):
    honest = "honest"
    default = "default"  # Playwright's unmodified Chromium UA; never anything custom


class ChangeEventType(StrEnum):
    new_programme = "new_programme"
    new_scholarship = "new_scholarship"
    tuition_changed = "tuition_changed"
    award_changed = "award_changed"
    deadline_changed = "deadline_changed"
    field_changed = "field_changed"
    removed = "removed"


def university_id(programme_id: str) -> str:
    """Stable university key: the first two dash-separated tokens of a programme id (`<cc>-<slug>-...`)."""
    return "-".join(programme_id.split("-")[:2])


def _check_partial_date(value: str) -> str:
    """Accepts YYYY-MM or YYYY-MM-DD; precision is the format, so no day is ever invented."""
    year, month = int(value[:4]), int(value[5:7])
    date(year, month, int(value[8:10]) if len(value) == 10 else 1)
    return value


def date_precision(value: str) -> str:
    return "day" if len(value) == 10 else "month"


def _check_currency(value: str) -> str:
    if value not in CURRENCIES:
        raise ValueError(f"unsupported currency {value!r}")
    return value


def _check_timezone(value: str) -> str:
    try:
        ZoneInfo(value)
    except (KeyError, ValueError) as exc:
        raise ValueError(f"unknown timezone {value!r}") from exc
    return value


Id = Annotated[str, StringConstraints(pattern=ID_PATTERN)]
Country = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2}$")]
Currency = Annotated[str, StringConstraints(pattern=r"^[A-Z]{3}$"), AfterValidator(_check_currency)]
PartialDate = Annotated[str, StringConstraints(pattern=PARTIAL_DATE_PATTERN), AfterValidator(_check_partial_date)]
Timezone = Annotated[str, AfterValidator(_check_timezone)]
AcademicYear = Annotated[str, StringConstraints(pattern=ACADEMIC_YEAR_PATTERN)]
Amount = Annotated[float, Field(ge=0)]
HttpUrl = Annotated[str, StringConstraints(pattern=r"^https?://\S+$")]


class FieldEvidence(Strict):
    source_id: Id
    field_path: str = Field(min_length=1)
    excerpt: str = Field(min_length=1, max_length=EXCERPT_MAX_LENGTH)
    retrieved_at: datetime
    academic_year: AcademicYear | None = None
    verification_status: VerificationStatus


class Intake(Strict):
    id: Id
    start_date: PartialDate | None = None
    application_deadline: PartialDate | None = None
    deadline_timezone: Timezone | None = None
    status: IntakeStatus = IntakeStatus.unknown
    source_id: Id | None = None

    @model_validator(mode="after")
    def _rolling_has_no_deadline(self) -> "Intake":
        if self.status == IntakeStatus.rolling and self.application_deadline is not None:
            raise ValueError("rolling intake must not have an application_deadline")
        return self


class ScholarshipDeadline(Strict):
    date: PartialDate
    intake: str | None = Field(default=None, max_length=EXCERPT_MAX_LENGTH)
    precision: DatePrecision

    @model_validator(mode="after")
    def _precision_matches_date(self) -> "ScholarshipDeadline":
        if self.precision != date_precision(self.date):
            raise ValueError("precision must match the date format")
        return self


class OtherFee(Strict):
    label: str = Field(min_length=1)
    amount: Amount
    currency: Currency


class Programme(Strict):
    id: Id
    university: str = Field(min_length=1)
    country: Country
    city: str | None = None
    name: str = Field(min_length=1)
    degree_level: DegreeLevel
    subjects: list[str] = Field(min_length=1)
    academic_year: AcademicYear
    duration_months: int | None = Field(default=None, gt=0)
    duration_months_min: int | None = Field(default=None, gt=0)
    duration_months_max: int | None = Field(default=None, gt=0)
    credits: int | None = Field(default=None, gt=0)
    currency: Currency | None = None
    tuition_raw: Amount | None = None
    tuition_basis: TuitionBasis | None = None
    tuition_basis_credits: int | None = Field(default=None, gt=0)
    tuition_academic_year: AcademicYear | None = None
    tuition_range_min: Amount | None = None
    tuition_range_max: Amount | None = None
    tuition_note: str | None = Field(default=None, max_length=EXCERPT_MAX_LENGTH)
    other_fees: list[OtherFee] = []
    tuition_status: VerificationStatus = VerificationStatus.unverified
    scholarship_ids: list[Id] = []
    intakes: list[Intake] = []
    sources: list[Id] = []
    evidence: list[FieldEvidence] = []
    verified_at: datetime | None = None

    @model_validator(mode="after")
    def _duration_is_consistent(self) -> "Programme":
        lo, hi = self.duration_months_min, self.duration_months_max
        if (lo is None) != (hi is None) or (lo is not None and hi is not None and lo >= hi):
            raise ValueError("duration range needs both bounds, min < max")
        if lo is not None and self.duration_months is not None:
            raise ValueError("duration_months must be null when a range is stored")
        return self

    @model_validator(mode="after")
    def _tuition_is_consistent(self) -> "Programme":
        if (self.tuition_basis == TuitionBasis.per_credits) != (self.tuition_basis_credits is not None):
            raise ValueError("tuition_basis_credits is required for, and only for, basis per_credits")
        lo, hi = self.tuition_range_min, self.tuition_range_max
        if (lo is None) != (hi is None) or (lo is not None and hi is not None and lo > hi):
            raise ValueError("tuition range needs both bounds, min <= max")
        if lo is not None and self.tuition_raw is not None:
            raise ValueError("tuition_raw must be null when a range is stored")
        if self.tuition_raw == 0:
            if self.tuition_status != VerificationStatus.verified:
                raise ValueError("zero tuition must be confirmed (tuition_status=verified); unknown is null")
            return self
        if (self.tuition_raw is not None or lo is not None) and (self.currency is None or self.tuition_basis is None):
            raise ValueError("tuition_raw or a range requires currency and tuition_basis")
        return self


class Scholarship(Strict):
    id: Id
    name: str = Field(min_length=1)
    university: str | None = None
    country: Country | None = None
    eligible_programme_ids: list[Id] = []
    scope_university: Id | None = None  # university_id ("<cc>-<slug>"); set only when the page states the scope
    scope_levels: list[DegreeLevel] | None = None  # levels the scope covers; null = the page names none
    scope_all_programmes: bool | None = None  # the page opens the award to every programme of scope_university
    competitive: bool | None = None  # the page says selection is competitive or merit-based
    eligible_nationalities: list[Country] | None = None
    international_eligible: bool | None = None
    eligibility_text: str | None = None
    currency: Currency | None = None
    award_type: AwardType = AwardType.unknown
    tuition_amount: Amount | None = None
    tuition_percent: float | None = Field(default=None, ge=0, le=PERCENT_MAX)
    stipend_amount: Amount | None = None
    stipend_period: StipendPeriod | None = None  # what the stipend amount covers; null = the page does not say
    award_period: str | None = None
    renewal_conditions: str | None = None
    stacking_rules: str | None = None
    stacking_allowed: bool | None = None
    amount_is_cap: bool = False  # the stated amount is an "up to" maximum
    amount_levels: list[DegreeLevel] | None = None  # levels the amount is documented for; null = not level-specific
    deadlines: list[ScholarshipDeadline] = []
    source_ids: list[Id] = []
    evidence: list[FieldEvidence] = []
    verification_status: VerificationStatus = VerificationStatus.unverified

    @model_validator(mode="after")
    def _scope_needs_university(self) -> "Scholarship":
        if self.scope_university is None and (self.scope_levels is not None or self.scope_all_programmes is not None):
            raise ValueError("scope_levels and scope_all_programmes require scope_university")
        if self.scope_university and self.country and not self.scope_university.startswith(f"{self.country.lower()}-"):
            raise ValueError("scope_university must start with the lower-case country code")
        return self

    @model_validator(mode="after")
    def _amounts_need_currency(self) -> "Scholarship":
        if (self.tuition_amount is not None or self.stipend_amount is not None) and self.currency is None:
            raise ValueError("amounts require currency")
        return self


class Source(Strict):
    id: Id
    url: HttpUrl
    kind: SourceKind
    fetch_mode: FetchMode = FetchMode.http  # browser: render with headless Chromium (TASKS.md D11)
    browser_ua: BrowserUA = BrowserUA.honest
    related_ids: list[Id] = []
    last_checked_at: datetime | None = None
    last_success_at: datetime | None = None
    content_hash: str | None = None
    adapter_hash: str | None = None  # adapter fingerprint at last extraction; a change forces re-extraction
    etag: str | None = None
    last_modified: str | None = None
    status: SourceStatus = SourceStatus.pending
    error: str | None = None


class ChangeEvent(Strict):
    id: str = Field(pattern=r"^[0-9a-f]{16}$")
    entity_id: Id
    field: str = Field(min_length=1)
    old_value: Any = None
    new_value: Any = None
    detected_at: datetime
    source_id: Id | None = None
    verification_status: VerificationStatus
    event_type: ChangeEventType


def change_event_id(entity_id: str, field: str, old_value: Any, new_value: Any, source_id: str | None) -> str:
    """Deterministic id; excludes detected_at so re-runs never duplicate."""
    payload = json.dumps([entity_id, field, old_value, new_value, source_id], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


class FxSnapshot(Strict):
    as_of: date
    status: str = Field(min_length=1)
    target_currency: Currency
    rates: dict[Currency, Annotated[float, Field(gt=0)]]


MODELS: dict[str, type[BaseModel]] = {
    "programme": Programme,
    "intake": Intake,
    "other_fee": OtherFee,
    "scholarship_deadline": ScholarshipDeadline,
    "scholarship": Scholarship,
    "source": Source,
    "field_evidence": FieldEvidence,
    "change_event": ChangeEvent,
    "fx_snapshot": FxSnapshot,
}
