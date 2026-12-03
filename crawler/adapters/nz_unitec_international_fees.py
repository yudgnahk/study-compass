"""Unitec international fees 2027: the Master Applied Business row; the fee covers 120 of its 180 credits."""

from builders import tuition_fact

from adapters.nz_unitec_mab import IDENTITY

SOURCE_ID = "src-nz-unitec-international-fees"
EXPECTED = ("tuition",)
PRICED_CREDITS = 120


def extract(page):
    intro = page.index(r"^International tuition fees for 2027 intakes are as per the following table\.$")
    row = page.index(r"^Master Applied Business$", intro)
    fee = page.index(r"^\d[\d,]*\.\d{2}$", row, row + 7)
    # The 120-credit basis is stated on the programme page, not this table, and "$" is bare: unverified.
    return [tuition_fact(page, fee, basis="per_credits", credits=PRICED_CREDITS, year="2027", assumed_currency="NZD",
                         assumed_basis=True, first=row, last=fee)]
