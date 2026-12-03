"""University of Galway postgraduate fee table: the CS-AI row; the non-EU figure is the total including levies."""

from adapters.ie_galway_cs_ai_programme import IDENTITY
from builders import note_fact, tuition_fact
from parsing import academic_year_of

SOURCE_ID = "src-ie-galway-pg-fees-2027-28"
EXPECTED = ("tuition", "tuition_note")
NOTE = "Non-EU total fee including levies, as printed in the College of Science and Engineering table."


def extract(page):
    row = page.index(r"^1MAI1$")
    heading = max(i for i in range(row) if page.lines[i] == "International (non-EU) Fee")
    non_eu = row + 3
    return [
        tuition_fact(page, non_eu, basis="per_year", year=academic_year_of(page.lines[non_eu]), first=row,
                     last=non_eu),
        note_fact(page, heading, heading + 1, "(Total", NOTE),
    ]
