"""Unitec Master of Applied Business: programme facts and the note that its fee covers 120 of 180 credits."""

from builders import credits_fact, duration_fact, name_fact, note_fact
from facts import Identity

SOURCE_ID = "src-nz-unitec-mab-programme"
IDENTITY = Identity("nz-unitec-master-applied-business-2027", "Unitec", "NZ", "master",
                    ("Business",), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    credits = page.index(r"^Credits$")
    duration = page.index(r"^Duration$")
    fee = page.index(r"\(approximate fees for 120 credits\)")
    return [
        name_fact(page, 0, page.lines[0].split(" – ")[0], None),
        duration_fact(page, duration + 1, None),
        credits_fact(page, credits, None, last=credits + 1),
        note_fact(page, fee, fee, "120",
                  "The international fee shown is approximate and stated for 120 credits; the programme is 180 credits."),
    ]
