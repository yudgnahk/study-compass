"""Unitec international fees 2027: the Master Applied Business row, a fee the page does not tie to a credit total."""

from builders import tuition_fact

from adapters.nz_unitec_mab import IDENTITY

SOURCE_ID = "src-nz-unitec-international-fees"
EXPECTED = ("tuition",)


def extract(page):
    intro = page.index(r"^International tuition fees for 2027 intakes are as per the following table\.$")
    row = page.index(r"^Master Applied Business$", intro)
    fee = page.index(r"^\d[\d,]*\.\d{2}$", row, row + 7)
    # Basis unknown and bare "$": the amount is stored as printed, never scaled to a total.
    return [tuition_fact(page, fee, basis="unknown", year="2027", assumed_currency="NZD", first=row, last=fee)]
