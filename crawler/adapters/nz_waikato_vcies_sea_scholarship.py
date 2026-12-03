"""Waikato VC International Excellence Scholarship for South-East Asia: the page's headline cap; nationality is not stated."""

from builders import money_at, scholarship_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-nz-waikato-vcies-sea-scholarship"
SCHOLARSHIP = ScholarshipIdentity("nz-waikato-vcies-sea",
                                  "Vice-Chancellor's International Excellence Scholarship for South-East Asia",
                                  "University of Waikato", "NZ")
EXPECTED = ("scholarship",)


def extract(page):
    value = page.index(r"^Up to NZD\$[\d,]+ towards tuition fees$")
    levels = page.index(r"^Study level\(s\)$", value)
    money = money_at(page, value, after="Up to ")
    return [
        scholarship_fact(page, value, levels + 1, money.printed, tuition_amount=money.amount, currency=money.currency,
                         eligibility_text=f"{page.lines[value]}; study levels: {page.lines[levels + 1]}"),
    ]
