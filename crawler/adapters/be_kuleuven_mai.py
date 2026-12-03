"""KU Leuven Advanced Master of AI: non-EEA deadline and the 2026-27 standard fee (the page states no fee basis)."""

from builders import intake_fact, tuition_fact
from facts import ExtractionError, Identity
from parsing import academic_year_of, parse_us_date

SOURCE_ID = "src-be-kuleuven-mai-application"
IDENTITY = Identity("be-kuleuven-master-ai-2027", "KU Leuven", "BE", "master", ("AI",), "2027")
EXPECTED = ("tuition", "intake")


def extract(page):
    year_line = page.index(r"^for the academic year \d{4}-\d{4}:?$")
    deadline = page.index(r"^for non-EEA-citizens: before ", year_line)
    date = parse_us_date(page.lines[deadline])
    if date is None:
        raise ExtractionError("deadline not parseable")
    fee = page.index(r"^Tuition fee \d{4}-\d{4}")
    standard = page.index(r"^For all the other admitted students", fee)
    return [
        tuition_fact(page, standard + 1, span=2, basis="unknown", year=academic_year_of(page.lines[fee]),
                     eu=True, first=standard, last=standard + 2),
        intake_fact(page, IDENTITY.id, "main", key="application_deadline", value=date,
                    first=year_line, last=deadline, token="March", year=academic_year_of(page.lines[year_line])),
    ]
