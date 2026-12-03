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
    assert fee.fact.value == {"tuition_raw": 9493.92, "currency": "EUR", "tuition_basis": "per_year"}
    assert fee.evidence.academic_year is None  # a 2026-27 fee is never labelled 2027
    assert fee.evidence.verification_status == "unverified"


def test_parse_waiver_gives_programme_name_only():
    facts = parse(waiver, WAIVER)
    assert set(facts) == {"name"}
    assert facts["name"].fact.value == "Advanced Master of Artificial Intelligence"
    assert facts["name"].evidence.verification_status == "verified"


def test_two_sources_merge_into_one_programme(tmp_path):
    data = make_data_dir(tmp_path, [application.SOURCE_ID, waiver.SOURCE_ID])
    crawl_once(data, {application.SOURCE_ID: html_of(APPLICATION), waiver.SOURCE_ID: html_of(WAIVER)})
    (record,) = read(data, "programmes")
    assert record["sources"] == sorted([application.SOURCE_ID, waiver.SOURCE_ID])
    assert (record["name"], record["tuition_raw"], record["tuition_status"]) == (
        "Advanced Master of Artificial Intelligence", 9493.92, "unverified")


def test_application_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, application, APPLICATION, "9.493,92", "9.600,00", "tuition_raw",
                                companions={waiver: WAIVER})


def test_waiver_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, waiver, WAIVER, "Advanced Master of Artificial Intelligence",
                                "Advanced Master of AI", "name", companions={application: APPLICATION})
