"""Monitoring CLI: registry -> fetch -> extract -> validate -> merge -> diff -> deterministic JSON."""

import argparse
import sys
from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import ModuleType

from pydantic import ValidationError

import jsonio
import validate
from adapters import load_adapters
from diff import diff_programme, diff_scholarship, make_event, merge_events
from extract import (Evidenced, adapter_fingerprint, Extracted, extract_source, is_discontinued, programme_entries,
                     scholarship_entries)
from fetch import FetchResult, FetchStatus, fetch_all
from facts import ExtractionError
from merge import merge_programme
from merge_scholarship import merge_scholarship
from models import (ChangeEvent, ChangeEventType, Programme, Scholarship, Source, SourceStatus,
                    VerificationStatus)
from page import text_to_page, to_page

STALE_AFTER_DAYS = 7
PLAUSIBLE_RATIO = 3
ERROR_MAX = 200
Fetcher = Callable[[list[Source]], Mapping[str, FetchResult]]


@dataclass
class Outcome:
    programmes: list[Programme]
    scholarships: list[Scholarship]
    sources: list[Source]
    changes: list[ChangeEvent]
    report: list[str] = field(default_factory=list)


def _failure(src: Source, error: str, now: datetime) -> Source:
    """Failed fetch/extraction keeps last-known values and turns stale after STALE_AFTER_DAYS without success."""
    quiet = src.last_success_at is not None and now - src.last_success_at > timedelta(days=STALE_AFTER_DAYS)
    return src.model_copy(update={"status": SourceStatus.stale if quiet else SourceStatus.failed,
                                  "error": error[:ERROR_MAX], "last_checked_at": now})


def _success(src: Source, result: FetchResult, content_hash: str | None, now: datetime) -> Source:
    return src.model_copy(update={"status": SourceStatus.ok, "error": None, "last_checked_at": now,
                                  "last_success_at": now, "content_hash": content_hash or src.content_hash,
                                  "etag": result.etag or None, "last_modified": result.last_modified or None})


def _plausible(old: Programme | None, new: Programme) -> bool:
    if old is None or not old.tuition_raw or not new.tuition_raw:
        return True
    if (old.currency, old.tuition_basis) != (new.currency, new.tuition_basis):
        return True
    return 1 / PLAUSIBLE_RATIO <= new.tuition_raw / old.tuition_raw <= PLAUSIBLE_RATIO


def _read_source(src: Source, adapter: ModuleType, result: FetchResult, now: datetime, report: list[str]):
    """Returns (source, extracted, removed). extracted is None when extraction was skipped or wholly rejected."""
    if result.note:
        report.append(f"note       {src.id}: {result.note}")
    if result.status == FetchStatus.failed:
        report.append(f"failed     {src.id}: {result.error}")
        return _failure(src, result.error or "fetch failed", now), None, False
    if result.status == FetchStatus.removed:
        report.append(f"removed    {src.id}: {result.error}")
        return src.model_copy(update={"status": SourceStatus.removed, "error": result.error,
                                      "last_checked_at": now}), None, True
    if result.status == FetchStatus.not_modified:
        report.append(f"unchanged  {src.id}: HTTP 304")
        return _success(src, result, None, now), None, False
    try:
        page = (text_to_page(src.id, src.url, result.pdf_text) if result.pdf_text is not None
                else to_page(src.id, src.url, result.html or "", getattr(adapter, "SELECTOR", None)))
        if is_discontinued(page):
            report.append(f"removed    {src.id}: page reports programme discontinued")
            return src.model_copy(update={"status": SourceStatus.removed, "last_checked_at": now,
                                          "error": "page reports programme discontinued"}), None, True
        if page.content_hash == src.content_hash and src.status == SourceStatus.ok:
            report.append(f"unchanged  {src.id}: same content hash, extraction skipped")
            return _success(src, result, page.content_hash, now), None, False
        extracted = extract_source(adapter, page, now)
    except ExtractionError as exc:
        report.append(f"rejected   {src.id}: {exc}")
        return _failure(src, f"extraction rejected: {exc}", now), None, False
    count = sum(len(f) for f in (*extracted.programmes.values(), *extracted.scholarships.values()))
    report.append(f"extracted  {src.id}: {count} facts")
    if extracted.errors:  # failed rows keep last-known values; the hash stays old so the source is retried
        for pid, why in sorted(extracted.errors.items()):
            report.append(f"rejected   {pid}: {why[:ERROR_MAX]}")
        return _failure(src, f"rows rejected: {', '.join(sorted(extracted.errors))}", now), extracted, False
    return _success(src, result, page.content_hash, now), extracted, False


def _merge_all(pending: dict[str, dict[str, list[Evidenced]]], adapters: dict[str, ModuleType],
               programmes: dict[str, Programme], sources: dict[str, Source], originals: dict[str, Source],
               scholarship_ids: set[str], now: datetime, report: list[str]) -> list[ChangeEvent]:
    events: list[ChangeEvent] = []
    identities = {e.identity.id: e.identity for a in adapters.values() for e in programme_entries(a)}
    for pid, by_source in sorted(pending.items()):
        identity = identities[pid]
        old = programmes.get(pid)
        try:
            candidate = merge_programme(identity, old, by_source, now)
            errors = validate._programme_errors(candidate, set(sources), scholarship_ids)
            if errors:
                raise ExtractionError("; ".join(errors))
            if not _plausible(old, candidate):
                raise ExtractionError("implausible tuition change, needs review")
        except (ExtractionError, ValidationError) as exc:
            detail = str(exc).splitlines()[0] if isinstance(exc, ValidationError) else str(exc)
            report.append(f"rejected   {pid}: {detail[:ERROR_MAX]}")
            for sid in by_source:  # roll the source back so the same page is retried next run
                sources[sid] = _failure(originals[sid], f"update rejected: {detail}", now)
            continue
        programmes[pid] = candidate
        events += diff_programme(old, candidate, now)
    return events


def _merge_scholarships(pending: dict[str, dict[str, list[Evidenced]]], adapters: dict[str, ModuleType],
                        scholarships: dict[str, Scholarship], programmes: dict[str, Programme],
                        sources: dict[str, Source], originals: dict[str, Source], now: datetime,
                        report: list[str]) -> list[ChangeEvent]:
    events: list[ChangeEvent] = []
    for sid_, by_source in sorted(pending.items()):
        identity = next(e.identity for a in adapters.values() for e in scholarship_entries(a)
                        if e.identity.id == sid_)
        old = scholarships.get(sid_)
        try:
            candidate = merge_scholarship(identity, old, by_source)
            errors = validate._scholarship_errors(candidate, set(sources), set(programmes))
            if errors:
                raise ExtractionError("; ".join(errors))
        except (ExtractionError, ValidationError) as exc:
            detail = str(exc).splitlines()[0] if isinstance(exc, ValidationError) else str(exc)
            report.append(f"rejected   {sid_}: {detail[:ERROR_MAX]}")
            for source_id in by_source:
                sources[source_id] = _failure(originals[source_id], f"update rejected: {detail}", now)
            continue
        scholarships[sid_] = candidate
        events += diff_scholarship(old, candidate, now)
    return events


def _scholarship_states(scholarships: dict[str, Scholarship], sources: dict[str, Source]) -> None:
    """Removed or stale sources downgrade a scholarship; last-known values stay."""
    for sid_, s in list(scholarships.items()):
        states = {sources[i].status for i in s.source_ids if i in sources}
        if SourceStatus.removed in states:
            scholarships[sid_] = s.model_copy(update={"verification_status": VerificationStatus.needs_review})
        elif SourceStatus.stale in states and s.verification_status in (VerificationStatus.verified,
                                                                        VerificationStatus.unverified):
            scholarships[sid_] = s.model_copy(update={"verification_status": VerificationStatus.stale})


def _after_failures(programmes: dict[str, Programme], sources: dict[str, Source], removed_now: set[str],
                    now: datetime) -> list[ChangeEvent]:
    events: list[ChangeEvent] = []
    for pid, p in list(programmes.items()):
        states = {sources[s].status for s in p.sources if s in sources}
        if SourceStatus.removed in states and p.tuition_status != VerificationStatus.needs_review:
            programmes[pid] = p.model_copy(update={"tuition_status": VerificationStatus.needs_review})
            first = next(s for s in p.sources if s in removed_now) if removed_now & set(p.sources) else None
            if first:
                events.append(make_event(pid, "programme", p.name, None, first, VerificationStatus.needs_review,
                                         ChangeEventType.removed, now))
        elif SourceStatus.stale in states and p.tuition_status in (VerificationStatus.verified,
                                                                   VerificationStatus.unverified):
            programmes[pid] = p.model_copy(update={"tuition_status": VerificationStatus.stale})
    return events


def crawl(data: Mapping[str, list], adapters: dict[str, ModuleType], results: Mapping[str, FetchResult],
          now: datetime) -> Outcome:
    programmes = {p.id: p for p in data["programmes"]}
    scholarships = {s.id: s for s in data["scholarships"]}
    sources = {s.id: s for s in data["sources"]}
    originals = dict(sources)
    report: list[str] = []
    pending: dict[str, dict[str, list[Evidenced]]] = defaultdict(dict)
    pending_awards: dict[str, dict[str, list[Evidenced]]] = defaultdict(dict)
    removed_now: set[str] = set()
    for sid, result in sorted(results.items()):
        src, extracted, removed = _read_source(sources[sid], adapters[sid], result, now, report)
        sources[sid] = src
        if removed and originals[sid].status != SourceStatus.removed:
            removed_now.add(sid)
        extracted = extracted or Extracted({}, {}, {})
        for pid, rows in extracted.programmes.items():
            if rows:
                pending[pid][sid] = rows
        for award_id, rows in extracted.scholarships.items():
            if rows:
                pending_awards[award_id][sid] = rows
    events = _merge_all(pending, adapters, programmes, sources, originals, set(scholarships), now, report)
    events += _merge_scholarships(pending_awards, adapters, scholarships, programmes, sources, originals, now, report)
    events += _after_failures(programmes, sources, removed_now, now)
    _scholarship_states(scholarships, sources)
    return Outcome(sorted(programmes.values(), key=lambda p: p.id), sorted(scholarships.values(), key=lambda s: s.id),
                   sorted(sources.values(), key=lambda s: s.id), merge_events(data["changes"], events), report)


def _expect_adapter(src: Source, fingerprint: str | None) -> Source:
    """A changed adapter (new rows, new parsing) must re-read an unchanged page, so drop the cached hash."""
    if fingerprint is None or src.adapter_hash == fingerprint:
        return src
    return src.model_copy(update={"content_hash": None, "etag": None, "last_modified": None})


def _record_adapter(src: Source, fingerprint: str | None) -> Source:
    if fingerprint is None or src.status != SourceStatus.ok or src.content_hash is None:
        return src
    return src.model_copy(update={"adapter_hash": fingerprint})


def run(data_dir: Path, *, only: list[str] | None = None, dry_run: bool = False, fetcher: Fetcher | None = None,
        now: datetime | None = None, adapters: dict[str, ModuleType] | None = None) -> tuple[int, list[str]]:
    adapters = load_adapters() if adapters is None else adapters
    errors: list[str] = []
    data = validate.load(data_dir, errors)
    errors += validate.check(data)[0] if not errors else []
    if errors:
        return 1, [f"input data invalid, nothing written: {e}" for e in errors]
    now = now or datetime.now(UTC).replace(microsecond=0)
    registry = {s.id: s for s in data["sources"]}
    unknown = [s for s in (only or []) if s not in adapters or s not in registry]
    if unknown:
        return 2, [f"no adapter or registry entry for: {', '.join(unknown)}"]
    prints = {sid: adapter_fingerprint(adapters[sid]) for sid in (only or adapters) if sid in registry}
    registry = {sid: _expect_adapter(src, prints.get(sid)) for sid, src in registry.items()}
    data = {**data, "sources": list(registry.values())}
    chosen = [registry[sid] for sid in prints]
    selectors = {sid: a.SELECTOR for sid, a in adapters.items() if getattr(a, "SELECTOR", None)}
    fetch = fetcher or (lambda srcs: fetch_all(srcs, selectors=selectors))
    outcome = crawl(data, adapters, fetch(chosen), now)
    sources = [_record_adapter(s, prints.get(s.id)) for s in outcome.sources]
    outcome = replace(outcome, sources=sources)
    after = {"programmes": outcome.programmes, "scholarships": outcome.scholarships,
             "sources": outcome.sources, "changes": outcome.changes}
    problems = validate.check(after)[0]
    if problems:
        return 1, [*outcome.report, *[f"output invalid, nothing written: {p}" for p in problems]]
    if not dry_run:
        for name, rows in (("programmes", outcome.programmes), ("scholarships", outcome.scholarships),
                           ("sources", outcome.sources), ("changes", outcome.changes)):
            jsonio.write(data_dir / f"{name}.json", [r.model_dump(mode="json") for r in rows])
    return 0, outcome.report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=validate.DATA_DIR)
    parser.add_argument("--dry-run", action="store_true", help="fetch and report, write nothing")
    parser.add_argument("--only", action="append", metavar="SOURCE_ID", help="restrict to a source (repeatable)")
    args = parser.parse_args(argv)
    code, lines = run(args.data_dir, only=args.only, dry_run=args.dry_run)
    print("\n".join(lines), file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
