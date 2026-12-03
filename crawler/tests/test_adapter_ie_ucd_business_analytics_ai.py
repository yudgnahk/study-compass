from adapters import ie_ucd_business_analytics_ai as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "ie_ucd_business_analytics_ai.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Business Analytics & AI"
    assert facts["duration_months"].fact.value == 12
    assert facts["credits"].fact.value == 90
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 26710, "currency": "EUR", "tuition_basis": "per_year"}  # not B858 part-time
    assert fee.evidence.verification_status == "unverified"  # no fee year on the page


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "€ 26710", "€ 27000", "tuition_raw")
