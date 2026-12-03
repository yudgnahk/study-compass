"""Folds evidenced scholarship facts into a Scholarship without ever discarding known values."""

from collections.abc import Sequence
from datetime import datetime

from extract import Evidenced
from facts import ExtractionError, ScholarshipIdentity
from models import AwardType, Scholarship, VerificationStatus

FULL_PERCENT = 100
DEADLINE_PATH = "scholarship.deadlines."


def award_type(data: dict, explicit: bool) -> str:
    """Derived from the amounts unless a page-backed fact set it; tuition and stipend stay separate."""
    if explicit:
        return data["award_type"]
    tuition = data.get("tuition_amount") is not None or data.get("tuition_percent") is not None
    stipend = data.get("stipend_amount") is not None
    if tuition and stipend:
        return AwardType.mixed.value
    if stipend:
        return AwardType.stipend.value
    if data.get("tuition_percent") == FULL_PERCENT:
        return AwardType.tuition_waiver.value
    if data.get("tuition_percent") is not None:
        return AwardType.tuition_percent.value
    return AwardType.tuition_fixed.value if tuition else AwardType.unknown.value


def merge_scholarship(identity: ScholarshipIdentity, existing: Scholarship | None,
                      results: dict[str, Sequence[Evidenced]]) -> Scholarship:
    """`results` maps source id to that source's scholarship facts. Raises ExtractionError/ValidationError."""
    data = existing.model_dump(mode="json") if existing else {}
    data.update(id=identity.id, name=identity.name, university=identity.university, country=identity.country)
    evidence = {(e["source_id"], e["field_path"]): e for e in data.get("evidence", [])}
    deadlines = {(d["date"], d["intake"]): d for d in data.get("deadlines", [])}
    for source_id, items in sorted(results.items()):
        rows = {(r["date"], r["intake"]): r for item in items for r in item.fact.value.get("deadlines", [])}
        if rows:  # this source's rows replace its earlier ones; rows other sources vouch for stay
            own = {k[1][len(DEADLINE_PATH):] for k in evidence if k[0] == source_id and k[1].startswith(DEADLINE_PATH)}
            shared = {k[1][len(DEADLINE_PATH):] for k in evidence if k[0] != source_id and k[1].startswith(DEADLINE_PATH)}
            deadlines = {k: v for k, v in deadlines.items() if k[0] not in own - shared}
            deadlines.update(rows)
            evidence = {k: v for k, v in evidence.items() if not (k[0] == source_id and k[1].startswith(DEADLINE_PATH))}
        for item in items:
            data.update({k: v for k, v in item.fact.value.items() if k != "deadlines"})
            evidence[(source_id, item.evidence.field_path)] = item.evidence.model_dump(mode="json")
        data["source_ids"] = sorted({*data.get("source_ids", []), source_id})
    data["deadlines"] = [deadlines[k] for k in sorted(deadlines, key=lambda k: (k[0], k[1] or ""))]
    if not evidence:
        raise ExtractionError("no scholarship facts extracted")
    data["evidence"] = [evidence[k] for k in sorted(evidence, key=lambda k: (k[1], k[0]))]
    data["award_type"] = award_type(data, any(path == "scholarship.award_type" for _, path in evidence))
    all_verified = all(e["verification_status"] == VerificationStatus.verified for e in data["evidence"])
    data["verification_status"] = (VerificationStatus.verified if all_verified
                                   else VerificationStatus.unverified).value
    return Scholarship.model_validate(data)
