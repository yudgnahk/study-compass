"""UC Business School Vietnam page: Dean's Award entry rule and what this page says about combining it with the SEA scholarship."""

import re

from builders import scholarship_fact
from facts import ExtractionError, ScholarshipIdentity

SOURCE_ID = "src-nz-canterbury-business-from-vietnam"
SCHOLARSHIP = ScholarshipIdentity("nz-canterbury-business-deans-award", "UC Dean's Award",
                                  "University of Canterbury", "NZ")
EXPECTED = ("scholarship",)


def extract(page):
    award = page.index(r"eligible for the UC Dean's Award")
    gpa = re.search(r"GPA of (\d+(?:\.\d+)?/10) or above", page.lines[award])
    if not gpa:
        raise ExtractionError("GPA requirement not found")
    # The award regulations say the two are not co-tenable, so the boolean stays null.
    return [
        scholarship_fact(page, award, award, "GPA",
                         eligibility_text=f"Recognised bachelor's degree from Vietnam with a GPA of {gpa[1]} or above"),
        scholarship_fact(page, award, award, "concurrently",
                         stacking_rules="This page says it can be held concurrently with the UC Southeast Asia "
                                        "High Achievers Scholarship"),
    ]
