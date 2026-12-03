"""UCC MSc Data Science and AI (CKR49): fact file; the fee year is taken from the start date (as for UCC CS)."""

from adapters.ie_ucc_business_analytics import IDENTITY as _BA
from builders import credits_fact, duration_fact, intake_fact, name_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of, parse_date, parse_us_date

SOURCE_ID = "src-ie-ucc-ds-ai-programme"
IDENTITY = Identity("ie-ucc-master-ds-ai-2027", _BA.university, _BA.country, "master",
                    ("Data Science", "AI"), "2027")
EXPECTED = ("name", "duration_months", "credits", "tuition", "intake")


def extract(page):
    duration = page.index(r"^Duration$")
    fee = page.index(r"^Non-EU Fees$")
    close = page.index(r"^Non-EU Closing Date$")
    start = page.index(r"^Start Date$")
    credits = page.index(r"^Students must attain \d+ credits")
    year = academic_year_of(page.lines[start + 1])
    return [
        name_fact(page, 0, page.lines[0].split(" | ")[0], None),
        duration_fact(page, duration + 1, year),
        credits_fact(page, credits, None),
        tuition_fact(page, fee + 1, basis="full_programme", year=year, assumed_basis=True, first=fee, last=fee + 1),
        intake_fact(page, IDENTITY.id, "sep", key="start_date", value=parse_date(page.lines[start + 1]),
                    first=start, last=start + 1, token=page.lines[start + 1].split()[0], year=year),
        intake_fact(page, IDENTITY.id, "sep", key="application_deadline", value=parse_us_date(page.lines[close + 1]),
                    first=close, last=close + 1, token=page.lines[close + 1].split()[0], year=year),
    ]
