"""Government of Ireland International Education Scholarship: eligibility only; the 2027 call is not published yet."""

from builders import scholarship_fact
from facts import ScholarshipIdentity

SOURCE_ID = "src-ie-hea-goi-ies"
SCHOLARSHIP = ScholarshipIdentity("ie-goi-ies", "Government of Ireland International Education Scholarship",
                                  "Higher Education Authority", "IE")
EXPECTED = ("scholarship",)


def extract(page):
    overview = page.index(r"^The Government of Ireland International Education Scholarship \(GOI-IES\) programme")
    return [
        scholarship_fact(page, overview, overview, "international", international_eligible=True),
        scholarship_fact(page, overview, overview, "NFQ", eligibility_text="High-calibre international students "
                         "studying at NFQ level 9 or 10 (master's, postgraduate diploma or PhD) in Ireland"),
    ]
