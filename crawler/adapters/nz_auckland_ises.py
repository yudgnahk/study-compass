"""University of Auckland International Student Excellence Scholarship: 25% of one year's tuition for new international master's students."""

from builders import deadline_entry, percent_at, scholarship_fact, scope_fact
from facts import ScholarshipIdentity
from parsing import parse_date

SOURCE_ID = "src-nz-auckland-ises-scholarship"
SCHOLARSHIP = ScholarshipIdentity("nz-auckland-international-student-excellence-scholarship",
                                  "University of Auckland International Student Excellence Scholarship",
                                  "University of Auckland", "NZ")
EXPECTED = ("scholarship",)


def extract(page):
    intro = page.index(r"^Eligible new international Master's students who receive")
    study = page.index(r"^Applicable study:$", intro)
    closing = page.index(r"^Closing date:$", study)
    tenure = page.index(r"^Tenure:$", closing)
    value = page.index(r"^Value:$", tenure)
    return [
        scholarship_fact(page, intro, intro, "international", international_eligible=True),
        scope_fact(page, study, study + 1, "Masters", "nz-auckland", ["master"]),
        scholarship_fact(page, value, value + 1, "25%", tuition_percent=percent_at(page, value + 1),
                         award_type="tuition_percent", amount_levels=["master"]),
        scholarship_fact(page, tenure, tenure + 1, "One", award_period="One year"),
        scholarship_fact(page, closing, closing + 1, "November",
                         deadlines=[deadline_entry(parse_date(page.lines[closing + 1]),
                                                   "Semester One or Quarter Two 2027")]),
    ]
