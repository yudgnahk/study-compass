"""University of Auckland Doctoral Scholarship (international): stipend plus tuition; amounts are 2026 values."""

from builders import money_at, scholarship_fact, scope_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-nz-auckland-doctoral-scholarship-intl"
SCHOLARSHIP = ScholarshipIdentity("nz-auckland-doctoral-scholarship", "University of Auckland Doctoral Scholarship",
                                  "University of Auckland", "NZ")
EXPECTED = ("scholarship",)
PROGRAMME_ID = "nz-auckland-phd-general-2027"


def extract(page):
    title = page.index(r"^Doctoral scholarships for international students$")
    award = page.index(r"^In \d{4}, the Scholarship provides a tax-free stipend of up to ", title)
    eligible = page.index(r"^Any student who is to be offered a place in a doctoral programme", award)
    money = money_at(page, award, after="stipend of up to ")
    return [
        scholarship_fact(page, title, title, "international", international_eligible=True),
        scholarship_fact(page, award, award, "plus tuition", award_type="mixed"),
        # A bare "$" means NZD is assumed; the page says the stipend is "up to" this amount.
        scholarship_fact(page, award, award, money.printed, assumed=money.currency is None,
                         stipend_amount=money.amount, stipend_period="year", currency=money.currency or "NZD", amount_is_cap=True,
                         award_period="Up to 42 months of full-time study"),
        scope_fact(page, eligible, eligible, "doctoral", "nz-auckland", ["phd"]),
        scholarship_fact(page, eligible, eligible, "doctoral programme", eligible_programme_ids=[PROGRAMME_ID],
                         eligibility_text="Any student offered a place in a doctoral programme is considered"),
    ]
