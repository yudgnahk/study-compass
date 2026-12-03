"""University of Auckland Master of Data Science: programme page (fee table, start dates, closing dates)."""

import re

from builders import intake_fact, name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-nz-auckland-mds-programme"
IDENTITY = Identity("nz-auckland-master-ds-2027", "University of Auckland", "NZ", "master",
                    ("Data Science",), "2027")
EXPECTED = ("name", "tuition", "intake")
START_RE = r"^(\d{4}) Semester (One|Two) . (\d{1,2} \w+)$"
SLUGS = {"One": "sem1", "Two": "sem2"}


def extract(page):
    fees = page.index(r"^\d{4} fees$")
    intl = page.index(r"^International students$", fees)
    facts = [
        name_fact(page, 0, page.lines[0].split(" – ")[0], None),
        tuition_fact(page, intl + 1, basis="per_year", year=academic_year_of(page.lines[fees]),
                     first=fees, last=intl + 1),
    ]
    closing = page.index(r"^Application closing dates$")
    for i in range(page.index(r"^Next start date$") + 1, page.index(r"^Available locations$")):
        m = re.match(START_RE, page.lines[i])
        if m:
            start = parse_date(f"{m[3]} {m[1]}")
            facts.append(intake_fact(page, IDENTITY.id, SLUGS[m[2]], key="start_date", value=start,
                                     first=i, last=i, token=m[3].split()[0], year=m[1]))
    for sem, slug in SLUGS.items():
        label = page.index(rf"^Semester {sem} \d{{4}}$", closing)
        date_line = parse_date(page.lines[label + 1])
        facts.append(intake_fact(page, IDENTITY.id, slug, key="application_deadline", value=date_line,
                                 first=label, last=label + 1, token=page.lines[label + 1].split()[0],
                                 year=academic_year_of(page.lines[label])))
    return facts
