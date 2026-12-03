"""KU Leuven MAI fee waiver page: only the programme name is used (a Scholarship record needs a pipeline change)."""

from adapters.be_kuleuven_mai import IDENTITY
from builders import name_fact
from parsing import academic_year_of

SOURCE_ID = "src-be-kuleuven-mai-fee-waiver"
EXPECTED = ("name",)


def extract(page):
    year = page.index(r"^Academic year$")
    label = page.index(r"^Eligible programme\(s\)$", year)
    return [name_fact(page, label, page.lines[label + 1], academic_year_of(page.lines[year + 1]), last=label + 1)]
