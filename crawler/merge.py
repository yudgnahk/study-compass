"""Folds evidenced facts into a Programme without ever discarding known values."""

from collections.abc import Sequence
from datetime import datetime

from extract import Evidenced
from facts import ExtractionError, Identity
from models import Programme, VerificationStatus

SCALARS = ("name", "city", "duration_months", "credits")
NO_TUITION = {"tuition_raw": None, "tuition_range_min": None, "tuition_range_max": None, "tuition_basis_credits": None}
NO_DURATION = {"duration_months": None, "duration_months_min": None, "duration_months_max": None}


def _identity_fields(identity: Identity) -> dict:
    return {"id": identity.id, "university": identity.university, "country": identity.country,
            "degree_level": identity.degree_level, "subjects": list(identity.subjects),
            "academic_year": identity.academic_year}


def _merge_intakes(current: list[dict], facts: Sequence[Evidenced], source_id: str) -> list[dict]:
    """Upsert by intake id; a missing attribute never overwrites a known one."""
    by_id = {i["id"]: dict(i) for i in current}
    for item in facts:
        row = by_id.setdefault(item.fact.value["id"], {"id": item.fact.value["id"], "status": "unknown"})
        row.update(item.fact.value)
        row["source_id"] = source_id
    return [by_id[k] for k in sorted(by_id)]


def merge_programme(identity: Identity, existing: Programme | None, results: dict[str, list[Evidenced]],
                    now: datetime) -> Programme:
    """`results` maps source id to that source's evidenced facts. Raises ExtractionError/ValidationError."""
    data = existing.model_dump(mode="json") if existing else {}
    data.update(_identity_fields(identity))
    evidence = {(e["source_id"], e["field_path"]): e for e in data.get("evidence", [])}
    verified_now = False
    for source_id, items in sorted(results.items()):
        intakes = [i for i in items if i.fact.field == "intake"]
        for item in items:
            fact, ev = item.fact, item.evidence
            evidence[(source_id, ev.field_path)] = ev.model_dump(mode="json")
            verified_now |= ev.verification_status == VerificationStatus.verified
            if fact.field == "duration_months":
                data.update(NO_DURATION, duration_months=fact.value)
            elif fact.field == "duration_range":
                data.update(NO_DURATION, **fact.value)
            elif fact.field in SCALARS:
                data[fact.field] = fact.value
            elif fact.field in ("tuition", "tuition_range"):
                data.update(NO_TUITION, **fact.value, tuition_academic_year=fact.academic_year,
                            tuition_status=ev.verification_status.value)
            elif fact.field == "tuition_note":
                data["tuition_note"] = fact.value
            elif fact.field == "other_fee":
                kept = [f for f in data.get("other_fees", []) if f["label"] != fact.value["label"]]
                data["other_fees"] = sorted([*kept, fact.value], key=lambda f: f["label"])
        if intakes:
            data["intakes"] = _merge_intakes(data.get("intakes", []), intakes, source_id)
        data["sources"] = sorted({*data.get("sources", []), source_id})
    if "name" not in data:
        raise ExtractionError("programme name not found on any source")
    data["evidence"] = [evidence[k] for k in sorted(evidence, key=lambda k: (k[1], k[0]))]
    if verified_now:
        data["verified_at"] = now.isoformat().replace("+00:00", "Z")
    return Programme.model_validate(data)
