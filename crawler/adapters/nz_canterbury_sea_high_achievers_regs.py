"""UC Southeast Asia High Achievers Scholarship regulations (PDF): level values, nationalities, closing dates, terms."""

import re

from adapters.nz_canterbury_business_from_vietnam import SEA
from builders import deadline_entry, scholarship_fact, scope_fact
from facts import ExtractionError
from parsing import countries_in, parse_date

SOURCE_ID = "src-nz-canterbury-sea-high-achievers-regs"
SCHOLARSHIP = SEA
EXPECTED = ("scholarship",)
CLOSING_RE = re.compile(r"(\d{1,2} [A-Za-z]+ \d{4}) for (Semester \d \d{4})")


def _deadlines(page, i):
    found = CLOSING_RE.findall(" ".join(page.lines[i : i + 2]))
    if not found:
        raise ExtractionError("closing dates not found")
    facts = []
    for printed, label in found:
        date = parse_date(printed)
        if date is None:
            raise ExtractionError("closing date not parseable")
        facts.append(scholarship_fact(page, i, i + 1, printed.split()[1], deadlines=[deadline_entry(date, label)]))
    return facts


def extract(page):
    value = page.index(r"^6\.1 The scholarship provides tuition fee assistance at a value of")
    postgraduate = re.search(r"\$([\d,]+) for postgraduate", " ".join(page.lines[value : value + 2]))
    if not postgraduate:
        raise ExtractionError("postgraduate value not found")
    intl = page.index(r"^2\.1 Applicants must be new full-fee paying international students")
    citizens = page.index(r"^2\.2 Applicants must be citizens of")
    prior = page.index(r"^2\.4 Applicants cannot be previous University of Canterbury students")
    tenure = page.index(r"^7\.3 The scholarship is tenable for one year")
    held = page.index(r"^7\.7 This scholarship cannot be held concurrently")
    withdrawn = page.index(r"^7\.9 The scholarship may be withdrawn")
    apply = page.index(r"^Applications must be made online")
    return [
        # A bare "$" means NZD is assumed; the postgraduate figure applies to a Master's.
        scholarship_fact(page, value, value + 1, postgraduate[1], assumed=True,
                         tuition_amount=float(postgraduate[1].replace(",", "")), currency="NZD",
                         amount_levels=["master"]),
        scholarship_fact(page, intl, intl + 1, "international", international_eligible=True),
        # Any postgraduate programme; the documented value is for a Master's, so the scope stays at that level.
        scope_fact(page, intl, intl + 1, "postgraduate1", "nz-canterbury", ["master"]),
        scholarship_fact(page, citizens, citizens + 1, "Vietnam",
                         eligible_nationalities=countries_in(" ".join(page.lines[citizens : citizens + 2]))),
        scholarship_fact(page, prior, prior + 2, "previous",
                         eligibility_text="New full-fee paying international students; not previous UC students, "
                                          "including bachelor's graduates applying for a master's programme"),
        scholarship_fact(page, tenure, tenure, "one", award_period="One year (first year of full-time study)"),
        scholarship_fact(page, held, held + 2, "concurrently",
                         stacking_rules="Cannot be held concurrently with the UC International First Year "
                                        "Scholarship, or by students fully sponsored by a home government or the "
                                        "New Zealand Government"),
        scholarship_fact(page, withdrawn, withdrawn + 1, "withdrawn",
                         renewal_conditions="May be withdrawn and funds recovered if the enrolment, satisfactory "
                                            "academic engagement or University rules are not kept"),
        *_deadlines(page, apply),
    ]
