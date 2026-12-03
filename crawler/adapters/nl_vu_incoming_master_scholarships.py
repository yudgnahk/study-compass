"""VU Fellowship Programme (VUFP): merit tuition fee waiver for non-EU/EEA Master's students."""

from builders import deadline_entry, scholarship_fact, scope_fact
from facts import ScholarshipIdentity
from parsing import parse_date

SOURCE_ID = "src-nl-vu-incoming-master-scholarships"
SCHOLARSHIP = ScholarshipIdentity("nl-vu-fellowship-programme", "VU Fellowship Programme (VUFP)",
                                  "Vrije Universiteit Amsterdam", "NL")
EXPECTED = ("scholarship",)


def extract(page):
    intro = page.index(r"^is a merit-based tuition fee waiver\.")
    passport = page.index(r"^You hold a non- EU/ EEA passport", intro)
    gpa = page.index(r"^You can prove your academic excellence", passport)
    renewal = page.index(r"^The VUFP scholarship can be granted for a one- or two-year", gpa)
    due = page.index(r"^Deadline VUFP application:$", renewal)
    return [
        scholarship_fact(page, intro - 1, intro, "waiver", award_type="tuition_waiver"),
        scholarship_fact(page, intro - 1, intro + 1, "combined",
                         stacking_rules="Can be combined with the NL Scholarship"),
        scholarship_fact(page, intro - 1, intro, "merit-based", competitive=True),
        scope_fact(page, renewal, renewal, "Master", "nl-vu", ["master"]),
        scholarship_fact(page, passport, passport, "passport", international_eligible=True),
        scholarship_fact(page, gpa, gpa, "excellence", eligibility_text="GPA equivalent to a Dutch 8"),
        scholarship_fact(page, renewal, renewal, "100%",
                         renewal_conditions="Extended for the second year of a two-year Master's programme "
                                            "only if 100% of the first-year ECTS are achieved"),
        scholarship_fact(page, due, due + 1, "February", deadlines=[
            deadline_entry(parse_date(page.lines[due + 1]), "VUFP application, Master's starting September 2027")]),
    ]
