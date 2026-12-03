"""UC equity scholarships for international students: the Southeast Asia High Achievers postgraduate value."""

from adapters.nz_canterbury_business_from_vietnam import SEA
from builders import money_at, scholarship_fact

SOURCE_ID = "src-nz-canterbury-intl-equity-scholarships"
SCHOLARSHIP = SEA
EXPECTED = ("scholarship",)


def extract(page):
    heading = page.index(r"^University of Canterbury Southeast Asia High Achievers Scholarship$")
    value = page.index(r"^Postgraduate: A contribution to tuition fees of", heading)
    money = money_at(page, value, after="Postgraduate:")
    # A bare "$" means NZD is assumed.
    return [scholarship_fact(page, value, value, money.printed, assumed=money.currency is None,
                             tuition_amount=money.amount, currency=money.currency or "NZD",
                             amount_levels=["master"])]
