"""Massey international fee table: 2027 estimates for the Master of Finance and Master of Management."""

import re

from adapters.nz_massey_mfin_programme import IDENTITY as FINANCE
from adapters.nz_massey_mmgt_programme import IDENTITY as MANAGEMENT
from builders import note_fact, range_fact, tuition_fact
from facts import ProgrammeEntry
from parsing import academic_year_of

SOURCE_ID = "src-nz-massey-intl-tuition-fees"


def _row(page, label):
    """Label index and fee year inside the Master's degrees table (the heading also appears in the menu)."""
    start = page.index(r"^Master's degrees$")
    while not re.match(r"^The estimates are for 1 year", " ".join(page.lines[start + 1 : start + 2])):
        start = page.index(r"^Master's degrees$", start + 1)
    i = page.index(rf"^{re.escape(label)}$", start)
    return i, academic_year_of(page.lines[i + 1])


def finance(page):
    i, year = _row(page, "Master of Finance")
    # Bare "$" (NZD assumed) keeps the fee unverified.
    return [range_fact(page, i + 2, basis="full_programme", year=year, assumed_currency="NZD"),
            note_fact(page, i + 2, i + 2, "180", "Higher amount is for 180 credits")]


def management(page):
    i, year = _row(page, "Master of Management")
    return [tuition_fact(page, i + 2, basis="full_programme", year=year, assumed_currency="NZD",
                         first=i, last=i + 2)]


PROGRAMMES = [ProgrammeEntry(FINANCE, ("tuition_range",), finance),
              ProgrammeEntry(MANAGEMENT, ("tuition",), management)]
