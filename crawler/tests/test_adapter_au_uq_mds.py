from adapters import au_uq_mds as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "au_uq_mds.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Master of Data Science"
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 60952, "currency": "AUD", "tuition_basis": "per_year"}
    assert tuition.evidence.verification_status == "verified"
    assert tuition.evidence.academic_year == "2027"


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "60,952", "63,100", "tuition_raw")
