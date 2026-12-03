"""Victoria University of Wellington Master of Global Business: programme facts; the page says no international applications."""

from facts import Identity
from vuw import programme_facts

SOURCE_ID = "src-nz-vuw-mgb-programme"
IDENTITY = Identity("nz-vuw-master-global-business-2027", "Victoria University of Wellington", "NZ", "master",
                    ("Business",), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    return programme_facts(page, IDENTITY.id, intl_dates=False)
