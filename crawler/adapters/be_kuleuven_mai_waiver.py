"""KU Leuven MAI partial fee waiver: the scholarship, plus the programme name it names."""

from adapters.be_kuleuven_mai import IDENTITY
from builders import name_fact, scholarship_fact
from facts import ScholarshipIdentity
from parsing import academic_year_of

SOURCE_ID = "src-be-kuleuven-mai-fee-waiver"
SCHOLARSHIP = ScholarshipIdentity("be-kuleuven-mai-fee-waiver", "Master of Artificial Intelligence Fee Waiver",
                                  "KU Leuven", "BE")
EXPECTED = ("name", "scholarship")


def extract(page):
    year = page.index(r"^Academic year$")
    programme = page.index(r"^Eligible programme\(s\)$", year)
    nationalities = page.index(r"^Eligible nationalities$", programme)
    summary = page.index(r"^Partial tuition fee waivers will be granted")
    reduced = page.index(r"^For the \d{4}-\d{4} academic year, tuition fees will be reduced", year)
    duration = page.index(r"^Duration$", reduced)
    return [
        name_fact(page, programme, page.lines[programme + 1], academic_year_of(page.lines[year + 1]),
                  last=programme + 1),
        scholarship_fact(page, programme, programme + 1, page.lines[programme + 1],
                         eligible_programme_ids=[IDENTITY.id]),
        scholarship_fact(page, nationalities, nationalities + 1, "All nationalities", international_eligible=True),
        scholarship_fact(page, summary, summary, "professionally",
                         eligibility_text="Students not professionally active who apply within two years of "
                                          "their initial master's degree"),
        scholarship_fact(page, reduced, reduced, "5,613.12",
                         award_period="Tuition reduced to EUR 5,613.12 per year (2026-27 academic year)"),
        scholarship_fact(page, duration, duration + 1, "Max.", renewal_conditions="Maximum one academic year"),
    ]
