"""UC Business School Vietnam page: the Dean's Award entry rule and the SEA High Achievers Scholarship value it names."""

import re

from builders import money_at, scholarship_fact
from facts import ExtractionError, ScholarshipEntry, ScholarshipIdentity

SOURCE_ID = "src-nz-canterbury-business-from-vietnam"
DEANS = ScholarshipIdentity("nz-canterbury-business-deans-award", "UC Dean's Award", "University of Canterbury", "NZ")
SEA = ScholarshipIdentity("nz-canterbury-sea-high-achievers", "UC Southeast Asia High Achievers Scholarship",
                          "University of Canterbury", "NZ")


def deans(page):
    award = page.index(r"eligible for the UC Dean's Award")
    gpa = re.search(r"GPA of (\d+(?:\.\d+)?/10) or above", page.lines[award])
    if not gpa:
        raise ExtractionError("GPA requirement not found")
    # The regulations own stacking_rules; the page's concurrency remark is kept in the eligibility text.
    text = f"Recognised bachelor's degree from Vietnam with a GPA of {gpa[1]} or above"
    if "concurrently with the UC Southeast Asia High Achievers Scholarship" in page.lines[award]:
        text += "; this page says it can be held concurrently with the UC Southeast Asia High Achievers Scholarship"
    return [scholarship_fact(page, award, award, "GPA", eligibility_text=text)]


def sea(page):
    value = page.index(r"UC Southeast Asia High Achievers Scholarship \(valued NZ\$[\d,]+\)")
    money = money_at(page, value, after=r"High Achievers Scholarship \(valued ")
    return [scholarship_fact(page, value, value, money.printed, assumed=money.currency is None,
                             tuition_amount=money.amount, currency=money.currency or "NZD")]


SCHOLARSHIPS = [ScholarshipEntry(DEANS, ("scholarship",), deans), ScholarshipEntry(SEA, ("scholarship",), sea)]
