"""University of Canterbury international postgraduate fee estimates: the MAI special programme fee."""

from adapters.nz_canterbury_mai import IDENTITY
from builders import tuition_fact

SOURCE_ID = "src-nz-canterbury-pg-intl-fee-estimates"
EXPECTED = ("tuition",)


def extract(page):
    heading = page.index(r"^Master of Artificial Intelligence \(MAI\)$")
    fee = page.index(r"^2027 Special Programme Fee: ", heading, heading + 4)
    # Bare "$" (NZD assumed) keeps the fee unverified.
    return [tuition_fact(page, fee, basis="full_programme", year="2027", assumed_currency="NZD",
                         first=heading, last=fee, after="Special Programme Fee:")]
