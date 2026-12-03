"""PoliMi September 2027 intake start; deadlines differ per study area, so no single deadline is recorded."""

from adapters.it_polimi_fees import IDENTITY
from builders import intake_fact, name_fact
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-it-polimi-lm-deadlines"
EXPECTED = ("name", "intake")


def extract(page):
    admission = page.index(r"^Admission to laurea magistrale$")
    year_line = page.index(r"^Academic year \d{4}-\d{4}")
    intake = page.index(r"^[A-Za-z]+ \d{4} intake \(1st semester\) - General call$", year_line)
    return [
        name_fact(page, admission, "Laurea Magistrale", None),
        intake_fact(page, IDENTITY.id, "sep", key="start_date", value=parse_date(page.lines[intake]),
                    first=intake, last=intake, token="intake", year=academic_year_of(page.lines[year_line])),
    ]
