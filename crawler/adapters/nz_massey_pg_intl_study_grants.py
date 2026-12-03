"""Massey Postgraduate International Study Grant: NZ$10,000 tuition contribution; no listed programme of ours."""

from builders import money_at, scholarship_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-nz-massey-pg-intl-study-grants"
SCHOLARSHIP = ScholarshipIdentity("nz-massey-pg-international-study-grant", "Postgraduate International Study Grant",
                                  "Massey University", "NZ")
EXPECTED = ("scholarship",)


def extract(page):
    value = page.index(r"^NZ\$[\d,]+ towards tuition fees$")
    duration = page.index(r"^One year duration$", value)
    who = page.index(r"^We're looking for international students from any region", duration)
    money = money_at(page, value)
    return [
        scholarship_fact(page, value, value, money.printed, tuition_amount=money.amount,
                         currency=money.currency, award_period="One year duration"),
        scholarship_fact(page, who, who, "international", international_eligible=True,
                         eligibility_text=page.lines[who]),
    ]
