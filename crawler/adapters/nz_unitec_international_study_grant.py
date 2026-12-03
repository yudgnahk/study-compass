"""Unitec International Study Grant 2027: fixed tuition grant for Master of Applied Business, not combinable per its terms."""

from builders import money_at, scholarship_fact
from facts import ScholarshipIdentity

from adapters.nz_unitec_mab import IDENTITY as MAB

SOURCE_ID = "src-nz-unitec-international-study-grant"
SCHOLARSHIP = ScholarshipIdentity("nz-unitec-international-study-grant", "Unitec International Study Grant",
                                  "Unitec", "NZ")
EXPECTED = ("scholarship",)


def extract(page):
    row = page.index(r"^Master of Applied Business$", page.index(r"^Early Bird International Study Grants 2027$"))
    year = page.index(r"^For multi-year programmes commenced in 2027, the grant is only applied", row)
    intl = page.index(r"^1\. Be an ākonga nō tāwāhi", year)
    other = page.index(r"^1\. They are recipients of another grant, scholarship, award", intl)
    money = money_at(page, row + 1)
    return [
        # A bare "$" means NZD is assumed.
        scholarship_fact(page, row, row + 1, money.printed, assumed=money.currency is None,
                         tuition_amount=money.amount, currency=money.currency or "NZD", award_type="tuition_fixed",
                         eligible_programme_ids=[MAB.id]),
        scholarship_fact(page, year, year, "first year",
                         award_period="Applied to fees paid for the first year of study (first 120 credits)"),
        scholarship_fact(page, intl, intl, "international", international_eligible=True,
                         eligibility_text="New international learners starting full-time study in 2027"),
        scholarship_fact(page, other, other, "another grant", stacking_allowed=False,
                         stacking_rules="Not eligible if the learner receives another grant, scholarship, award "
                                        "or concession from Unitec or external bodies"),
    ]
