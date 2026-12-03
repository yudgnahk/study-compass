"""Waikato Master of Business and Management: name, duration and points (the fee comes from the shared fee table)."""

from builders import credits_fact, duration_fact, name_fact
from facts import Identity

SOURCE_ID = "src-nz-waikato-mbm-programme"
IDENTITY = Identity("nz-waikato-master-business-management-2027", "University of Waikato", "NZ", "master",
                    ("Business", "Management"), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    summary = page.index(r"^\d+ points, \d+ months full-time")
    return [
        name_fact(page, 0, page.lines[0].split(" | ")[0], None),
        duration_fact(page, summary, None),
        credits_fact(page, summary, None),
    ]
