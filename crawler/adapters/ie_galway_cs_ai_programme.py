"""University of Galway MSc Computer Science-AI (1MAI1): key data; the fee comes from ie_galway_pg_fees_2027_28."""

from builders import duration_fact, intake_fact, name_fact
from facts import Fact, Identity
from parsing import parse_date

SOURCE_ID = "src-ie-galway-cs-ai-programme"
IDENTITY = Identity("ie-galway-master-cs-ai-2027", "University of Galway", "IE", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months", "credits", "intake")


def extract(page):
    code = page.index(r"^1MAI1$")
    intake = page.index(r"^Next Intake$", code)
    duration = page.index(r"^Duration$", intake)
    credits = page.index(r"^ECTS Weighting$", duration)
    return [
        name_fact(page, code - 5, page.lines[code - 5].removeprefix("MSc (").removesuffix(")"), None,
                  last=code - 5),
        duration_fact(page, duration + 1, None),
        Fact("credits", int(page.lines[credits + 1]), page.excerpt(credits, credits + 1, "ECTS"), None),
        intake_fact(page, IDENTITY.id, "sep", key="start_date", value=parse_date(page.lines[intake + 1]),
                    first=intake, last=intake + 1, token="September", year=None),
    ]
