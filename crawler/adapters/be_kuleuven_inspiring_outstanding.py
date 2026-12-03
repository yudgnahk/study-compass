"""KU Leuven Inspiring the Outstanding Scholarship 2027-28: full fee waiver for master's students, EUR 13,200 a year."""

from builders import deadline_entry, money_at, scholarship_fact, scope_fact
from facts import ScholarshipIdentity
from parsing import parse_date

SOURCE_ID = "src-be-kuleuven-inspiring-outstanding-2027-28"
SCHOLARSHIP = ScholarshipIdentity("be-kuleuven-inspiring-outstanding-scholarship",
                                  "The Inspiring the Outstanding Scholarship", "KU Leuven", "BE")
EXPECTED = ("scholarship",)


def extract(page):
    available = page.index(r"The scholarship is available for all master's and advanced master's")
    coverage = page.index(r"^Incoming students will receive a scholarship of$")
    duration = page.index(r"^The duration of the scholarship is one academic year", coverage)
    nationalities = page.index(r"^All nationalities are eligible", duration)
    degrees = page.index(r"^Previous degrees must have been obtained", nationalities)
    other = page.index(r"^Students are not allowed to combine", degrees)
    deadline = page.index(r"^Application deadline$", other)
    money = money_at(page, coverage + 1)
    return [
        scholarship_fact(page, coverage, coverage + 1, money.printed, tuition_amount=money.amount,
                         currency=money.currency, award_type="tuition_waiver", amount_levels=["master"],
                         award_period="Per academic year, for a maximum of two academic years"),
        scope_fact(page, available, available, "all", "be-kuleuven", ["master"]),
        scholarship_fact(page, duration, duration, "duration",
                         renewal_conditions="One academic year for a 60 ECTS master's programme, two for 120 ECTS"),
        scholarship_fact(page, nationalities, nationalities, "nationalities", international_eligible=True),
        scholarship_fact(page, degrees, degrees, "outside",
                         eligibility_text="Previous degree obtained at a higher education institution outside "
                                          "Flanders"),
        scholarship_fact(page, other, other, "combine",
                         stacking_rules="Cannot be combined with another full scholarship from KU Leuven, the "
                                        "Belgian national or regional governments or the European Commission"),
        scholarship_fact(page, deadline, deadline + 1, "January",
                         deadlines=[deadline_entry(parse_date(page.lines[deadline + 1]))]),
    ]
