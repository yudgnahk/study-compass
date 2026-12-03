"""TU Darmstadt Deutschlandstipendium FAQ: a EUR 300 monthly stipend open to international master's students."""

from builders import money_at, scholarship_fact, scope_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-de-tuda-deutschlandstipendium-faq"
SCHOLARSHIP = ScholarshipIdentity("de-tuda-deutschlandstipendium", "Deutschlandstipendium",
                                  "Technical University of Darmstadt", "DE")
EXPECTED = ("scholarship",)


def extract(page):
    who = page.index(r"^Who can apply\?$")
    international = page.index(r"^Can international students also apply\?$")
    amount = page.index(r"^The sum of the scholarship is [\d,]+ Euro per month")
    length = page.index(r"^The normal scholarship length is two semesters")
    other = page.index(r"^Can students who are already receiving another scholarship apply\?$")
    money = money_at(page, amount, r"sum of the scholarship is")
    return [
        scholarship_fact(page, who + 1, who + 1, "enrolled",
                         eligibility_text="Students enrolled at TU Darmstadt within the regular study timeframe, "
                                          "in bachelor and master programmes from the first semester"),
        scope_fact(page, who + 1, who + 1, "master", "de-tuda", ["master"]),
        scholarship_fact(page, international, international + 1, "international", international_eligible=True),
        scholarship_fact(page, amount, amount, money.printed, stipend_amount=money.amount,
                         stipend_period="month", currency="EUR"),
        scholarship_fact(page, amount, amount, "per month", award_period="EUR 300 per month, split between a "
                         "private sponsor and the government; normal length two semesters"),
        scholarship_fact(page, length, length, "extension", renewal_conditions="Renewable each year on monitored "
                         "performance, until the end of the regular study timeframe"),
        scholarship_fact(page, other + 1, other + 1, "eligible",
                         stacking_rules="Not combinable with other achievement and abilities-based aid "
                                        "(a small-amount exception applies)"),
    ]
