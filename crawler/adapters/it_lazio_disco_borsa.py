"""Lazio DiSCo regional scholarship 2026/27 (Italian page): monetary grant by residence status, standard ISEE band."""

from builders import scholarship_fact
from facts import ScholarshipIdentity
from parsing import parse_eu_amount

SOURCE_ID = "src-it-lazio-disco-borsa-fuori-sede"
SCHOLARSHIP = ScholarshipIdentity("it-lazio-disco-borsa-di-studio", "Lazio DiSCo Regional Scholarship (Borsa di studio)",
                                  "Lazio DiSCo", "IT")
EXPECTED = ("scholarship",)


def extract(page):
    example = page.index(r"^La differenza è sostanziale e riguarda l.importo della borsa")
    grant = page.index(r"^ha diritto a una borsa di$", example)
    amount = parse_eu_amount(page.lines[grant + 1])
    return [
        # Stored as a cap: the page quotes the standard ISEE band (100%) for the off-campus ("fuori sede") status.
        scholarship_fact(page, example, grant + 1, page.lines[grant + 1].lstrip("€ "), stipend_amount=amount,
                         currency="EUR", amount_is_cap=True,
                         award_period="Monetary grant for the standard ISEE band (100%) and fuori sede status"),
    ]
