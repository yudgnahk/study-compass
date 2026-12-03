"""Otago Business School 2027 international fees: the Master of Business subject rows (NZ$ per year, 180 points)."""

from functools import partial

from adapters.nz_otago_mbus_programme import IDENTITIES
from builders import tuition_fact
from facts import Fact, ProgrammeEntry

SOURCE_ID = "src-nz-otago-business-intl-fees"


def subject_fee(label, page):
    head = page.index(r"^Annual fees 2027$")
    start = page.index(r"^Master of Business$", head)
    end = page.index(r"^Master of Sustainable Business$", start)
    row = page.index(rf"^{label}$", start, end)
    fee = page.index(r"^\$[\d,]+$", row + 1, row + 3)
    points = page.index(r"^\d{3}$", start, start + 4)
    # The table header says NZ$ per year; the cell prints a bare "$", so the currency stays assumed.
    return [tuition_fact(page, fee, basis="per_year", year="2027", assumed_currency="NZD", first=row, last=fee),
            Fact("credits", int(page.lines[points]), page.excerpt(start, points, page.lines[points]))]


PROGRAMMES = [ProgrammeEntry(i, ("tuition", "credits"), partial(subject_fee, label)) for label, i in IDENTITIES.items()]
