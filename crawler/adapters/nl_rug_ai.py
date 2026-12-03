"""University of Groningen MSc Artificial Intelligence: facts, deadline table and fee table on one page."""

from builders import credits_fact, duration_fact, intake_fact, name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-nl-rug-ai-programme"
IDENTITY = Identity("nl-rug-master-ai-2027", "University of Groningen", "NL", "master",
                    ("Artificial Intelligence",), "2027")
EXPECTED = ("name", "duration_months", "credits", "tuition", "intake")


def extract(page):
    degree = page.index(r"^Degree$")
    duration = page.index(r"^Duration$", degree)
    deadlines = page.index(r"^Application deadlines$")
    row = page.index(r"^non-EU/EEA students$", deadlines)
    fees = page.index(r"^Tuition fees$", row)
    fee_row = next(i for i in range(fees, len(page.lines) - 3)
                   if page.lines[i] == "non-EU/EEA" and academic_year_of(page.lines[i + 1]) == IDENTITY.academic_year)
    year = academic_year_of(page.lines[fee_row + 1])
    deadline, start = page.lines[row + 1], page.lines[row + 2]
    return [
        name_fact(page, degree + 1, page.lines[degree + 1], None),
        duration_fact(page, duration + 1, None),
        credits_fact(page, duration + 1, None),
        # The table never says "per year", so the basis is assumed.
        tuition_fact(page, fee_row + 2, basis="per_year", year=year, assumed_basis=True,
                     first=fee_row, last=fee_row + 3),
        intake_fact(page, IDENTITY.id, "sep", key="application_deadline", value=parse_date(deadline),
                    first=row, last=row + 2, token=deadline.split()[0], year=academic_year_of(deadline)),
        intake_fact(page, IDENTITY.id, "sep", key="start_date", value=parse_date(start),
                    first=row, last=row + 2, token=start.split()[0], year=academic_year_of(start)),
    ]
