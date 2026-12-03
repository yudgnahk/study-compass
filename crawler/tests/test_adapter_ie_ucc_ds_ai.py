from adapters import ie_ucc_ds_ai_programme as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "ie_ucc_ds_ai_programme.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Data Science and Artificial Intelligence MSc"
    assert facts["duration_months"].fact.value == 12
    assert facts["credits"].fact.value == 90
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 29614, "currency": "EUR", "tuition_basis": "full_programme"}
    assert fee.evidence.verification_status == "unverified"  # basis not stated
    pid = m.IDENTITY.id
    assert facts[f"intakes.{pid}-sep.start_date"].fact.value["start_date"] == "2027-09-06"
    assert facts[f"intakes.{pid}-sep.application_deadline"].fact.value["application_deadline"] == "2027-02-08"


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "€29,614", "€30,000", "tuition_raw")
