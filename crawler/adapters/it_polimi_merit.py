"""PoliMi merit-based international scholarships (AY 2027/28): full tuition waiver, allowance up to EUR 10,000 a year."""

import re

from builders import deadline_entry, scholarship_fact, scope_fact
from facts import ExtractionError, ScholarshipIdentity
from parsing import parse_date

SOURCE_ID = "src-it-polimi-merit-scholarships"
SCHOLARSHIP = ScholarshipIdentity("it-polimi-merit-scholarship", "PoliMi Merit-based International Scholarships",
                                  "Politecnico di Milano", "IT")
EXPECTED = ("scholarship",)
ALLOWANCE_RE = re.compile(r"allowance up to ([\d,]+)€/year")


def extract(page):
    benefits = page.index(r"All scholarships include a full tuition-fee waiver")
    allowance = ALLOWANCE_RE.search(page.lines[benefits])
    merit = page.index(r"^international candidates admitted to a Master of Science programme$")
    who = page.index(r"^Only international students who have$", benefits)
    certificate = page.index(r"^A valid certificate of English language proficiency must be submitted", who)
    deadline = parse_date(page.lines[certificate].replace("March 4th,", "4 March"))
    if allowance is None or deadline is None:
        raise ExtractionError("allowance or certificate deadline not parseable")
    return [
        scholarship_fact(page, benefits, benefits, "allowance", award_type="mixed", currency="EUR",
                         stipend_amount=float(allowance[1].replace(",", "")), amount_is_cap=True,
                         stipend_period="year", amount_levels=["master"],
                         award_period="Full tuition-fee waiver for all awards; some add a gross allowance of up "
                                      "to EUR 10,000 a year; students pay an administrative fee of about EUR 170"),
        scope_fact(page, merit, merit, "Master", "it-polimi", ["master"]),
        scholarship_fact(page, merit - 1, merit, "merit-based", competitive=True),
        scholarship_fact(page, who, who + 4, "international", international_eligible=True,
                         eligibility_text="International students who applied to the first year of an English-taught "
                                          "Master of Science programme during the early bird period, paying the "
                                          "application fee between 1 October and 1 December 2026"),
        scholarship_fact(page, certificate, certificate, "March",
                         deadlines=[deadline_entry(deadline, "English certificate")]),
    ]
