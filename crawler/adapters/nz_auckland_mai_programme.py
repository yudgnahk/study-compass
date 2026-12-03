"""University of Auckland Master of Artificial Intelligence: 2027 international fee range, start and closing dates."""

import re

from builders import intake_fact, name_fact, range_fact
from facts import Identity
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-nz-auckland-mai-programme"
IDENTITY = Identity("nz-auckland-master-ai-2027", "University of Auckland", "NZ", "master",
                    ("AI",), "2027")
EXPECTED = ("name", "tuition_range", "intake")
START_RE = r"^(\d{4}) Semester One . (\d{1,2} \w+)$"


def extract(page):
    fees = page.index(r"^\d{4} fees$")
    intl = page.index(r"^International students$", fees)
    facts = [
        name_fact(page, 0, page.lines[0].split(" – ")[0], None),
        # Printed as a range ("NZ$57,292 – $57,293") and kept as one.
        range_fact(page, intl + 1, basis="per_year", year=academic_year_of(page.lines[fees])),
    ]
    start = page.index(START_RE, page.index(r"^Next start date$"))
    m = re.match(START_RE, page.lines[start])
    facts.append(intake_fact(page, IDENTITY.id, "sem1", key="start_date", value=parse_date(f"{m[2]} {m[1]}"),
                             first=start, last=start, token=m[2].split()[0], year=m[1]))
    closing = page.index(r"^Application closing dates$")
    label = page.index(r"^Semester One \d{4}$", closing)
    facts.append(intake_fact(page, IDENTITY.id, "sem1", key="application_deadline",
                             value=parse_date(page.lines[label + 1]), first=label, last=label + 1,
                             token=page.lines[label + 1].split()[0], year=academic_year_of(page.lines[label])))
    return facts
