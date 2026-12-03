from adapters import nz_canterbury_phd_fees as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "nz_canterbury_phd_fees.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Doctor of Philosophy (PhD)"
    assert facts["credits"].fact.value == 360
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 9084, "currency": "NZD", "tuition_basis": "per_year"}
    assert tuition.evidence.verification_status == "unverified"  # range lower bound, assumed currency/basis


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "$9,084 - $10,940", "$9,500 - $11,000", "tuition_raw")
