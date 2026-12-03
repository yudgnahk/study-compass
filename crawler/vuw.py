"""Shared reading of the Victoria University of Wellington qualification pages (not an adapter)."""

import re

from builders import duration_fact, intake_fact, name_fact, note_fact
from facts import ExtractionError, Fact
from parsing import parse_date

TERM_RE = re.compile(r"^(\d{4}) – Trimester (\d)$")
ABBR = {m[:3]: m for m in ("January", "February", "March", "April", "May", "June", "July", "August", "September",
                           "October", "November", "December")}
NO_INTL = "International applications are not available"


def programme_facts(page, programme_id: str, *, intl_dates: bool):
    """Name, duration and points from "At a glance"; international intakes or the "not available" note."""
    glance = page.index(r"^At a glance$")
    duration = page.index(r"^Duration$", glance)
    points = page.index(r"^Points$", glance)
    facts = [name_fact(page, 0, page.lines[0].split(" | ")[0], None),
             duration_fact(page, duration + 1, None),
             _credits(page, points)]
    if page.find(rf"^{NO_INTL}$", glance, duration):
        facts.append(note_fact(page, glance, glance + 1, "International", "VUW: international applications are not available"))
    elif intl_dates:
        facts += _international_intakes(page, programme_id)
    return facts


def _credits(page, points: int) -> Fact:
    value = page.lines[points + 1]
    if not value.isdigit():
        raise ExtractionError("points not parseable")
    return Fact("credits", int(value), page.excerpt(points, points + 1, value))


def _date(text: str) -> str | None:
    """"7 Dec 2026" as an ISO date (parse_date only knows full month names)."""
    day, month, year = (text.split() + ["", "", ""])[:3]
    return parse_date(f"{day} {ABBR.get(month, month)} {year}")


def _international_intakes(page, programme_id: str):
    # The page prints the domestic dates block first and the (hidden) international block second, unlabelled.
    start = page.index(r"^Important dates$")
    rows = [i for i in range(start, start + 40) if i < len(page.lines) and TERM_RE.match(page.lines[i])]
    if len(rows) < 2 or len(rows) % 2:
        raise ExtractionError("expected a domestic and an international dates block")
    facts = []
    for i in rows[len(rows) // 2 :]:
        year, term = TERM_RE.match(page.lines[i]).groups()
        apply_by, begin = _date(page.lines[i + 2]), _date(page.lines[i + 4])
        if page.lines[i + 1] != "Apply by" or page.lines[i + 3] != "Start study" or not apply_by or not begin:
            raise ExtractionError("intake dates not parseable")
        slug = f"t{term}"
        for key, value, at, token in (("application_deadline", apply_by, i + 2, page.lines[i + 2].split()[0]),
                                      ("start_date", begin, i + 4, page.lines[i + 4].split()[0])):
            facts.append(intake_fact(page, programme_id, slug, key=key, value=value, first=i, last=at, token=token, year=year))
    return facts
