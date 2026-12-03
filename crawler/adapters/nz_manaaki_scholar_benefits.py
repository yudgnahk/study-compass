"""Manaaki New Zealand Scholarships: full tuition plus a living allowance (no amounts printed)."""

from adapters.nz_manaaki_eligible_countries import SCHOLARSHIP
from builders import scholarship_fact

SOURCE_ID = "src-nz-manaaki-scholar-benefits"
EXPECTED = ("scholarship",)


def extract(page):
    tuition = page.index(r"^Full tuition fees\.$")
    living = page.index(r"^Living allowance\.", tuition)
    # Tuition is a 100% waiver; the living allowance is a stipend of unstated amount, kept apart.
    return [
        scholarship_fact(page, tuition, living, "Full", tuition_percent=100.0, award_type="mixed",
                         amount_levels=["master", "phd"]),
    ]
