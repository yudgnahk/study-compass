"""Parsing helpers, evidence rules and normalisation."""

from datetime import UTC, datetime

import pytest

from extract import run_adapter
from facts import ExtractionError, Fact, Identity
from page import to_page
from parsing import academic_year_of, parse_date, parse_duration_months, parse_money

NOW = datetime(2026, 12, 3, tzinfo=UTC)


@pytest.mark.parametrize("text,amount,currency", [
    ("NZ$58,258", 58258, "NZD"), ("AUD $60,952", 60952, "AUD"), ("A$60952", 60952, "AUD"),
    ("€ 24900", 24900, "EUR"), ("€23,314", 23314, "EUR"), ("$57,640.00", 57640, None),
    ("1,500 euros per semester", 1500, "EUR"), ("SEK 33,000 per month", 33000, "SEK"),
    ("NZ$81,989.80", 81989.8, "NZD"),
])
def test_parse_money(text, amount, currency):
    money = parse_money(text)
    assert (money.amount, money.currency) == (amount, currency)


def test_parse_money_none():
    assert parse_money("free of tuition") is None


@pytest.mark.parametrize("text,expected", [
    ("8 December 2026", "2026-12-08"), ("01 May 2027", "2027-05-01"), ("December 2026", "2026-12"),
    ("1st April 2027", "2027-04-01"), ("31 February 2027", None), ("no date", None),
])
def test_parse_date_keeps_precision(text, expected):
    assert parse_date(text) == expected


@pytest.mark.parametrize("text,months", [
    ("24 months (120 EC)", 24), ("2 year(s) full-time", 24), ("1.5 Years", 18), ("4 semesters (2 years)", 24),
    ("12 Months Full-time", 12), ("varies", None), ("0.3 years", None),
])
def test_parse_duration(text, months):
    assert parse_duration_months(text) == months


def test_academic_year_of():
    assert academic_year_of("2027-2028") == "2027" and academic_year_of("fees 2027") == "2027"
    assert academic_year_of("no year") is None and academic_year_of(None) is None


class FakeAdapter:
    SOURCE_ID = "src-x"
    IDENTITY = Identity("p-2027", "U", "NZ", "master", ("AI",), "2027")
    EXPECTED = ("tuition",)

    def __init__(self, facts):
        self.facts = facts

    def extract(self, page):
        return self.facts


def fee(excerpt="Fee NZ$100", year="2027", assumed=False, amount=100.0):
    value = {"tuition_raw": amount, "currency": "NZD", "tuition_basis": "per_year"}
    return Fact("tuition", value, excerpt, year, assumed)


PAGE = to_page("src-x", "https://x.example/", "<title>T</title><p>Fee NZ$100</p>")


def status_of(adapter):
    return run_adapter(adapter, PAGE, NOW)[0].evidence.verification_status


def test_verified_only_with_matching_year_support_and_stated_parts():
    assert status_of(FakeAdapter([fee()])) == "verified"
    assert status_of(FakeAdapter([fee(year="2026")])) == "unverified"
    assert status_of(FakeAdapter([fee(year=None)])) == "unverified"
    assert status_of(FakeAdapter([fee(assumed=True)])) == "unverified"


@pytest.mark.parametrize("bad", [
    fee(excerpt="Fee NZ$999"),                      # excerpt not on the page
    fee(excerpt="Fee NZ$100 " + "word " * 30),      # over 25 words
    fee(amount=-5.0), fee(amount=0.0),              # implausible amounts
])
def test_bad_facts_are_rejected(bad):
    with pytest.raises(ExtractionError):
        run_adapter(FakeAdapter([bad]), PAGE, NOW)


def test_missing_expected_field_is_rejected():
    with pytest.raises(ExtractionError, match="expected fields missing"):
        run_adapter(FakeAdapter([]), PAGE, NOW)


def test_adapter_crash_is_a_rejection_not_an_exception():
    class Boom(FakeAdapter):
        def extract(self, page):
            raise KeyError("x")
    with pytest.raises(ExtractionError, match="adapter failed"):
        run_adapter(Boom([]), PAGE, NOW)


def test_page_hash_ignores_markup_scripts_and_whitespace():
    a = to_page("s", "u", "<title>T</title><script>var t=1</script><p>Fee   1</p>")
    b = to_page("s", "u", "<title>T</title><script>var t=2</script><div>\n<p>Fee 1</p></div><!-- c -->")
    assert a.content_hash == b.content_hash
    assert a.content_hash != to_page("s", "u", "<title>T</title><p>Fee 2</p>").content_hash


def test_every_registered_adapter_has_a_registry_source_and_test_fixture():
    from harness import FIXTURES, REGISTRY

    from adapters import load_adapters

    for sid, module in load_adapters().items():
        assert sid in REGISTRY, sid
        assert (FIXTURES / f"{module.__name__.rsplit('.', 1)[1]}.html").exists(), sid
