from adapters import ie_ul_finance as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "ie_ul_finance.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Masters of Science in Finance"
    assert facts["name"].evidence.verification_status == "verified"
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 18400, "currency": "EUR", "tuition_basis": "per_year"}
    assert fee.evidence.academic_year == "2026"  # a 2026-27 table stays 2026
    assert fee.evidence.verification_status == "unverified"  # includes the student levy


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "€18400", "€19000", "tuition_raw")
