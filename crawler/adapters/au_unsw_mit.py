"""UNSW Master of Information Technology: programme page (international full fee, labelled 2026)."""

from builders import duration_fact, name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-au-unsw-mit-programme"
IDENTITY = Identity("au-unsw-master-it-2027", "UNSW Sydney", "AU", "master",
                    ("Information Technology",), "2026")  # the page labels its fees 2026; the id is the registry's
EXPECTED = ("name", "duration_months", "tuition")


def extract(page):
    duration = page.index(r"^Duration$")
    fee = page.index(r"^\d{4} Indicative full fee to complete degree$")
    year = academic_year_of(page.lines[fee])
    return [
        name_fact(page, 0, page.lines[0], None),
        duration_fact(page, duration + 2, None),
        # The page prints a bare "$" (AUD assumed), so this stays unverified.
        tuition_fact(page, fee + 1, basis="full_programme", year=year, assumed_currency="AUD",
                     first=fee, last=fee + 1),
    ]
