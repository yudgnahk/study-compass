"""Radboud Scholarship Programme overview card: partial scholarship for non-EU/EEA Master's students."""

import re

from builders import scholarship_fact
from facts import ExtractionError, ScholarshipIdentity

SOURCE_ID = "src-nl-radboud-scholarships"
SCHOLARSHIP = ScholarshipIdentity("nl-radboud-scholarship-programme", "Radboud Scholarship Programme",
                                  "Radboud University", "NL")
EXPECTED = ("scholarship",)


def extract(page):
    card = page.index(r"^The Radboud Scholarship Programme offers talented")
    who = re.search(r"offers (.+?) the opportunity", page.lines[card])
    if not who:
        raise ExtractionError("eligible students not found")
    return [
        scholarship_fact(page, card, card, "non-EU/EEA", international_eligible=True),
        scholarship_fact(page, card, card, "talented", eligibility_text=who[1][0].upper() + who[1][1:]),
    ]
