"""Fact constructors that keep adapters short; each builds its own excerpt from the page text."""

import re

from facts import ExtractionError, Fact
from page import Page
from parsing import parse_duration_months, parse_money

CREDITS_RE = re.compile(r"(\d{2,3})\s*(?:ECTS|EC|credits?|points?)\b|(?:ECTS credits|credits)\D{0,12}(\d{2,3})", re.I)


def name_fact(page: Page, i: int, value: str, year: str | None, last: int | None = None) -> Fact:
    return Fact("name", value, page.excerpt(i, last if last is not None else i, value), year)


def duration_fact(page: Page, i: int, year: str | None, last: int | None = None) -> Fact:
    end = i if last is None else last
    text = " ".join(page.lines[i : end + 1])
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


def tuition_fact(page: Page, i: int, *, basis: str, year: str | None, assumed_currency: str | None = None,
                 assumed_basis: bool = False, first: int | None = None, last: int | None = None,
                 after: str | None = None) -> Fact:
    """Tuition from lines[i] (text after the `after` pattern, if given). An unprinted currency or unstated basis is `assumed`."""
    text = page.lines[i]
    if after and (m := re.search(after, text, re.I)):
        text = text[m.end():]
    money = parse_money(text)
    if money is None:
        raise ExtractionError("tuition amount not parseable")
    currency = money.currency or assumed_currency
    if currency is None:
        raise ExtractionError("tuition currency not stated")
    value = {"tuition_raw": money.amount, "currency": currency, "tuition_basis": basis}
    excerpt = page.excerpt(i if first is None else first, i if last is None else last, money.printed)
    return Fact("tuition", value, excerpt, year, assumed=money.currency is None or assumed_basis)


def intake_fact(page: Page, programme_id: str, slug: str, *, key: str, value: str, first: int,
                last: int, token: str, year: str | None) -> Fact:
    """One intake attribute (start_date, application_deadline or status); intakes merge by id."""
    return Fact("intake", {"id": f"{programme_id}-{slug}", key: value}, page.excerpt(first, last, token), year)
