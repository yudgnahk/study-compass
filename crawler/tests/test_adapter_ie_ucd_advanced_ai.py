from adapters import ie_ucd_advanced_ai_programme as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "ie_ucd_advanced_ai_programme.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Advanced Artificial Intelligence"
    assert facts["duration_months"].fact.value == 12
    assert facts["credits"].fact.value == 90
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 33055, "currency": "EUR", "tuition_basis": "per_year"}
    assert fee.evidence.verification_status == "unverified"  # page labels no fee year


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "€ 33055", "€ 34000", "tuition_raw")
