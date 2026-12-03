"""Validates data/*.json against models and SPEC §8 cross-file rules; exits non-zero on errors."""

import argparse
import json
import sys
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

from pydantic import BaseModel, ValidationError

from models import ChangeEvent, FxSnapshot, Programme, Scholarship, Source, VerificationStatus, change_event_id

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LIST_FILES: dict[str, type[BaseModel]] = {
    "programmes": Programme,
    "scholarships": Scholarship,
    "sources": Source,
    "changes": ChangeEvent,
}
REQUIRED_FILES = ("programmes", "scholarships", "changes", "fx")
TUITION_PATHS = ("tuition_raw", "tuition_range_min")
INTAKE_YEAR_LEAD = 1


def _read(path: Path) -> object:
    return json.loads(path.read_text())


def _parse_list(name: str, model: type[BaseModel], raw: object, errors: list[str]) -> list:
    if not isinstance(raw, list):
        errors.append(f"{name}.json: expected a JSON array")
        return []
    items = []
    for index, row in enumerate(raw):
        try:
            items.append(model.model_validate(row))
        except ValidationError as exc:
            for err in exc.errors():
                loc = ".".join(str(part) for part in err["loc"])
                errors.append(f"{name}.json[{index}] {loc}: {err['msg']}")
    return items


def load(data_dir: Path, errors: list[str]) -> dict[str, object]:
    loaded: dict[str, object] = {}
    for name in (*LIST_FILES, "fx"):
        path = data_dir / f"{name}.json"
        if not path.exists():
            loaded[name] = None if name == "fx" else []
            if name in REQUIRED_FILES:
                errors.append(f"{name}.json: file missing")
            continue
        try:
            raw = _read(path)
        except json.JSONDecodeError as exc:
            errors.append(f"{name}.json: invalid JSON ({exc.msg} at line {exc.lineno})")
            loaded[name] = None if name == "fx" else []
            continue
        if name == "fx":
            try:
                loaded[name] = FxSnapshot.model_validate(raw)
            except ValidationError as exc:
                errors.extend(f"fx.json {'.'.join(map(str, e['loc']))}: {e['msg']}" for e in exc.errors())
                loaded[name] = None
        else:
            loaded[name] = _parse_list(name, LIST_FILES[name], raw, errors)
    return loaded


def _duplicates(label: str, ids: Iterable[str]) -> list[str]:
    return [f"{label}: duplicate id {i!r}" for i, n in Counter(ids).items() if n > 1]


def _verified_evidence(evidence: list, fields: tuple[str, ...] | None = None) -> bool:
    return any(
        e.verification_status == VerificationStatus.verified and (fields is None or e.field_path in fields)
        for e in evidence
    )


def _programme_errors(p: Programme, source_ids: set[str], scholarship_ids: set[str]) -> list[str]:
    errs = [f"programme {p.id}: unknown source {s!r}" for s in p.sources if s not in source_ids]
    errs += [f"programme {p.id}: unknown scholarship {s!r}" for s in p.scholarship_ids if s not in scholarship_ids]
    errs += [f"programme {p.id}: evidence references unknown source {e.source_id!r}"
             for e in p.evidence if e.source_id not in source_ids]
    errs += [f"programme {p.id}: evidence academic_year {e.academic_year} != {p.academic_year}"
             for e in p.evidence if e.field_path not in TUITION_PATHS and e.academic_year not in (None, p.academic_year)]
    errs += [f"programme {p.id}: tuition evidence academic_year {e.academic_year} != tuition_academic_year "
             f"{p.tuition_academic_year}" for e in p.evidence
             if e.field_path in TUITION_PATHS and e.academic_year != p.tuition_academic_year]
    if not p.id.startswith(f"{p.country.lower()}-"):
        errs.append(f"programme {p.id}: id must start with the lower-case country code (university_id key)")
    year = int(p.academic_year)
    for intake in p.intakes:
        if intake.source_id and intake.source_id not in source_ids:
            errs.append(f"programme {p.id}: intake {intake.id} references unknown source {intake.source_id!r}")
        if intake.start_date and not year - INTAKE_YEAR_LEAD <= int(intake.start_date[:4]) <= year:
            errs.append(f"programme {p.id}: intake {intake.id} start_date {intake.start_date} outside academic_year {year}")
    if p.tuition_status == VerificationStatus.verified and not _verified_evidence(p.evidence, TUITION_PATHS):
        errs.append(f"programme {p.id}: verified tuition has no verified tuition evidence")
    if p.verified_at is not None and not _verified_evidence(p.evidence):
        errs.append(f"programme {p.id}: verified_at set without verified field evidence")
    return errs


def _scholarship_errors(s: Scholarship, source_ids: set[str], programme_ids: set[str]) -> list[str]:
    errs = [f"scholarship {s.id}: unknown source {i!r}" for i in s.source_ids if i not in source_ids]
    errs += [f"scholarship {s.id}: unknown programme {i!r}" for i in s.eligible_programme_ids if i not in programme_ids]
    errs += [f"scholarship {s.id}: evidence references unknown source {e.source_id!r}"
             for e in s.evidence if e.source_id not in source_ids]
    if s.verification_status == VerificationStatus.verified and not _verified_evidence(s.evidence):
        errs.append(f"scholarship {s.id}: verified without verified field evidence")
    return errs


def _change_errors(c: ChangeEvent, source_ids: set[str]) -> list[str]:
    errs = []
    if c.source_id and c.source_id not in source_ids:
        errs.append(f"change {c.id}: unknown source {c.source_id!r}")
    if c.id != change_event_id(c.entity_id, c.field, c.old_value, c.new_value, c.source_id):
        errs.append(f"change {c.id}: id is not the deterministic hash of its content")
    return errs


def check(data: dict[str, object]) -> tuple[list[str], list[str]]:
    programmes, scholarships = data["programmes"], data["scholarships"]
    sources, changes = data["sources"], data["changes"]
    source_ids = {s.id for s in sources}
    programme_ids = {p.id for p in programmes}
    scholarship_ids = {s.id for s in scholarships}
    errors: list[str] = []
    for label, rows in (("programmes", programmes), ("scholarships", scholarships),
                        ("sources", sources), ("changes", changes)):
        errors += _duplicates(label, (r.id for r in rows))
    errors += _duplicates("intakes", (i.id for p in programmes for i in p.intakes))
    for p in programmes:
        errors += _programme_errors(p, source_ids, scholarship_ids)
    for s in scholarships:
        errors += _scholarship_errors(s, source_ids, programme_ids)
    for c in changes:
        errors += _change_errors(c, source_ids)
    known = programme_ids | scholarship_ids | source_ids
    warnings = [f"source {s.id}: related id {r!r} not found yet" for s in sources for r in s.related_ids if r not in known]
    return errors, warnings


def validate_dir(data_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    data = load(data_dir, errors)
    check_errors, warnings = check(data)
    return errors + check_errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args(argv)
    errors, warnings = validate_dir(args.data_dir)
    for line in warnings:
        print(f"WARN  {line}", file=sys.stderr)
    for line in errors:
        print(f"ERROR {line}", file=sys.stderr)
    if errors:
        print(f"validation failed: {len(errors)} error(s)", file=sys.stderr)
        return 1
    print("validation ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
