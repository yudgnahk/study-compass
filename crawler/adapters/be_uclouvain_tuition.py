"""UCLouvain 2026-27 registration fees (shared page): the non-EU additional contribution; no tuition is taken."""

from builders import money_at, note_fact, other_fee_fact

from adapters.be_uclouvain_sinf2m_programme import IDENTITY  # noqa: F401  (registers the programme)

SOURCE_ID = "src-be-uclouvain-tuition-fee-amount"
EXPECTED = ("tuition_note", "other_fee")


def extract(page):
    year_line = page.index(r"^Registration fees for the \d{4}.\d{4} academic year")
    full = page.index(r"^- Full tuition fee:$", year_line)
    contribution = page.index(r"additional contribution \(€[\d,]+\), which will be added to the full tuition fee")
    exempt = page.index(r"^- Citizens of a country mentioned in Annexes 1 to 3", contribution)
    base = money_at(page, full + 1)
    extra = money_at(page, contribution, after="additional contribution")
    # The page states no total tuition for non-EU students and the EU fee is not theirs, so tuition stays null.
    note = (f"Non-EU students pay the full tuition fee (EUR {base.printed}, as for EU students) plus the additional "
            f"contribution (EUR {extra.printed}) unless exempt (for example citizens of countries in Annexes 1 to 3); "
            "fees pending government approval")
    return [
        other_fee_fact(page, contribution, label="Additional contribution for non-EU students",
                       amount=extra.amount, currency=extra.currency, token=extra.printed),
        note_fact(page, exempt, exempt + 1, "Annexes", note),
    ]
