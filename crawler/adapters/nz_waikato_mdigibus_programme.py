"""Waikato Master of Digital Business: name and the 12-month full-time route (120 or 180 points, so no points)."""

from builders import duration_fact, name_fact
from facts import Identity

SOURCE_ID = "src-nz-waikato-mdigibus-programme"
IDENTITY = Identity("nz-waikato-master-digital-business-2027", "University of Waikato", "NZ", "master",
                    ("Business", "Digital"), "2027")
EXPECTED = ("name", "duration_months")


def extract(page):
    summary = page.index(r"^180 points, \d+ months \(full-time")
    return [
        name_fact(page, 0, page.lines[0].split(" | ")[0], None),
        duration_fact(page, summary, None),
    ]
