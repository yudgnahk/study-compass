"""Shared parsing helpers for money, dates, durations and academic years (English pages)."""

import re
from dataclasses import dataclass
from datetime import date

CODES = "AUD|NZD|USD|EUR|GBP|CHF|CAD|SEK|DKK|NOK"
SYMBOLS = {"A$": "AUD", "AU$": "AUD", "NZ$": "NZD", "US$": "USD", "C$": "CAD", "€": "EUR", "£": "GBP"}
MONEY_RE = re.compile(
    rf"(?P<code>{CODES})?\s*(?P<sym>A\$|AU\$|NZ\$|US\$|C\$|[€£$])?\s*"
    r"(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)(?:\s*(?P<post>euros?))?",
    re.I,
)
MONTHS = ("january", "february", "march", "april", "may", "june", "july", "august",
          "september", "october", "november", "december")
DATE_RE = re.compile(
    r"(?:(?P<d>\d{1,2})(?:st|nd|rd|th)?\s+)?(?P<m>" + "|".join(MONTHS) + r")\s*,?\s+(?P<y>\d{4})", re.I
)
DURATION_RE = re.compile(r"(?P<n>\d+(?:\.\d+)?)\s*(?P<unit>months?|years?|year\(s\))", re.I)
DURATION_RANGE_RE = re.compile(
    r"(?<![\d.])(?P<a>\d+(?:\.\d+)?)\s*(?P<ua>months?|years?)?\s*(?:-|–|—|to)\s*(?P<b>\d+(?:\.\d+)?)\s*"
    r"(?P<ub>months?|years?|year\(s\))",
    re.I,
)
YEAR_RE = re.compile(r"\b(20\d{2})\b")


DOT_THOUSANDS_RE = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d{2})?(?![\d.,])")


@dataclass(frozen=True)
class Money:
    amount: float
    currency: str | None  # None when the page prints a bare "$"
    printed: str  # the number exactly as printed, used to anchor excerpts


def parse_money(text: str) -> Money | None:
    """First amount in `text`; thousands use commas, decimals a dot. Next to a currency, '€ 26.479' is dot-thousands."""
    m = MONEY_RE.search(text)
    if not m:
        return None
    currency = (m["code"] or "").upper() or SYMBOLS.get(m["sym"] or "") or ("EUR" if m["post"] else None)
    dotted = DOT_THOUSANDS_RE.match(text, m.start("num")) if (m["code"] or m["sym"] or m["post"]) else None
    if dotted:
        return Money(float(dotted[0].replace(".", "").replace(",", ".")), currency, dotted[0])
    return Money(float(m["num"].replace(",", "")), currency, m["num"])


def parse_date(text: str) -> str | None:
    """First 'D Month YYYY' or 'Month YYYY' as YYYY-MM-DD / YYYY-MM; an absent day stays month precision."""
    m = DATE_RE.search(text)
    if not m:
        return None
    year, month = int(m["y"]), MONTHS.index(m["m"].lower()) + 1
    if m["d"] is None:
        return f"{year:04d}-{month:02d}"
    try:
        return date(year, month, int(m["d"])).isoformat()
    except ValueError:
        return None


def _whole_months(n: float, unit: str) -> int | None:
    months = n if unit.lower().startswith("month") else n * 12
    return int(months) if months == int(months) and months > 0 else None


def parse_duration_range(text: str) -> tuple[int, int] | None:
    """'12-18 months' / '1 to 2 years' as (low, high) months; None when absent or not whole months."""
    m = DURATION_RANGE_RE.search(text)
    if not m:
        return None
    low = _whole_months(float(m["a"]), m["ua"] or m["ub"])
    high = _whole_months(float(m["b"]), m["ub"])
    return (low, high) if low and high and low < high else None


def parse_duration_months(text: str) -> int | None:
    """A single duration; a range is not one value, so it never yields its upper (or lower) bound."""
    if parse_duration_range(text):
        return None
    m = DURATION_RE.search(text)
    if not m:
        return None
    return _whole_months(float(m["n"]), m["unit"])


def academic_year_of(label: str | None) -> str | None:
    """Start year of a label such as '2027', '2027-2028' or '2027 fees'; None when absent."""
    m = YEAR_RE.search(label or "")
    return m.group(1) if m else None


EU_AMOUNT_RE = re.compile(r"(?<![\d,.])\d{1,3}(?:\.\d{3})*,\d{2}(?!\d)")
US_DATE_RE = re.compile(r"(?P<m>[A-Za-z]+)\s+(?P<d>\d{1,2}),\s*(?P<y>\d{4})")


def parse_eu_amount(text: str) -> float | None:
    """First Belgian/European-format amount: '9.493,92' -> 9493.92."""
    m = EU_AMOUNT_RE.search(text)
    return float(m.group(0).replace(".", "").replace(",", ".")) if m else None


def parse_us_date(text: str) -> str | None:
    """First 'March 1, 2027' as YYYY-MM-DD; None when absent or not a real date."""
    m = US_DATE_RE.search(text)
    return parse_date(f"{m['d']} {m['m']} {m['y']}") if m else None


COUNTRY_CODES = {"brunei": "BN", "burma": "MM", "cambodia": "KH", "indonesia": "ID", "laos": "LA", "malaysia": "MY",
                 "myanmar": "MM", "philippines": "PH", "singapore": "SG", "thailand": "TH", "timor leste": "TL",
                 "timor-leste": "TL", "vietnam": "VN"}


def countries_in(text: str) -> list[str]:
    """ISO codes of the South-East Asian countries named in `text`, sorted and unique."""
    lowered = text.lower()
    return sorted({code for name, code in COUNTRY_CODES.items() if name in lowered})
