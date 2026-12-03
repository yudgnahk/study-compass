"""UCLouvain EPL Excellence Scholarships: full tuition for two years for international master's applicants."""

import re

from builders import scholarship_fact
from facts import ExtractionError, ScholarshipIdentity

SOURCE_ID = "src-be-uclouvain-epl-excellence-scholarships"
SCHOLARSHIP = ScholarshipIdentity("be-uclouvain-epl-excellence-scholarship", "EPL Excellence Scholarships",
                                  "UCLouvain", "BE")
EXPECTED = ("scholarship",)


def extract(page):
    intro = page.index(r"^The EPL Excellence Scholarships aim to attract")
    benefits = page.index(r"^The EPL Excellence Scholarships cover the full UCLouvain tuition fee", intro)
    years = re.search(r"\((\w+) years\)", page.lines[benefits])
    if years is None:
        raise ExtractionError("programme length not found")
    return [
        scholarship_fact(page, intro, intro, "open", international_eligible=True,
                         eligibility_text="International applicants admitted to a Master's programme at the "
                                          "Ecole polytechnique de Louvain (EPL), including Engineering, Computer "
                                          "Science and Data Science"),
        scholarship_fact(page, benefits, benefits, "full", award_type="tuition_waiver",
                         award_period=f"Full UCLouvain tuition fee for the duration of the Master's programme "
                                      f"({years[1]} years)"),
        scholarship_fact(page, benefits, benefits, "satisfactory",
                         renewal_conditions="Satisfactory first-year results: all courses credited, minimum GPA "
                                            "of 13/20"),
    ]
