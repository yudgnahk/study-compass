"""Trinity College Dublin MSc Computer Science (Intelligent Systems): programme facts; the page prints no fee."""

import re

from builders import credits_fact, duration_fact, intake_fact, name_fact, note_fact
from facts import ExtractionError, Identity
from parsing import parse_date

SOURCE_ID = "src-ie-tcd-cs-intelligent-systems-programme"
IDENTITY = Identity("ie-tcd-master-cs-intelligent-systems-2027", "Trinity College Dublin", "IE", "master",
                    ("AI", "Computer Science"), "2027")
EXPECTED = ("name", "duration_months", "credits")


def extract(page):
    head = page.index(r"^Computer Science - Intelligent Systems \(M\.Sc\./P\.Grad\.Dip\)$")
    duration = page.index(r"^1 year full-time$", head, head + 6)
    credits = page.index(r"comprising \d+ ECTS credits")
    details = page.index(r"^Next Intake$")
    closing = page.index(r"^Closing Date$", details)
    fees = page.index(r"^Course Fees$", closing)
    start, deadline = parse_date(page.lines[details + 1]), parse_date(page.lines[closing + 1])
    if not start or not deadline or not re.match(r"^\d{4}-\d{2}$", start):
        raise ExtractionError("intake dates not parseable")
    return [
        name_fact(page, head, page.lines[head].split(" (M.Sc.")[0], None),
        duration_fact(page, duration, None),
        credits_fact(page, credits, None),
        intake_fact(page, IDENTITY.id, "sep", key="start_date", value=start, first=details, last=details + 1,
                    token="September", year=start[:4]),
        intake_fact(page, IDENTITY.id, "sep", key="application_deadline", value=deadline, first=closing,
                    last=closing + 1, token="June", year=deadline[:4]),
        note_fact(page, fees, fees + 3, "fees", "The programme page prints no fee; TCD lists fees in a separate table"),
    ]
