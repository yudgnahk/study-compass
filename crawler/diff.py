"""Deterministic change events: ids hash entity, field, old, new and source; timestamps never matter."""

from datetime import datetime
from typing import Any

from jsonio import canon
from models import ChangeEvent, ChangeEventType, Programme, Scholarship, VerificationStatus, change_event_id

TRACKED = ("name", "city", "duration_months", "duration_months_min", "duration_months_max", "credits", "currency",
           "tuition_raw", "tuition_basis", "tuition_basis_credits", "tuition_academic_year", "tuition_range_min",
           "tuition_range_max", "other_fees")
TUITION_FIELDS = frozenset(TRACKED[6:])
RANGE_FIELDS = frozenset({"tuition_range_min", "tuition_range_max"})
SCHOLARSHIP_TRACKED = ("name", "currency", "award_type", "tuition_amount", "tuition_percent", "stipend_amount",
                       "stipend_period",
                       "amount_is_cap", "amount_levels", "award_period", "deadlines", "eligible_nationalities",
                       "international_eligible", "eligible_programme_ids", "eligibility_text", "stacking_allowed",
                       "stacking_rules", "scope_university", "scope_levels", "scope_all_programmes", "competitive")
INTAKE_FIELDS = ("start_date", "application_deadline", "status")
MAX_EVENTS = 200


def _status(programme: Programme, path: str) -> VerificationStatus:
    matches = [e for e in programme.evidence if e.field_path == path]
    if not matches:
        return VerificationStatus.unverified
    return max(matches, key=lambda e: (e.retrieved_at, e.source_id)).verification_status


def _source(programme: Programme, path: str) -> str | None:
    matches = [e for e in programme.evidence if e.field_path == path]
    return max(matches, key=lambda e: (e.retrieved_at, e.source_id)).source_id if matches else None


def make_event(entity_id: str, field: str, old: Any, new: Any, source_id: str | None,
               status: VerificationStatus, event_type: ChangeEventType, now: datetime) -> ChangeEvent:
    old, new = canon(old), canon(new)
    return ChangeEvent(id=change_event_id(entity_id, field, old, new, source_id), entity_id=entity_id,
                       field=field, old_value=old, new_value=new, detected_at=now, source_id=source_id,
                       verification_status=status, event_type=event_type)


def _intake_events(old: Programme | None, new: Programme, now: datetime) -> list[ChangeEvent]:
    before = {i.id: i for i in old.intakes} if old else {}
    events = []
    for intake in new.intakes:
        prior = before.get(intake.id)
        path = f"intakes.{intake.id}"
        if prior is None:
            snapshot = {k: getattr(intake, k) for k in INTAKE_FIELDS if getattr(intake, k) not in (None, "unknown")}
            events.append(make_event(new.id, path, None, snapshot, intake.source_id,
                                     _status(new, f"{path}.start_date"), ChangeEventType.field_changed, now))
            continue
        for key in INTAKE_FIELDS:
            was, now_value = getattr(prior, key), getattr(intake, key)
            if was != now_value:
                kind = ChangeEventType.deadline_changed if key == "application_deadline" else ChangeEventType.field_changed
                events.append(make_event(new.id, f"{path}.{key}", was, now_value, intake.source_id,
                                         _status(new, f"{path}.{key}"), kind, now))
    return events


def _value(programme: Programme, field: str) -> Any:
    value = getattr(programme, field)
    return [fee.model_dump() for fee in value] if field == "other_fees" else value


def _scholarship_value(scholarship: Scholarship, field: str) -> Any:
    value = getattr(scholarship, field)
    return [row.model_dump(mode="json") for row in value] if field == "deadlines" else value


def diff_scholarship(old: Scholarship | None, new: Scholarship, now: datetime) -> list[ChangeEvent]:
    source = (new.source_ids or [None])[0]
    status = new.verification_status
    if old is None:
        return [make_event(new.id, "scholarship", None, new.name, source, status,
                           ChangeEventType.new_scholarship, now)]
    events = []
    for field in SCHOLARSHIP_TRACKED:
        was, now_value = _scholarship_value(old, field), _scholarship_value(new, field)
        if canon(was) != canon(now_value):
            kind = ChangeEventType.deadline_changed if field == "deadlines" else ChangeEventType.award_changed
            events.append(make_event(new.id, field, was, now_value, source, status, kind, now))
    return events


def diff_programme(old: Programme | None, new: Programme, now: datetime) -> list[ChangeEvent]:
    if old is None:
        status = VerificationStatus.verified if new.tuition_status == VerificationStatus.verified else VerificationStatus.unverified
        return [make_event(new.id, "programme", None, new.name, (new.sources or [None])[0], status,
                           ChangeEventType.new_programme, now)]
    events = []
    for field in TRACKED:
        was, now_value = _value(old, field), _value(new, field)
        if canon(was) == canon(now_value):
            continue
        path = "tuition_range_min" if field in RANGE_FIELDS else "tuition_raw" if field in TUITION_FIELDS else field
        kind = ChangeEventType.tuition_changed if field in TUITION_FIELDS else ChangeEventType.field_changed
        events.append(make_event(new.id, field, was, now_value, _source(new, path), _status(new, path), kind, now))
    return events + _intake_events(old, new, now)


def merge_events(existing: list[ChangeEvent], new: list[ChangeEvent], limit: int = MAX_EVENTS) -> list[ChangeEvent]:
    """Adds events whose id is unseen; the feed is newest first and bounded."""
    seen = {e.id for e in existing}
    fresh = []
    for event in new:
        if event.id not in seen:
            seen.add(event.id)
            fresh.append(event)
    return sorted([*existing, *fresh], key=lambda e: (e.detected_at, e.id), reverse=True)[:limit]
