"""Pisa tuition 2026/27 (shared page): students with income abroad pay the EUR 2,900 maximum times a country coefficient."""

from adapters.it_pisa_aide_programme import IDENTITY  # noqa: F401  (the programme these fees apply to)
from builders import money_at, note_fact, other_fee_fact

SOURCE_ID = "src-it-pisa-tuition-fees"
EXPECTED = ("tuition_note", "other_fee")


def extract(page):
    abroad = page.index(r"^Annual contribution and reductions for students with income and/or assets abroad")
    coefficient = page.index(r"^fixed coefficient based on the student.s country of origin", abroad)
    tax = page.index(r"^€ [\d.,]+ regional tax", coefficient)
    stamp = page.index(r"^€ [\d.,]+ stamp duty", tax)
    regional, duty = money_at(page, tax), money_at(page, stamp)
    return [
        note_fact(page, coefficient - 2, coefficient, "coefficient",
                  "Students with income and assets abroad pay the annual fee of EUR 2,900 multiplied by a fixed "
                  "coefficient for their country of origin; the country table is linked from the page, not extracted"),
        other_fee_fact(page, tax, label="Regional tax", amount=regional.amount, currency="EUR", token=regional.printed),
        other_fee_fact(page, stamp, label="Stamp duty, first enrolment only", amount=duty.amount, currency="EUR",
                       token=duty.printed),
    ]
