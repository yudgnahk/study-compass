"""Manaaki New Zealand Scholarships: Viet Nam is on the eligible Asian country list (postgraduate levels)."""

from builders import scholarship_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-nz-manaaki-eligible-countries"
SCHOLARSHIP = ScholarshipIdentity("nz-manaaki-scholarship", "Manaaki New Zealand Scholarships",
                                  "New Zealand Government (MFAT)", "NZ")
EXPECTED = ("scholarship",)
ASIAN_COUNTRIES = {"Cambodia": "KH", "Indonesia": "ID", "Lao PDR": "LA", "Malaysia": "MY", "Nepal": "NP",
                   "Philippines": "PH", "Thailand": "TH", "Timor-Leste": "TL", "Viet Nam": "VN"}


def extract(page):
    head = page.index(r"^Eligible Asian Countries$")
    names = [n.strip() for n in page.lines[head + 1].split(",")]
    if "Viet Nam" not in names or any(n not in ASIAN_COUNTRIES for n in names):
        raise ValueError("country list changed; review the code table")
    return [
        scholarship_fact(page, head, head + 1, "Viet Nam", international_eligible=True,
                         eligible_nationalities=sorted(ASIAN_COUNTRIES[n] for n in names)),
    ]
