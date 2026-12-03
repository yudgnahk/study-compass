"""Utrecht University MSc Artificial Intelligence: key facts block with the 2027-2028 institutional fee."""

from builders import duration_fact, name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-nl-uu-ai-programme"
IDENTITY = Identity("nl-uu-master-ai-2027", "Utrecht University", "NL", "master",
                    ("Artificial Intelligence",), "2027")
EXPECTED = ("name", "duration_months", "tuition")


def extract(page):
    degree = page.index(r"^Degree:$")
    duration = page.index(r"^Study duration:$", degree)
    fee = page.index(r"^Non-EU/EEA students \(institutional fee\) \d{4}-\d{4}:", duration)
    return [
        name_fact(page, degree + 1, page.lines[degree + 1], None),
        duration_fact(page, duration + 1, None),
        # The page does not say "per year", so the basis is assumed.
        tuition_fact(page, fee, basis="per_year", year=academic_year_of(page.lines[fee]), assumed_basis=True,
                     after=r"\d{4}-\d{4}:"),
    ]
