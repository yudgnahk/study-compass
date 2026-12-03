"""Victoria University of Wellington Master of Commerce: programme facts (the fee comes from nz_vuw_international_fees)."""

from facts import Identity
from vuw import programme_facts

SOURCE_ID = "src-nz-vuw-mcom-programme"
IDENTITY = Identity("nz-vuw-master-commerce-2027", "Victoria University of Wellington", "NZ", "master",
                    ("Business", "Finance"), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    return programme_facts(page, IDENTITY.id, intl_dates=True)
