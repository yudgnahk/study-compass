"""VUW Postgraduate International Scholarship: NZ$10,000 tuition credit for new full-fee international Master's students."""

from builders import money_at, scholarship_fact, scope_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-nz-vuw-pg-international-scholarship"
SCHOLARSHIP = ScholarshipIdentity("nz-vuw-pg-international-scholarship", "VUW Postgraduate International Scholarship",
                                  "Victoria University of Wellington", "NZ")
EXPECTED = ("scholarship",)


def extract(page):
    regs = page.index(r"^Regulations and conditions$")
    value = page.index(r"^The value of the scholarship is NZ\$[\d,]+\.$", regs)
    period = page.index(r"^The scholarship applies for one year of study only", regs)
    stack = page.index(r"^This scholarship may be held in conjunction with other scholarships", regs)
    eligibility = page.index(r"^Eligibility$")
    intl = page.index(r"^International students who are paying full international fees", eligibility)
    degree = page.index(r"^Intending to attain a Master’s degree at Victoria University of Wellington", intl)
    money = money_at(page, value, after="value of the scholarship is ")
    return [
        scholarship_fact(page, value, value, money.printed, tuition_amount=money.amount,
                         currency=money.currency or "NZD", award_type="tuition_fixed"),
        scholarship_fact(page, period, period, "one year", award_period="One year of study, first enrolment in the programme"),
        scholarship_fact(page, intl, intl, "international", international_eligible=True,
                         eligibility_text="New international students paying full international fees, with an offer of place "
                                          "for a Master's degree of 120, 180 or 240 points or a 120-point Postgraduate "
                                          "Diploma; not government-sponsored students"),
        # The page opens the award to any Victoria Master's of 120, 180 or 240 points; no application is needed.
        scope_fact(page, degree, degree, "Master’s", "nz-vuw", ["master"]),
        scholarship_fact(page, stack, stack, "conjunction", stacking_rules="May be held with other scholarships "
                                                                           "if their regulations permit"),
    ]
