"""University of Galway postgraduate fee table: the CS-AI non-EU total, which includes levies (cross-check only)."""

from adapters.ie_galway_cs_ai_programme import IDENTITY  # noqa: F401  (registers the programme)
from builders import money_at, note_fact

SOURCE_ID = "src-ie-galway-pg-fees-2027-28"
EXPECTED = ("tuition_note",)


def extract(page):
    row = page.index(r"^1MAI1$")
    heading = max(i for i in range(row) if page.lines[i] == "International (non-EU) Fee")
    total = money_at(page, row + 3)
    note = (f"Fee table prints €{total.printed} per year as the non-EU total including levies; "
            "tuition itself is the programme page figure, excluding the levy.")
    return [note_fact(page, heading, heading + 1, "(Total", note)]
