"""University of Canterbury Master of Applied Finance and Economics: programme facts (the fee comes from nz_canterbury_mai_fees)."""

from builders import duration_fact, name_fact
from facts import ExtractionError, Fact, Identity

SOURCE_ID = "src-nz-canterbury-applied-finance-economics-programme"
IDENTITY = Identity("nz-canterbury-master-applied-finance-economics-2027", "University of Canterbury", "NZ", "master",
                    ("Finance", "Economics",), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    points = page.index(r"^POINTS$")
    duration = page.index(r"^DURATION$")
    fee = page.index(r"^2027 Special Programme Fee: .*\((\d+) points\)", duration)
    credits = int(page.lines[points + 1])
    if f"({credits} points)" not in page.lines[fee]:
        raise ExtractionError("points block and fee line disagree")
    return [
        name_fact(page, 0, page.lines[0].split(" | ")[0], None),
        duration_fact(page, duration + 3, None),
        Fact("credits", credits, page.excerpt(fee, fee, str(credits)), None),
    ]
