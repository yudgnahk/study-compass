"""UNSW Master of Information Technology: programme page (international full fee, labelled 2026)."""

from builders import duration_fact, name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-au-unsw-mit-programme"
IDENTITY = Identity("au-unsw-master-it-2026", "UNSW Sydney", "AU", "master",
                    ("Information Technology",), "2026")  # the only page found is the 2026 one
EXPECTED = ("name", "duration_months", "tuition")


def extract(page):
    duration = page.index(r"^Duration$")
    fee = page.index(r"^\d{4} Indicative full fee to complete degree$")
    year = academic_year_of(page.lines[fee])
    return [
        name_fact(page, 0, page.lines[0], None),
        duration_fact(page, duration + 2, None),
        # A bare "$" means AUD is assumed, so this stays unverified.
        tuition_fact(page, fee + 1, basis="full_programme", year=year, assumed_currency="AUD",
                     first=fee, last=fee + 1),
    ]
