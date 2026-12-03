"""UAntwerp High Potential Incentive: reduced fee for selected non-EEA master's students, no separate application."""

import re

from builders import scholarship_fact, scope_fact
from facts import ExtractionError
from facts import ScholarshipIdentity

SOURCE_ID = "src-be-uantwerp-high-potential-incentives"
SCHOLARSHIP = ScholarshipIdentity("be-uantwerp-high-potential-incentive", "High Potential Incentive",
                                  "University of Antwerp", "BE")
EXPECTED = ("scholarship",)


def extract(page):
    fee = page.index(r"^The University of Antwerp offers high potential incentives")
    who = page.index(r"^outstanding non-EEA students$", fee)
    amounts = re.search(r"standard tuition fee of (\d+) euro.*reduced fee of (\d+) euro",
                        " ".join(page.lines[fee : fee + 4]))
    if amounts is None:
        raise ExtractionError("fee amounts not found")
    return [
        scholarship_fact(page, fee, fee + 3, "4300",
                         award_period=f"Reduced fee of EUR {int(amounts[2]):,} instead of the standard EUR "
                                      f"{int(amounts[1]):,} for a full-time Master's programme of 60 ECTS credits"),
        scope_fact(page, who + 1, who + 1, "programme", "be-uantwerp", ["master"]),
        scholarship_fact(page, fee + 1, fee + 1, "select", competitive=True),
        scholarship_fact(page, who - 1, who + 1, "outstanding", international_eligible=True,
                         eligibility_text="Outstanding non-EEA students academically approved by their faculty "
                                          "for a Master's programme"),
    ]
