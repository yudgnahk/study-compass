"""Waikato Master of Management, Tauranga-only Marketing and FinTech specialisations (one page, two programmes)."""

import re

from builders import credits_fact, duration_fact, intake_fact, name_fact
from facts import Identity, ProgrammeEntry
from parsing import parse_date

SOURCE_ID = "src-nz-waikato-mmgt-programme"
MARKETING = Identity("nz-waikato-master-management-marketing-2027", "University of Waikato", "NZ", "master",
                     ("Management", "Marketing"), "2027")
FINTECH = Identity("nz-waikato-master-management-fintech-2027", "University of Waikato", "NZ", "master",
                   ("Management", "Finance"), "2027")
FINTECH_NAME = "Master of Management in Finance and Technology (FinTech)"


def _common(page, name):
    summary = page.index(r"^\d+ points, \d+ months \(full-time")
    heading = page.index(rf"^{re.escape(name)}$")
    return [name_fact(page, heading, name, None), duration_fact(page, summary, None),
            credits_fact(page, summary, None)]


def marketing(page):
    return _common(page, "Master of Management in Marketing")


def fintech(page):
    label = page.index(r"^Finance and Technology$")
    start = page.index(r"^\(starting [A-Za-z]+ \d{4}\)$", label, label + 4)
    date = parse_date(page.lines[start])
    intake = intake_fact(page, FINTECH.id, "start", key="start_date", value=date, first=label, last=start,
                         token="starting", year=date[:4])
    return [*_common(page, FINTECH_NAME), intake]


PROGRAMMES = [ProgrammeEntry(MARKETING, ("name", "duration_months", "credits"), marketing),
              ProgrammeEntry(FINTECH, ("name", "duration_months", "credits", "intake"), fintech)]
