from adapters import au_anu_mmlcv as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "au_anu_mmlcv.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Master of Machine Learning and Computer Vision"
    assert facts["duration_months"].fact.value == 24
    assert facts["duration_months"].evidence.verification_status == "verified"
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 57640, "currency": "AUD", "tuition_basis": "per_year"}
    assert tuition.evidence.verification_status == "unverified"  # page prints a bare "$"


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "57,640.00", "59,000.00", "tuition_raw")
