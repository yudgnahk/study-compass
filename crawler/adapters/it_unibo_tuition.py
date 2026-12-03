"""Bologna tuition 2026/27 (shared page): fixed instalment plus an ISEE-based part; no programme maximum on the page."""

from adapters.it_unibo_ai_enrol import IDENTITY  # noqa: F401  (the programme these fees apply to)
from builders import note_fact, other_fee_fact
from parsing import parse_money

SOURCE_ID = "src-it-unibo-tuition-fees"
EXPECTED = ("tuition_note", "other_fee")


def extract(page):
    fixed = page.index(r"^a fixed instalment of €[\d.,]+$")
    missing = page.index(r"^If you do not submit the ISEE or documents for foreign income", fixed)
    money = parse_money(page.lines[fixed])
    return [
        other_fee_fact(page, fixed, label="Fixed instalment, always due", amount=money.amount,
                       currency=money.currency, token=money.printed),
        note_fact(page, missing, missing + 3, "maximum",
                  "Without ISEE or foreign-income documents the programme's maximum all-inclusive contribution "
                  "plus the fixed instalment is due; the per-programme maximum is in an Italian PDF, not extracted"),
    ]
