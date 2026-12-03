from adapters import ie_ucc_business_analytics as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "ie_ucc_business_analytics.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Business Analytics MSc"
    assert facts["duration_months"].fact.value == 12
    assert facts["credits"].fact.value == 90
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 23314, "currency": "EUR", "tuition_basis": "full_programme"}
    assert tuition.evidence.verification_status == "unverified"  # fee year and basis are not on the page
    pid = m.IDENTITY.id
    assert facts[f"intakes.{pid}-sep.start_date"].fact.value["start_date"] == "2027-09-06"
    assert facts[f"intakes.{pid}-sep.status"].fact.value["status"] == "rolling"
    assert not any(k.endswith("application_deadline") for k in facts)  # "15 June" has no year: not invented


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "23,314", "24,000", "tuition_raw")
