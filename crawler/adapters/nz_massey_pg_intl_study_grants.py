"""Massey Postgraduate International Study Grant: NZ$10,000, but only for the degrees the page lists (none of ours)."""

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
    listed = page.index(r"^You will be new to Massey and enrolling full time in one of the following postgraduate", who)
    other = page.index(r"^If your postgraduate degree is not listed above", listed)
    money = money_at(page, value)
    return [
        scholarship_fact(page, value, value, money.printed, tuition_amount=money.amount,
                         currency=money.currency, award_period="One year duration"),
        scholarship_fact(page, who, who, "international", international_eligible=True),
        # The page lists the qualifying degrees, so there is no university-wide scope.
        scholarship_fact(page, other, other, "Toroa", eligibility_text=(
            f"{page.lines[who]} Only the {other - listed - 1} postgraduate degrees listed on the page qualify; "
            "other degrees may qualify for the Toroa International Postgraduate Fee Scholarship")),
    ]
