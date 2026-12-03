from adapters import nz_auckland_phd as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "nz_auckland_phd.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Doctor of Philosophy (PhD)"
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 9378, "currency": "NZD", "tuition_basis": "per_year"}
    assert tuition.evidence.verification_status == "verified"
    assert m.IDENTITY.degree_level == "phd"


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "NZ$9,378.00", "NZ$9,500.00", "tuition_raw")
