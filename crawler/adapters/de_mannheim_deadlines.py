"""Mannheim MMDS application windows; fall/spring years come from the page prose because the table header is stale."""

import re

from adapters.de_mannheim_mmds import IDENTITY
from builders import intake_fact, name_fact
from parsing import parse_date

SOURCE_ID = "src-de-mannheim-application-deadlines"
EXPECTED = ("name", "intake")
ROW = "Mannheim Master in Data Science (taught in English)"
WINDOW_END = re.compile(r"[–-]\s*(\d{1,2} [A-Za-z]+)\s*$")


def _deadline(page, line: int, year: str) -> str | None:
    m = WINDOW_END.search(page.lines[line])
    return parse_date(f"{m[1]} {year}") if m else None


def extract(page):
    masters = page.index(r"^Master's Programs$")
    fall_text = page.index(r"^fall semester \d{4}/$", masters)
    fall_year = re.search(r"(\d{4})\s*$", page.lines[fall_text + 1]).group(1)
    spring_text = page.index(r"^spring semester \d{4}$", fall_text)
    spring_year = re.search(r"(\d{4})\.?\s*$", page.lines[spring_text + 2]).group(1)
    row = page.index(rf"^{re.escape(ROW)}$", spring_text)
    facts = [name_fact(page, row, "Mannheim Master in Data Science", None, last=row + 2)]
    for slug, line, year in (("fall", row + 1, fall_year), ("spring", row + 2, spring_year)):
        if (value := _deadline(page, line, year)) is not None:
            facts.append(intake_fact(page, IDENTITY.id, slug, key="application_deadline", value=value,
                                     first=row, last=row + 2, token="Master", year=None))
    return facts
