"""VUW 2027 international per-point fees: the Commerce postgraduate rate for the Master of Commerce (an estimate)."""

from builders import tuition_fact
from facts import ExtractionError

from adapters.nz_vuw_mcom_programme import IDENTITY

SOURCE_ID = "src-nz-vuw-international-fees"
EXPECTED = ("tuition",)
SELECTOR = "main#content"  # the site menu links "Historical and discontinued grades"
PRICED_CREDITS = 120


def extract(page):
    year = page.index(r"^for 2027$")
    table = page.index(r"^Postgraduate \(most courses\)$", year)
    row = page.index(r"^Commerce$", table, table + 14)
    fee = page.index(r"^\d[\d,]*\.\d{2}$", row + 2, row + 4)
    if "120 points" not in page.lines[table + 2]:
        raise ExtractionError("table is not priced per 120 points")
    # Bare "$" means NZD is assumed; the Commerce rate is the page's subject area, not named for the MCom.
    return [tuition_fact(page, fee, basis="per_credits", credits=PRICED_CREDITS, year="2027", assumed_currency="NZD",
                         first=row, last=fee)]
