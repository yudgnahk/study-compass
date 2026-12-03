"""Tuebingen MSc Machine Learning admission page: deadline, non-EU tuition per semester and the semester fee."""

import re
from datetime import date

from adapters.de_tuebingen_ml_programme import IDENTITY
from builders import intake_fact, other_fee_fact, tuition_fact
from facts import ExtractionError
from parsing import MONTHS

SOURCE_ID = "src-de-tuebingen-ml-admission"
EXPECTED = ("tuition", "intake")
DEADLINE_RE = re.compile(r"program is (" + "|".join(MONTHS) + r") (\d{1,2})(?:st|nd|rd|th)?, (\d{4})", re.I)


def _deadline(line: str) -> tuple[str, str]:
    m = DEADLINE_RE.search(line)
    if not m:
        raise ExtractionError("deadline not parseable")
    month = MONTHS.index(m[1].lower()) + 1
    return date(int(m[3]), month, int(m[2])).isoformat(), f"{m[1]} {m[2]}"


def extract(page):
    line = page.index(r"The deadline for applications for the Machine Learning Master program is")
    iso, token = _deadline(page.lines[line])
    fee = page.index(r"^Note that non-EU citizens have to pay [\d,]+ Euros per semester$")
    semester = page.index(r"^in addition to the regular semester fees of about [\d,]+ Euros", fee)
    return [
        intake_fact(page, IDENTITY.id, "winter", key="application_deadline", value=iso, first=line, last=line,
                    token=token.split()[0], year=None),
        tuition_fact(page, fee, basis="per_semester", year=None, after=r"have to pay", span=2),
        other_fee_fact(page, semester, label="Semester fee (about)", amount=200, currency="EUR", token="200"),
    ]
