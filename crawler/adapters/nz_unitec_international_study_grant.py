"""Unitec International Study Grant 2027: fixed tuition grant for Master of Applied Business, not combinable per its terms."""

from builders import deadline_entry, money_at, scholarship_fact
from facts import ExtractionError, ScholarshipIdentity
from parsing import parse_date

from adapters.nz_unitec_mab import IDENTITY as MAB

SOURCE_ID = "src-nz-unitec-international-study-grant"
SCHOLARSHIP = ScholarshipIdentity("nz-unitec-international-study-grant", "Unitec International Study Grant",
                                  "Unitec", "NZ")
EXPECTED = ("scholarship",)


def _deadlines(page):
    """One fact per intake row under "Application deadlines 2027"; the rows apply to this programme or to all."""
    head = page.index(r"^Application deadlines \d{4}$")
    facts = []
    for i in range(head + 1, head + 4):
        label, _, printed = page.lines[i].partition(": ")
        date = parse_date(printed)
        if not label.startswith("Semester ") or date is None:
            raise ExtractionError(f"deadline row not parseable: {page.lines[i][:40]!r}")
        facts.append(scholarship_fact(page, i, i, printed.split()[-2], deadlines=[deadline_entry(date, label)]))
    return facts


def extract(page):
    row = page.index(r"^Master of Applied Business$", page.index(r"^Early Bird International Study Grants 2027$"))
    year = page.index(r"^For multi-year programmes commenced in 2027, the grant is only applied", row)
    intl = page.index(r"^1\. Be an ākonga nō tāwāhi", year)
    other = page.index(r"^1\. They are recipients of another grant, scholarship, award", intl)
    money = money_at(page, row + 1)
    return [
        # A bare "$" means NZD is assumed.
        scholarship_fact(page, row, row + 1, money.printed, assumed=money.currency is None,
                         tuition_amount=money.amount, currency=money.currency or "NZD", award_type="tuition_fixed",
                         eligible_programme_ids=[MAB.id]),
        scholarship_fact(page, year, year, "first year",
                         award_period="Applied to fees paid for the first year of study (first 120 credits)"),
        scholarship_fact(page, intl, intl, "international", international_eligible=True,
                         eligibility_text="New international learners starting full-time study in 2027"),
        scholarship_fact(page, other, other, "another grant", stacking_allowed=False,
                         stacking_rules="Not eligible if the learner receives another grant, scholarship, award "
                                        "or concession from Unitec or external bodies"),
        *_deadlines(page),
    ]
