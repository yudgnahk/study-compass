from adapters import ie_dcu_msc_computing_programme as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "ie_dcu_msc_computing_programme.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "MSc in Computing"
    assert facts["duration_months"].fact.value == 12  # full-time
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 25000, "currency": "EUR", "tuition_basis": "per_year"}
    assert fee.evidence.verification_status == "unverified"  # fee year not labelled
    deadline = facts[f"intakes.{m.IDENTITY.id}-sep.application_deadline"]
    assert deadline.fact.value["application_deadline"] == "2027-07-01"  # non-EU closing date
    assert "credits" not in facts  # module and practicum credits only


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "€25,000", "€26,000", "tuition_raw")
