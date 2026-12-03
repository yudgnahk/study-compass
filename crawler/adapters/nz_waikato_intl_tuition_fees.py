"""Waikato international fee table: the 2027 column for each business master's (one fetch, six programmes)."""

import re
from functools import partial

from builders import tuition_fact
from adapters import nz_waikato_maf_programme as maf
from adapters import nz_waikato_mbm_programme as mbm
from adapters import nz_waikato_mbus_programme as mbus
from adapters import nz_waikato_mdigibus_programme as mdigibus
from adapters.nz_waikato_mmgt_programme import FINTECH, MARKETING
from facts import ExtractionError, Fact, ProgrammeEntry
from parsing import parse_money

SOURCE_ID = "src-nz-waikato-intl-tuition-fees"
YEAR = "2027"
# Header order of the Masters table; the 2027 columns are the last one or two per row.
HEADER = ("2026 Estimated Fees", "120 points", "2026 Estimated Fees", "180 points",
          "2027 Estimated Fees", "120 points", "2027 Estimated Fees", "180 points")
RANGE_NOTE = "Lower amount is for 120 points, higher amount for 180 points"


def _row(page, label):
    """Row label index and the amount lines under it, checked against the Masters table header."""
    masters = page.index(r"^Masters$")
    head = page.index(r"^Qualification$", masters)
    if tuple(page.lines[head + 1 : head + 1 + len(HEADER)]) != HEADER:
        raise ExtractionError("fee table columns changed")
    i = page.index(rf"^{re.escape(label)}$", head)
    amounts = []
    while re.match(r"^\$[\d,]+$", page.lines[i + 1 + len(amounts)]):
        amounts.append(page.lines[i + 1 + len(amounts)])
    return i, amounts


def _fee_180(label, page):
    i, amounts = _row(page, label)
    if len(amounts) != 2:
        raise ExtractionError(f"{label}: expected 2026 and 2027 amounts for 180 points")
    # Bare "$" (NZD assumed) keeps the fee unverified.
    return [tuition_fact(page, i + 2, basis="full_programme", year=YEAR, assumed_currency="NZD",
                         first=i, last=i + 2)]


def _fee_120_to_180(label, page):
    i, amounts = _row(page, label)
    if len(amounts) != 4:
        raise ExtractionError(f"{label}: expected 120 and 180 point amounts for 2026 and 2027")
    low, high = parse_money(amounts[2]), parse_money(amounts[3])
    value = {"tuition_range_min": low.amount, "tuition_range_max": high.amount, "currency": "NZD",
             "tuition_basis": "full_programme"}
    excerpt = page.excerpt(i, i + 4, low.printed)
    return [Fact("tuition_range", value, excerpt, YEAR, assumed=True),
            Fact("tuition_note", RANGE_NOTE, excerpt)]


def _entry(identity, label, reader, expected):
    return ProgrammeEntry(identity, expected, partial(reader, label))


PROGRAMMES = [
    _entry(maf.IDENTITY, "Master of Applied Finance", _fee_180, ("tuition",)),
    _entry(mbm.IDENTITY, "Master of Business and Management", _fee_180, ("tuition",)),
    _entry(MARKETING, "Master of Management", _fee_180, ("tuition",)),
    _entry(FINTECH, "Master of Management", _fee_180, ("tuition",)),
    _entry(mdigibus.IDENTITY, "Master of Digital Business", _fee_120_to_180, ("tuition_range",)),
    _entry(mbus.IDENTITY, "Master of Business", _fee_120_to_180, ("tuition_range",)),
]
