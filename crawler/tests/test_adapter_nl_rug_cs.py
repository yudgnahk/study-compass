from adapters import nl_rug_cs as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "nl_rug_cs.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "MSc in Computing Science"
    assert facts["duration_months"].fact.value == 24
    assert facts["credits"].fact.value == 120
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 24900, "currency": "EUR", "tuition_basis": "per_year"}
    assert tuition.evidence.academic_year == "2027"
    assert tuition.evidence.verification_status == "unverified"  # the table never says "per year"
    pid = m.IDENTITY.id
    assert facts[f"intakes.{pid}-sep.application_deadline"].fact.value["application_deadline"] == "2027-05-01"
    assert facts[f"intakes.{pid}-sep.start_date"].fact.value["start_date"] == "2027-09-01"


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "€ 24900", "€ 26000", "tuition_raw")
