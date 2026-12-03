from adapters import nz_auckland_mbusan as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "nz_auckland_mbusan.html"
PID = m.IDENTITY.id


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Master of Business Analytics"
    assert facts["duration_months"].fact.value == 15
    assert facts["credits"].fact.value == 180
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 81989.8, "currency": "NZD", "tuition_basis": "full_programme"}
    assert tuition.evidence.verification_status == "verified"
    assert facts[f"intakes.{PID}-q2.start_date"].fact.value["start_date"] == "2027-04-12"
    assert facts[f"intakes.{PID}-q4.start_date"].fact.value["start_date"] == "2027-09-27"
    assert facts[f"intakes.{PID}-q2.application_deadline"].fact.value["application_deadline"] == "2027-02-01"
    assert facts[f"intakes.{PID}-q4.application_deadline"].fact.value["application_deadline"] == "2027-07-01"


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "81,989.80", "84,000.00", "tuition_raw")
