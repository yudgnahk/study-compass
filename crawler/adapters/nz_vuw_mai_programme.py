"""Victoria University of Wellington Master of Artificial Intelligence: programme facts; the page says no international applications."""

from facts import Identity
from vuw import programme_facts

SOURCE_ID = "src-nz-vuw-mai-programme"
IDENTITY = Identity("nz-vuw-master-ai-2027", "Victoria University of Wellington", "NZ", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    return programme_facts(page, IDENTITY.id, intl_dates=False)
