"""University of Galway MSc Computer Science-AI (1MAI1): key data and the itemised non-EU tuition and levy."""

from builders import duration_fact, intake_fact, name_fact, other_fee_fact, tuition_fact
from facts import ExtractionError, Fact, Identity
from parsing import academic_year_of, parse_date, parse_money

SOURCE_ID = "src-ie-galway-cs-ai-programme"
IDENTITY = Identity("ie-galway-master-cs-ai-2027", "University of Galway", "IE", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months", "credits", "intake", "tuition", "other_fee")
LEVY_LABEL = "Student levy"


def extract(page):
    code = page.index(r"^1MAI1$")
    intake = page.index(r"^Next Intake$", code)
    duration = page.index(r"^Duration$", intake)
    credits = page.index(r"^ECTS Weighting$", duration)
    heading = page.index(r"^Fees for Academic Year", credits)
    # The non-EU tuition and levy cells sit at fixed offsets from their headers; refuse a reshuffled table.
    tuition_head = page.index(r"^Non-EU Tuition$", heading)
    if page.lines[tuition_head + 1] != "Levy":
        raise ExtractionError("fee table columns changed")
    row = page.index(r"^Masters Full Time$", tuition_head)
    tuition_at, levy_at = row + 6, row + 8
    levy = parse_money(" ".join(page.lines[levy_at : levy_at + 2]))
    if levy is None or levy.currency is None:
        raise ExtractionError("levy not parseable")
    return [
        name_fact(page, code - 5, page.lines[code - 5].removeprefix("MSc (").removesuffix(")"), None,
                  last=code - 5),
        duration_fact(page, duration + 1, None),
        Fact("credits", int(page.lines[credits + 1]), page.excerpt(credits, credits + 1, "ECTS"), None),
        intake_fact(page, IDENTITY.id, "sep", key="start_date", value=parse_date(page.lines[intake + 1]),
                    first=intake, last=intake + 1, token="September", year=None),
        tuition_fact(page, tuition_at, basis="per_year", year=academic_year_of(page.lines[heading]), span=2,
                     first=tuition_head, last=tuition_at + 1),
        other_fee_fact(page, tuition_head + 1, label=LEVY_LABEL, amount=levy.amount, currency=levy.currency,
                       token=levy.printed, last=levy_at + 1),
    ]
