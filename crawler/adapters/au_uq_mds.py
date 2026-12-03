"""University of Queensland Master of Data Science: fee table on the programme page."""

from builders import name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-au-uq-mds-programme"
IDENTITY = Identity("au-uq-master-ds-2027", "The University of Queensland", "AU", "master",
                    ("Data Science",), "2027")
EXPECTED = ("name", "tuition")


def extract(page):
    anchor = page.index(r"Approximate yearly cost of full-time tuition")
    amount = page.index(r"^AUD\s*\$[\d,]+", anchor, anchor + 3)
    year = academic_year_of(page.lines[amount + 1])
    return [
        name_fact(page, 0, page.lines[0].split(" - ")[0], None),
        tuition_fact(page, amount, basis="per_year", year=year, first=amount - 1, last=amount + 1),
    ]
