"""Waikato VCIES South-East Asia regulations (PDF): postgraduate cap, nationalities, tenure, stacking, ongoing eligibility."""

import re

from builders import scholarship_fact, scope_fact
from facts import ExtractionError, ScholarshipIdentity
from parsing import countries_in

SOURCE_ID = "src-nz-waikato-vcies-sea-regulations"
SCHOLARSHIP = ScholarshipIdentity("nz-waikato-vcies-sea",
                                  "Vice-Chancellor's International Excellence Scholarship for South-East Asia",
                                  "University of Waikato", "NZ")
EXPECTED = ("scholarship",)


def extract(page):
    citizens = page.index(r"^1\.1\.1\. be a citizen of one of the following countries")
    intl = page.index(r"^1\.1\.2\. be applying to enrol full-time")
    selection = page.index(r"^1\.3\. Selection is based on:")
    cap = page.index(r"\$[\d,]+, and those studying postgraduate courses may receive up to \$[\d,]+")
    ongoing = page.index(r"^1\.4\. On-going eligibility is conditional")
    tenure = page.index(r"^2\.9\. The scholarship tenure is")
    held = page.index(r"^5\.1\. The scholarship may not be held in conjunction")
    postgraduate = re.search(r"postgraduate courses may receive up to \$([\d,]+)", page.lines[cap])
    if not postgraduate:
        raise ExtractionError("postgraduate cap not found")
    return [
        # "up to" for postgraduate study only (a Master's counts, a PhD or MPhil does not); bare "$" assumes NZD.
        scholarship_fact(page, cap, cap, postgraduate[1], assumed=True,
                         tuition_amount=float(postgraduate[1].replace(",", "")), currency="NZD",
                         amount_is_cap=True, amount_levels=["master"]),
        scholarship_fact(page, citizens, citizens + 3, "Vietnam",
                         eligible_nationalities=countries_in(" ".join(page.lines[citizens : citizens + 3]))),
        scholarship_fact(page, intl, intl + 1, "international", international_eligible=True),
        # The documented postgraduate cap is for a Master's, so the scope stays at that level.
        scope_fact(page, intl, intl + 1, "postgraduate", "nz-waikato", ["master"]),
        scholarship_fact(page, selection, selection + 1, "merit", competitive=True),
        scholarship_fact(page, tenure, tenure, "12 months", award_period="12 months"),
        scholarship_fact(page, held, held + 3, "conjunction", stacking_allowed=False,
                         stacking_rules="Not to be held with any other University of Waikato funded tuition fee "
                                        "award, or an Education New Zealand or Manaaki scholarship"),
        scholarship_fact(page, ongoing, ongoing + 3, "On-going",
                         renewal_conditions="Ongoing eligibility: enrol within 12 months of the offer start date, "
                                            "study full-time (at least 120 points) in the qualification applied "
                                            "for, and stay a fee-paying international student in New Zealand"),
    ]
