"""University of Auckland Master of Business Analytics: fee, duration, points, start and closing dates."""

import re

from builders import credits_fact, duration_fact, intake_fact, name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-nz-auckland-mbusan-programme"
IDENTITY = Identity("nz-auckland-master-ba-2027", "University of Auckland", "NZ", "master",
                    ("Business Analytics",), "2027")
EXPECTED = ("name", "duration_months", "credits", "tuition", "intake")
START_RE = r"^(\d{4}) Quarter (Two|Four) . (\d{1,2} \w+)$"
SLUGS = {"Two": "q2", "Four": "q4"}


def extract(page):
    fees = page.index(r"^\d{4} fees$")
    intl = page.index(r"^International students: NZ\$", fees)
    duration = page.index(r"^Duration$")
    points = page.index(r"^\d+ points: Taught masters$")
    facts = [
        name_fact(page, 0, page.lines[0].split(" – ")[0], None),
        duration_fact(page, duration + 1, None),
        credits_fact(page, points, None),
        tuition_fact(page, intl, basis="full_programme", year=academic_year_of(page.lines[fees]),
                     first=fees, last=intl, after=r"International students:"),
    ]
    for i in range(page.index(r"^Next start date$") + 1, page.index(r"^Available locations$")):
        if m := re.match(START_RE, page.lines[i]):
            facts.append(intake_fact(page, IDENTITY.id, SLUGS[m[2]], key="start_date",
                                     value=parse_date(f"{m[3]} {m[1]}"), first=i, last=i,
                                     token=m[3].split()[0], year=m[1]))
    closing = page.index(r"^Application closing dates$")
    for sem, slug in SLUGS.items():
        label = page.index(rf"^Quarter {sem} \d{{4}}$", closing)
        intl_label = page.index(r"^International$", label)
        date_line = page.lines[intl_label + 1]
        facts.append(intake_fact(page, IDENTITY.id, slug, key="application_deadline",
                                 value=parse_date(date_line), first=label, last=intl_label + 1,
                                 token=date_line.split()[0], year=academic_year_of(page.lines[label])))
    return facts
