"""UCD MSc Business Analytics & AI, full-time route B857 (the page labels no fee year and gives no intake year)."""

from builders import credits_fact, duration_fact, name_fact, tuition_fact
from facts import Identity

SOURCE_ID = "src-ie-ucd-business-analytics-ai-programme"
IDENTITY = Identity("ie-ucd-master-ba-ai-2027", "University College Dublin", "IE", "master",
                    ("Business Analytics", "AI"), "2027")
EXPECTED = ("name", "duration_months", "credits", "tuition")


def extract(page):
    route = page.index(r"^B857$")
    duration = page.index(r"^Duration:$", route)
    credits = page.index(r"^\(\d+ credits\)$", duration)
    fees = page.index(r"^MSc Business Analytics & AI \(B857\) Full Time$")
    non_eu = page.index(r"^nonEU Year 1 - ", fees)
    return [
        name_fact(page, route + 1, "Business Analytics & AI", None, last=route + 2),
        duration_fact(page, duration + 1, None),
        credits_fact(page, credits, None),
        tuition_fact(page, non_eu, basis="per_year", year=None, first=fees, last=non_eu, after=r"nonEU Year 1 - "),
    ]
