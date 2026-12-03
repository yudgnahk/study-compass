"""KU Leuven Advanced Master of AI: deadline and standard fee (2026-27, so unlabelled: evidence years must equal the 2027 record)."""

import re

from builders import intake_fact
from facts import ExtractionError, Fact, Identity
from parsing import academic_year_of, parse_date

SOURCE_ID = "src-be-kuleuven-mai-application"
IDENTITY = Identity("be-kuleuven-master-ai-2027", "KU Leuven", "BE", "master", ("AI",), "2027")
EXPECTED = ("tuition", "intake")


def _eu_amount(text: str) -> float:
    """'9.493,92' -> 9493.92 (the page prints Belgian number format)."""
    m = re.search(r"\d{1,3}(?:\.\d{3})*,\d{2}", text)
    if not m:
        raise ExtractionError("tuition amount not parseable")
    return float(m.group(0).replace(".", "").replace(",", "."))


def _us_date(text: str) -> str:
    """'March 1, 2027' -> '2027-03-01'."""
    m = re.search(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", text)
    iso = parse_date(f"{m[2]} {m[1]} {m[3]}") if m else None
    if iso is None:
        raise ExtractionError("deadline not parseable")
    return iso


def extract(page):
    year_line = page.index(r"^for the academic year \d{4}-\d{4}:?$")
    deadline = page.index(r"^for non-EEA-citizens: before ", year_line)
    fee = page.index(r"^Tuition fee \d{4}-\d{4}")
    standard = page.index(r"^For all the other admitted students", fee)
    amount = page.lines[standard + 1]
    return [
        Fact("tuition", {"tuition_raw": _eu_amount(amount), "currency": "EUR", "tuition_basis": "per_year"},
             page.excerpt(standard, standard + 2, amount), None, assumed=True),
        intake_fact(page, IDENTITY.id, "main", key="application_deadline", value=_us_date(page.lines[deadline]),
                    first=year_line, last=deadline, token="March", year=academic_year_of(page.lines[year_line])),
    ]
