"""Waikato VCIES South-East Asia web page: its all-levels headline is kept as text only (the regulations give the per-level cap)."""

from adapters.nz_waikato_vcies_sea_regulations import SCHOLARSHIP  # noqa: F401  (same record as the regulations)
from builders import scholarship_fact

SOURCE_ID = "src-nz-waikato-vcies-sea-scholarship"
EXPECTED = ("scholarship",)


def extract(page):
    value = page.index(r"^Up to NZD\$[\d,]+ towards tuition fees$")
    levels = page.index(r"^Study level\(s\)$", value)
    # "Up to" for every level listed, not for a Master's: text only, never a tuition_amount.
    text = f"Page headline for all study levels: {page.lines[value]}; study levels: {page.lines[levels + 1]}"
    return [scholarship_fact(page, value, levels + 1, "Up", eligibility_text=text)]
