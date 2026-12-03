from adapters import be_kuleuven_mai as application
from adapters import be_kuleuven_mai_waiver as waiver
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

APPLICATION, WAIVER = "be_kuleuven_mai.html", "be_kuleuven_mai_waiver.html"


def test_parse_application():
    facts = parse(application, APPLICATION)
    pid = application.IDENTITY.id
    deadline = facts[f"intakes.{pid}-main.application_deadline"]
    assert deadline.fact.value["application_deadline"] == "2027-03-01"
    assert deadline.evidence.verification_status == "verified"
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 9493.92, "currency": "EUR", "tuition_basis": "unknown"}
    assert fee.evidence.academic_year == "2026"  # the 2026-27 fee, captured as its own year
    assert fee.evidence.verification_status == "unverified"  # the page states no basis


def test_parse_waiver_gives_name_and_scholarship_facts():
    facts = parse(waiver, WAIVER)
    assert facts["name"].fact.value == "Advanced Master of Artificial Intelligence"
    assert facts["name"].evidence.verification_status == "verified"
    assert facts["scholarship.eligible_programme_ids"].fact.value == {
        "eligible_programme_ids": [application.IDENTITY.id]}
    assert facts["scholarship.international_eligible"].fact.value == {"international_eligible": True}
    assert "5,613.12" in facts["scholarship.award_period"].fact.value["award_period"]
    assert not any(k.startswith("scholarship.stacking") for k in facts)


def test_two_sources_merge_into_programme_and_scholarship(tmp_path):
    data = make_data_dir(tmp_path, [application.SOURCE_ID, waiver.SOURCE_ID])
    crawl_once(data, {application.SOURCE_ID: html_of(APPLICATION), waiver.SOURCE_ID: html_of(WAIVER)})
    (record,) = read(data, "programmes")
    assert record["sources"] == sorted([application.SOURCE_ID, waiver.SOURCE_ID])
    assert (record["name"], record["tuition_raw"], record["tuition_basis"], record["tuition_status"]) == (
        "Advanced Master of Artificial Intelligence", 9493.92, "unknown", "unverified")
    assert record["tuition_academic_year"] == "2026" and record["academic_year"] == "2027"
    (award,) = read(data, "scholarships")
    assert award["id"] == "be-kuleuven-mai-fee-waiver"
    assert award["eligible_programme_ids"] == [record["id"]]
    assert (award["international_eligible"], award["stacking_allowed"], award["tuition_amount"]) == (True, None, None)
    assert award["award_type"] == "unknown" and award["verification_status"] == "verified"


def test_application_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, application, APPLICATION, "9.493,92", "9.600,00", "tuition_raw",
                                companions={waiver: WAIVER})


def test_waiver_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, waiver, WAIVER, "Advanced Master of Artificial Intelligence",
                                "Advanced Master of AI", "name", companions={application: APPLICATION})
