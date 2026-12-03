"""Manaaki New Zealand Scholarships: tertiary application window for the 2027 intake."""

from adapters.nz_manaaki_eligible_countries import SCHOLARSHIP
from builders import deadline_entry, scholarship_fact
from parsing import parse_date

SOURCE_ID = "src-nz-manaaki-tertiary-dates"
EXPECTED = ("scholarship",)


def extract(page):
    line = page.index(r"^The application portal for the \d{4} Manaaki New Zealand Scholarships tertiary intake")
    closing = parse_date(page.lines[line].split(" and close on ", 1)[1])
    return [scholarship_fact(page, line, line, "close",
                             deadlines=[deadline_entry(closing, "2027 tertiary intake (portal 1-31 March 2027)")])]
