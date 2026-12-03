"""TU Delft institutional MSc rate; the table prints Dutch thousands (26.479) in one column per academic year."""

import re

from adapters.nl_tudelft_cs_msc_programme import IDENTITY
from facts import ExtractionError, Fact

SOURCE_ID = "src-nl-tudelft-msc-tuition-fees"
EXPECTED = ("tuition",)
YEARS = re.compile(r"^(\d{4})/\d{4}$")
MSC = re.compile(r"^MSc € (\d{1,3}(?:\.\d{3})+)$")


def extract(page):
    first = page.index(r"^Institutional rate$") + 1
    while not YEARS.match(page.lines[first]):  # the first mention is a sentence, the next is the table header
        first = page.index(r"^Institutional rate$", first) + 1
    if not YEARS.match(page.lines[first + 1]):
        raise ExtractionError("institutional rate table not found")
    years = [YEARS.match(page.lines[first + n])[1] for n in (0, 1)]
    if IDENTITY.academic_year not in years:
        raise ExtractionError("no column for the programme year")
    # Columns follow the year headers: BSc and MSc for the first year, then for the second.
    row = first + 4 + 2 * years.index(IDENTITY.academic_year)
    cell = MSC.match(page.lines[row])
    if not cell or not page.lines[row - 1].startswith("BSc"):
        raise ExtractionError("MSc institutional rate not found")
    amount = int(cell[1].replace(".", ""))
    value = {"tuition_raw": amount, "currency": "EUR", "tuition_basis": "per_year"}
    # The page never says "per year", so the basis is assumed.
    excerpt = page.excerpt(first - 1, row, cell[1])
    return [Fact("tuition", value, excerpt, IDENTITY.academic_year, assumed=True)]
