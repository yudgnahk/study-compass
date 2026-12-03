"""University of Canterbury Master of Artificial Intelligence: programme facts (the fee comes from nz_canterbury_mai_fees)."""

from builders import credits_fact, duration_fact, name_fact
from facts import Identity

SOURCE_ID = "src-nz-canterbury-mai-programme"
IDENTITY = Identity("nz-canterbury-master-ai-2027", "University of Canterbury", "NZ", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    duration = page.index(r"^DURATION$")
    credits = page.index(r"is made up of \d+ points")
    return [
        name_fact(page, 0, page.lines[0].split(" | ")[0], None),
        duration_fact(page, duration + 3, None),
        credits_fact(page, credits, None),
    ]
