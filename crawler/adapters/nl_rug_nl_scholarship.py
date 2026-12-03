"""NL Scholarship at Groningen: the EUR 5,000 living-costs grant and Groningen's deadline (one shared record)."""

from builders import deadline_entry, money_at, scholarship_fact
from facts import ScholarshipIdentity
from parsing import parse_date

SOURCE_ID = "src-nl-rug-nl-scholarship"
SCHOLARSHIP = ScholarshipIdentity("nl-nl-scholarship", "NL Scholarship", None, "NL")
EXPECTED = ("scholarship",)


def extract(page):
    amount = page.index(r"^A scholarship of €[\d,]+ to contribute to your living costs")
    once = page.index(r"^The scholarship amounts to €[\d,]+ and is awarded for one academic year only")
    deadline = page.index(r"^The deadline for the \d{4}.\d{4} academic year is")
    money = money_at(page, amount)
    return [
        scholarship_fact(page, amount, amount, money.printed, stipend_amount=money.amount, stipend_period="total",
                         currency=money.currency),
        scholarship_fact(page, once, once, "lifetime",
                         renewal_conditions="Awarded for one academic year only; can be received once in a lifetime"),
        scholarship_fact(page, deadline, deadline, "February",
                         deadlines=[deadline_entry(parse_date(page.lines[deadline]), "University of Groningen, 2027-2028")]),
    ]
