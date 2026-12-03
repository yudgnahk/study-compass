"""University of Canterbury UC Doctoral Scholarship: stipend plus thesis-only tuition; the page does not state nationality limits."""

from builders import money_at, scholarship_fact, scope_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-nz-canterbury-doctoral-scholarships"
SCHOLARSHIP = ScholarshipIdentity("nz-canterbury-doctoral-scholarship", "UC Doctoral Scholarship",
                                  "University of Canterbury", "NZ")
EXPECTED = ("scholarship",)
PROGRAMME_ID = "nz-canterbury-phd-general-2027"


def extract(page):
    purpose = page.index(r"^To support students for study towards a research doctoral degree in any discipline at UC\.$")
    value = page.index(r"^Financial assistance to a value of \$[\d,]+ per 120 points", purpose)
    money = money_at(page, value, after="value of ")
    return [
        scholarship_fact(page, purpose, purpose, "research doctoral", eligible_programme_ids=[PROGRAMME_ID],
                         eligibility_text="Research doctoral degree in any discipline at UC"),
        scope_fact(page, purpose, purpose, "doctoral", "nz-canterbury", ["phd"]),
        scholarship_fact(page, value, value, "+ tuition", award_type="mixed"),
        # A bare "$" means NZD is assumed.
        scholarship_fact(page, value, value, money.printed, assumed=money.currency is None,
                         stipend_amount=money.amount, currency=money.currency or "NZD",
                         award_period="Per 120 points, tuition for thesis-only enrolment up to 360 points"),
    ]
