"""Parsing helpers, evidence rules and normalisation."""

from datetime import UTC, datetime

import pytest

from extract import run_adapter
from facts import ExtractionError, Fact, Identity
from page import to_page
from parsing import (academic_year_of, countries_in, parse_date, parse_duration_months, parse_duration_range,
                     parse_eu_amount, parse_money, parse_us_date)

NOW = datetime(2026, 12, 3, tzinfo=UTC)


@pytest.mark.parametrize("text,amount,currency", [
    ("NZ$58,258", 58258, "NZD"), ("AUD $60,952", 60952, "AUD"), ("A$60952", 60952, "AUD"),
    ("€ 24900", 24900, "EUR"), ("€23,314", 23314, "EUR"), ("$57,640.00", 57640, None),
    ("1,500 euros per semester", 1500, "EUR"), ("SEK 33,000 per month", 33000, "SEK"),
    ("NZ$81,989.80", 81989.8, "NZD"), ("MSc € 26.479", 26479, "EUR"), ("EUR 1.234.567", 1234567, "EUR"),
    ("€ 26.479,50", 26479.5, "EUR"), ("€ 12.5", 12.5, "EUR"),
])
def test_parse_money(text, amount, currency):
    money = parse_money(text)
    assert (money.amount, money.currency) == (amount, currency)


def test_dot_thousands_need_a_currency():
    assert parse_money("section 3.100 applies").amount == 3.1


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


@pytest.mark.parametrize("text,bounds", [
    ("12-18 months", (12, 18)), ("12–18 months full-time", (12, 18)), ("13 – 18 months", (13, 18)),
    ("1-2 years", (12, 24)), ("1 to 2 years", (12, 24)), ("6 months - 2 years", (6, 24)),
    ("18 months", None), ("2027 - 18 months", None), ("1.5-2 years", (18, 24)), ("varies", None),
])
def test_parse_duration_range(text, bounds):
    assert parse_duration_range(text) == bounds


@pytest.mark.parametrize("text", ["12-18 months", "1-2 years", "12 to 18 months full-time"])
def test_a_range_is_never_one_duration(text):
    assert parse_duration_months(text) is None


def test_countries_in_maps_names_to_sorted_iso_codes():
    text = "Burma, Cambodia, Myanmar, Timor Leste, or Vietnam; also Narnia"
    assert countries_in(text) == ["KH", "MM", "TL", "VN"]
    assert countries_in("nowhere") == []


@pytest.mark.parametrize("text,amount", [
    ("9.493,92", 9493.92), ("5.613,12 euro", 5613.12), ("1.234.567,89", 1234567.89), ("12,50", 12.5),
    ("9,493.92", None), ("no amount", None),
])
def test_parse_eu_amount(text, amount):
    assert parse_eu_amount(text) == amount


@pytest.mark.parametrize("text,expected", [
    ("March 1, 2027", "2027-03-01"), ("for non-EEA-citizens: before March 1, 2027", "2027-03-01"),
    ("June 31, 2027", None), ("1 March 2027", None),
])
def test_parse_us_date(text, expected):
    assert parse_us_date(text) == expected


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


def fee(excerpt="Fee NZ$100", year="2027", assumed=False, amount=100.0, basis="per_year"):
    value = {"tuition_raw": amount, "currency": "NZD", "tuition_basis": basis}
    return Fact("tuition", value, excerpt, year, assumed)


PAGE = to_page("src-x", "https://x.example/", "<title>T</title><p>Fee NZ$100</p>")


def status_of(adapter):
    return run_adapter(adapter, PAGE, NOW)[0].evidence.verification_status


def test_verified_needs_stated_year_support_and_stated_parts():
    assert status_of(FakeAdapter([fee()])) == "verified"
    assert status_of(FakeAdapter([fee(year="2026")])) == "verified"  # a previous-year fee keeps its own year
    assert status_of(FakeAdapter([fee(year=None)])) == "unverified"
    assert status_of(FakeAdapter([fee(assumed=True)])) == "unverified"
    assert status_of(FakeAdapter([fee(basis="unknown")])) == "unverified"


def test_zero_tuition_needs_an_explicit_free_statement():
    free = to_page("src-x", "https://x.example/", "<title>T</title><p>Doctoral studies are free of tuition fees.</p>")
    zero = Fact("tuition", {"tuition_raw": 0, "currency": None, "tuition_basis": None},
                "Doctoral studies are free of tuition fees.", None)
    assert run_adapter(FakeAdapter([zero]), free, NOW)[0].evidence.verification_status == "verified"
    with pytest.raises(ExtractionError, match="implausible"):
        run_adapter(FakeAdapter([Fact("tuition", zero.value, "Fee NZ$100", None)]), PAGE, NOW)


def test_amount_taken_out_must_still_show_the_printed_total():
    value = {"tuition_raw": 96.0, "currency": "NZD", "tuition_basis": "per_year"}
    assert status_of(FakeAdapter([Fact("tuition", value, "Fee NZ$100", "2027", printed=100.0)])) == "verified"
    assert status_of(FakeAdapter([Fact("tuition", value, "Fee NZ$100", "2027", printed=90.0)])) == "unverified"


def test_range_must_be_ordered_and_shown():
    page = to_page("src-x", "https://x.example/", "<title>T</title><p>Fee $9,000 - $10,000</p>")
    good = {"tuition_range_min": 9000.0, "tuition_range_max": 10000.0, "currency": "NZD", "tuition_basis": "per_year"}
    ranged = FakeAdapter([Fact("tuition_range", good, "Fee $9,000 - $10,000", "2027")])
    ranged.EXPECTED = ("tuition_range",)
    assert run_adapter(ranged, page, NOW)
    swapped = FakeAdapter([Fact("tuition_range", {**good, "tuition_range_min": 10000.0, "tuition_range_max": 9000.0},
                                "Fee $9,000 - $10,000", "2027")])
    swapped.EXPECTED = ("tuition_range",)
    with pytest.raises(ExtractionError):
        run_adapter(swapped, page, NOW)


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
        name = module.__name__.rsplit(".", 1)[1]
        assert (FIXTURES / f"{name}.html").exists() or (FIXTURES / f"{name}.txt").exists(), sid


def test_per_credits_fee_carries_its_credit_count_and_nothing_else_does():
    from builders import tuition_fact

    page = to_page("src", "https://example.test", "<html><head><title>T</title></head><body><p>NZ$31,327.20</p></body></html>")
    i = page.index("31,327")
    fact = tuition_fact(page, i, basis="per_credits", credits=120, year="2027")
    assert fact.value == {"tuition_raw": 31327.2, "currency": "NZD", "tuition_basis": "per_credits",
                          "tuition_basis_credits": 120}
    assert "tuition_basis_credits" not in tuition_fact(page, i, basis="per_year", year="2027").value
    for kwargs in ({"basis": "per_credits"}, {"basis": "per_year", "credits": 120}):
        with pytest.raises(ExtractionError):
            tuition_fact(page, i, year="2027", **kwargs)
