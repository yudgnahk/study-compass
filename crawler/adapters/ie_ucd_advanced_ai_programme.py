"""UCD MSc Advanced AI (T413): the fee table labels no year, so tuition and the rest stay unverified."""

from builders import credits_fact, duration_fact, name_fact, tuition_fact
from facts import Identity

SOURCE_ID = "src-ie-ucd-advanced-ai-programme"
IDENTITY = Identity("ie-ucd-master-adv-ai-2027", "University College Dublin", "IE", "master", ("AI",), "2027")
EXPECTED = ("name", "duration_months", "credits", "tuition")


def extract(page):
    route = page.index(r"^T413$")
    duration = page.index(r"^Duration:$", route)
    credits = page.index(r"^\(\d+ credits\)$", duration)
    fees = page.index(r"^Advanced Artificial Intelligence \(T413\) Full Time$")
    non_eu = page.index(r"^nonEU fee per year - ", fees)
    return [
        name_fact(page, route + 1, "Advanced Artificial Intelligence", None),
        duration_fact(page, duration + 1, None),
        credits_fact(page, credits, None),
        tuition_fact(page, non_eu, basis="per_year", year=None, first=fees, last=non_eu, after=r"per year - "),
    ]
