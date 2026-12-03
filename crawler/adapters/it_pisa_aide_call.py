"""Pisa call for international applicants (AY 2027/28): strict deadline and the 2026/27 country-based fee range."""

from adapters.it_pisa_aide_programme import IDENTITY
from builders import intake_fact, range_fact
from facts import ExtractionError
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-it-pisa-aide-call-international"
EXPECTED = ("intake", "tuition_range")


def extract(page):
    call = page.index(r"in the Academic Year \d{4}/\d{2}")
    head = page.index(r"^Application deadline$", call)
    date = parse_date(page.lines[head + 1])
    if date is None:
        raise ExtractionError("deadline not parseable")
    fees = page.index(r"^University fees are set each year", head)
    year = academic_year_of(page.lines[call])
    return [
        intake_fact(page, IDENTITY.id, "main", key="application_deadline", value=date, first=head, last=head + 1,
                    token="February", year=year),
        range_fact(page, fees, basis="per_year", year=academic_year_of(page.lines[fees]),
                   after="fees ranged from"),
    ]
