"""Manaaki New Zealand Scholarships: the page calls selection very competitive."""

from adapters.nz_manaaki_eligible_countries import SCHOLARSHIP
from builders import scholarship_fact

SOURCE_ID = "src-nz-manaaki-selection"
EXPECTED = ("scholarship",)


def extract(page):
    line = page.index(r"^The selection process is very competitive$")
    return [scholarship_fact(page, line, line + 1, "competitive", competitive=True)]
