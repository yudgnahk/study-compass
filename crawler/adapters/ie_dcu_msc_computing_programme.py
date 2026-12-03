"""DCU MSc Computing (DC836, AI major): one fee table for every major; the 4,400 award is a separate scholarship."""

from builders import intake_fact, name_fact, tuition_fact
from facts import Fact, Identity
from parsing import parse_date

SOURCE_ID = "src-ie-dcu-msc-computing-programme"
IDENTITY = Identity("ie-dcu-master-computing-ai-2027", "Dublin City University", "IE", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months", "tuition", "intake")
FULL_TIME_MONTHS = 12


def extract(page):
    code = page.index(r"^Course Code:$")
    duration = page.index(r"^Duration$", code)
    fees = page.index(r"^Fees$", page.index(r"^Fees and Funding$"))
    non_eu = page.index(r"^Non EU Fee\.$", fees)
    closing = page.index(r"^Closing date for$")
    non_eu_close = page.index(r"^NON EU$", closing)
    return [
        name_fact(page, code - 2, page.lines[code - 2], None),
        Fact("duration_months", FULL_TIME_MONTHS, page.excerpt(duration, duration + 1, "FT-1"), None),
        tuition_fact(page, non_eu + 1, basis="per_year", year=None, first=fees, last=non_eu + 1),
        intake_fact(page, IDENTITY.id, "sep", key="application_deadline", value=parse_date(page.lines[non_eu_close + 1]),
                    first=closing, last=non_eu_close + 1, token="July", year=None),
    ]
