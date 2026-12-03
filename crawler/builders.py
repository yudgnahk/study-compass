"""Fact constructors that keep adapters short; each builds its own excerpt from the page text."""

import re

from facts import ExtractionError, Fact
from models import date_precision
from page import Page
from parsing import (EU_AMOUNT_RE, Money, MONEY_RE, DURATION_RANGE_RE, parse_duration_months, parse_duration_range,
                     parse_eu_amount, parse_money)

CREDITS_RE = re.compile(r"(\d{2,3})\s*(?:ECTS|EC|credits?|points?)\b|(?:ECTS credits|credits)\D{0,12}(\d{2,3})", re.I)


def name_fact(page: Page, i: int, value: str, year: str | None, last: int | None = None) -> Fact:
    return Fact("name", value, page.excerpt(i, last if last is not None else i, value), year)


def duration_fact(page: Page, i: int, year: str | None, last: int | None = None) -> Fact:
    """A single duration, or a "duration_range" fact when the page prints "12-18 months" (never one bound)."""
    end = i if last is None else last
    text = " ".join(page.lines[i : end + 1])
    if (bounds := parse_duration_range(text)) is not None:
        printed = DURATION_RANGE_RE.search(text)
        return Fact("duration_range", {"duration_months_min": bounds[0], "duration_months_max": bounds[1]},
                    page.excerpt(i, end, printed["a"]), year)
    m = re.search(r"\d+(?:\.\d+)?\s*(?:months?|years?|year\(s\))", text, re.I)
    months = parse_duration_months(text)
    if not m or months is None:
        raise ExtractionError("duration not parseable")
    return Fact("duration_months", months, page.excerpt(i, end, m.group(0)), year)


def credits_fact(page: Page, i: int, year: str | None, last: int | None = None) -> Fact:
    end = i if last is None else last
    m = CREDITS_RE.search(" ".join(page.lines[i : end + 1]))
    if not m:
        raise ExtractionError("credits not parseable")
    number = m.group(1) or m.group(2)
    return Fact("credits", int(number), page.excerpt(i, end, number), year)


ZERO_TUITION_RE = re.compile(r"\b(free of (?:any )?tuition fees?|no tuition fees?|tuition[- ]free)\b", re.I)
EU_CURRENCY_RE = re.compile(r"€|\beuros?\b|\bEUR\b", re.I)


def _money_text(page: Page, i: int, span: int, after: str | None) -> str:
    text = " ".join(page.lines[i : i + span])
    if after and (m := re.search(after, text, re.I)):
        text = text[m.end():]
    return text


def tuition_fact(page: Page, i: int, *, basis: str, year: str | None, assumed_currency: str | None = None,
                 assumed_basis: bool = False, first: int | None = None, last: int | None = None,
                 after: str | None = None, span: int = 1, eu: bool = False, less: float = 0,
                 credits: int | None = None) -> Fact:
    """Tuition from lines[i:i+span] (text after the `after` pattern, if given).

    An unprinted currency or unstated basis is `assumed`; basis "unknown" is never assumed. `eu` reads
    Belgian-format numbers; `less` takes an included fee (stored via other_fee_fact) out of the printed amount.
    basis "per_credits" needs `credits`: the number of credits the printed fee covers.
    """
    text = _money_text(page, i, span, after)
    if eu:
        amount = parse_eu_amount(text)
        if amount is None:
            raise ExtractionError("tuition amount not parseable")
        currency = "EUR" if EU_CURRENCY_RE.search(text) else None
        printed = EU_AMOUNT_RE.search(text).group(0)
    else:
        money = parse_money(text)
        if money is None:
            raise ExtractionError("tuition amount not parseable")
        amount, currency, printed = money.amount, money.currency, money.printed
    explicit = currency is not None
    currency = currency or assumed_currency
    if currency is None:
        raise ExtractionError("tuition currency not stated")
    value = {"tuition_raw": round(amount - less, 2), "currency": currency, "tuition_basis": basis}
    if (basis == "per_credits") != (credits is not None):
        raise ExtractionError("per_credits basis needs the credit count, and only it uses one")
    if credits is not None:
        value["tuition_basis_credits"] = credits
    end = i + span - 1 if last is None else last
    excerpt = page.excerpt(i if first is None else first, end, printed)
    return Fact("tuition", value, excerpt, year, assumed=not explicit or assumed_basis,
                printed=amount if less else None)


def zero_tuition_fact(page: Page, i: int, *, year: str | None = None) -> Fact:
    """Confirmed zero tuition: the line itself must say tuition is free (SPEC §6)."""
    m = ZERO_TUITION_RE.search(page.lines[i])
    if not m:
        raise ExtractionError("page does not state free tuition")
    value = {"tuition_raw": 0, "currency": None, "tuition_basis": None}
    return Fact("tuition", value, page.excerpt(i, i, m.group(0)), year)


def range_fact(page: Page, i: int, *, basis: str, year: str | None, assumed_currency: str | None = None,
               after: str | None = None) -> Fact:
    """A 'low - high' fee on lines[i]; stored as a range, never as tuition_raw."""
    text = _money_text(page, i, 1, after)
    found = list(MONEY_RE.finditer(text))
    if len(found) < 2:
        raise ExtractionError("tuition range not parseable")
    low, high = (parse_money(m.group(0)) for m in found[:2])
    currency = low.currency or high.currency
    if currency is None and assumed_currency is None:
        raise ExtractionError("tuition currency not stated")
    value = {"tuition_range_min": low.amount, "tuition_range_max": high.amount,
             "currency": currency or assumed_currency, "tuition_basis": basis}
    return Fact("tuition_range", value, page.excerpt(i, i, low.printed), year, assumed=currency is None)


def note_fact(page: Page, first: int, last: int, token: str, note: str) -> Fact:
    """Short free-text note about the tuition, backed by the excerpt around `token`."""
    return Fact("tuition_note", note, page.excerpt(first, last, token))


def other_fee_fact(page: Page, i: int, *, label: str, amount: float, currency: str, token: str,
                   last: int | None = None) -> Fact:
    return Fact("other_fee", {"label": label, "amount": amount, "currency": currency},
                page.excerpt(i, i if last is None else last, token))


PERCENT_RE = re.compile(r"(\d{1,3}(?:\.\d+)?)\s*%")


def money_at(page: Page, i: int, after: str | None = None) -> Money:
    """First amount on lines[i] (after the `after` pattern, if given)."""
    money = parse_money(_money_text(page, i, 1, after))
    if money is None:
        raise ExtractionError("amount not parseable")
    return money


def percent_at(page: Page, i: int) -> float:
    m = PERCENT_RE.search(page.lines[i])
    if not m:
        raise ExtractionError("percentage not parseable")
    return float(m.group(1))


def scholarship_fact(page: Page, first: int, last: int, token: str, *, assumed: bool = False, **attrs) -> Fact:
    """Scholarship attributes shown together by one excerpt; the first keyword names the evidence path."""
    return Fact("scholarship", attrs, page.excerpt(first, last, token), assumed=assumed)


def scope_fact(page: Page, first: int, last: int, token: str, university: str, levels: list[str]) -> Fact:
    """The page opens the award to every programme of `university` at `levels` (university_id slug)."""
    return scholarship_fact(page, first, last, token, scope_university=university, scope_levels=levels,
                            scope_all_programmes=True)


def deadline_entry(date: str, intake: str | None = None) -> dict:
    """One scholarship deadline row: ISO date (day or month precision), intake label, precision."""
    return {"date": date, "intake": intake, "precision": date_precision(date)}


def intake_fact(page: Page, programme_id: str, slug: str, *, key: str, value: str, first: int,
                last: int, token: str, year: str | None) -> Fact:
    """One intake attribute (start_date, application_deadline or status); intakes merge by id."""
    return Fact("intake", {"id": f"{programme_id}-{slug}", key: value}, page.excerpt(first, last, token), year)
