"""UCLouvain 2026-27 registration fees (shared page): full tuition fee plus the non-EU additional contribution."""

from builders import money_at, note_fact, other_fee_fact, tuition_fact
from facts import Identity
from parsing import academic_year_of

SOURCE_ID = "src-be-uclouvain-tuition-fee-amount"
IDENTITY = Identity("be-uclouvain-master-cs-ai-2027", "UCLouvain", "BE", "master",
                    ("Computer Science", "AI"), "2027")
EXPECTED = ("tuition", "tuition_note", "other_fee")


def extract(page):
    year_line = page.index(r"^Registration fees for the \d{4}.\d{4} academic year")
    full = page.index(r"^- Full tuition fee:$", year_line)
    contribution = page.index(r"additional contribution \(€[\d,]+\), which will be added to the full tuition fee")
    exempt = page.index(r"^- Citizens of a country mentioned in Annexes 1 to 3", contribution)
    year = academic_year_of(page.lines[year_line])
    money = money_at(page, contribution, after="additional contribution")
    return [
        # Printed for EU students; non-EU students pay it plus the contribution, so it stays unverified.
        tuition_fact(page, full + 1, basis="per_year", year=year, assumed_basis=True, first=year_line, last=full + 1),
        other_fee_fact(page, contribution, label="Additional contribution for non-EU students",
                       amount=money.amount, currency=money.currency, token=money.printed),
        note_fact(page, exempt, exempt + 1, "Annexes",
                  "Full tuition fee is shown for EU students, pending government approval; non-EU students add the "
                  "additional contribution unless exempt (for example citizens of countries in Annexes 1 to 3)"),
    ]
