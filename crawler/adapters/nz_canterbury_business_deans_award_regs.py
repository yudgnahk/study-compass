"""UC Business School Dean's Award regulations (PDF): international-only, tenure, stacking and withdrawal terms."""

from adapters.nz_canterbury_business_from_vietnam import DEANS
import re

from builders import scholarship_fact
from facts import ExtractionError

SOURCE_ID = "src-nz-canterbury-business-deans-award-regs"
SCHOLARSHIP = DEANS
EXPECTED = ("scholarship",)


def extract(page):
    intl = page.index(r"^2\.1 Recipients must be full-fee paying international students")
    tenure = page.index(r"^7\.3 The scholarship is tenable for \d+\s*-\s*\d+ years")
    stacking = page.index(r"^7\.4 The Dean.s Award, Southeast Asia Award")
    withdrawn = page.index(r"^7\.5 The award may be withdrawn")
    years = re.search(r"tenable for (\d+)\s*-\s*(\d+) years", page.lines[tenure])
    if not years:
        raise ExtractionError("tenure not parseable")
    return [
        scholarship_fact(page, intl, intl, "international", international_eligible=True),
        scholarship_fact(page, tenure, tenure, "years", award_period=f"{years[1]}-{years[2]} years, as stated in the offer of the award"),
        scholarship_fact(page, stacking, stacking + 2, "co-",
                         stacking_rules="Not co-tenable with other UC tuition fee awards or scholarships, or full "
                                        "external tuition fee scholarships or government sponsorship, unless the "
                                        "selection committee specifies otherwise"),
        scholarship_fact(page, withdrawn, withdrawn + 1, "withdrawn",
                         renewal_conditions="May be withdrawn and funds recovered if the enrolment, satisfactory "
                                            "academic engagement and progress, or University rules are not kept"),
    ]
