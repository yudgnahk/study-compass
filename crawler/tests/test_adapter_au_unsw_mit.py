from adapters import au_unsw_mit as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "au_unsw_mit.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Master of Information Technology"
    assert facts["duration_months"].fact.value == 24
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 130500, "currency": "AUD", "tuition_basis": "full_programme"}
    assert tuition.evidence.academic_year == "2026"
    assert tuition.evidence.verification_status == "unverified"  # bare "$": AUD is assumed
    assert "credits" not in facts  # "Units of Credit" is not a points/ECTS figure


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "130,500", "135,000", "tuition_raw")
