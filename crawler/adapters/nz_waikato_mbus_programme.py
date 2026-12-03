"""Waikato Master of Business: name only; the 120 or 180 point path leaves duration and points ambiguous."""

from builders import name_fact
from facts import Identity

SOURCE_ID = "src-nz-waikato-mbus-programme"
IDENTITY = Identity("nz-waikato-master-business-2027", "University of Waikato", "NZ", "master",
                    ("Business",), "2027")
EXPECTED = ("name",)


def extract(page):
    return [name_fact(page, 0, page.lines[0].split(" | ")[0], None)]
