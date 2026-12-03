"""National NL Scholarship (Study in NL): eligibility and period. Amount and deadline come from the RuG page."""

import re

from builders import scholarship_fact
from facts import ExtractionError, ScholarshipIdentity

SOURCE_ID = "src-nl-studyinnl-nl-scholarship"
SCHOLARSHIP = ScholarshipIdentity("nl-nl-scholarship", "NL Scholarship", None, "NL")
EXPECTED = ("scholarship",)


def extract(page):
    about = page.index(r"^The scholarship amounts to")
    criteria = page.index(r"^Your nationality is non-EEA\.$", about)
    applying = page.index(r"^You are applying for a full-time bachelor", criteria)
    when = re.search(r"in the (\w+ year) of your studies", page.lines[about])
    if not when:
        raise ExtractionError("award period not found")
    return [
        scholarship_fact(page, about, about, when[1].split()[0], award_period=f"{when[1].capitalize()} of studies"),
        scholarship_fact(page, criteria, criteria, "non-EEA", international_eligible=True),
        scholarship_fact(page, applying, applying, "participating",
                         eligibility_text="Full-time bachelor's or master's programme at a participating Dutch "
                                          "higher education institution"),
    ]
