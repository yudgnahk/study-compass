"""Radboud MSc AI (Human Centered Intelligent Systems) 2027-2028 institutional non-EEA fee."""

from adapters.nl_radboud_hcis_admission import IDENTITY
from builders import note_fact, tuition_fact
from parsing import academic_year_of

SOURCE_ID = "src-nl-radboud-hcis-tuition"
EXPECTED = ("tuition", "tuition_note")


def extract(page):
    year = page.index(r"^Academic year \d{4}")
    label = page.index(r"^Institutional tuition fee non-EEA$", year)
    notice = page.index(r"^\* The institutional tuition fees are still subject to change\.$", label)
    return [
        # The page never says "per year", so the basis is assumed.
        tuition_fact(page, label + 1, basis="per_year", year=academic_year_of(page.lines[year]), assumed_basis=True,
                     first=year, last=label + 1),
        note_fact(page, label + 1, notice, "subject to change", "Institutional fees are still subject to change"),
    ]
