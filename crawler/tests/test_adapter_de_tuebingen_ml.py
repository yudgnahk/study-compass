from adapters import de_tuebingen_ml_admission as admission
from adapters import de_tuebingen_ml_programme as programme
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

PROGRAMME, ADMISSION = "de_tuebingen_ml_programme.html", "de_tuebingen_ml_admission.html"


def test_parse_programme():
    facts = parse(programme, PROGRAMME)
    assert facts["name"].fact.value == "Machine Learning"
    assert facts["duration_months"].fact.value == 24
    assert "credits" not in facts  # no ECTS total on the page


def test_parse_admission_keeps_semester_fee_out_of_tuition():
    facts = parse(admission, ADMISSION)
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 1500, "currency": "EUR", "tuition_basis": "per_semester"}
    assert fee.evidence.verification_status == "unverified"  # no fee year printed
    assert facts["other_fees.semester-fee-about"].fact.value["amount"] == 200
    deadline = facts[f"intakes.{programme.IDENTITY.id}-winter.application_deadline"]
    assert deadline.fact.value["application_deadline"] == "2027-04-30"


def test_two_sources_merge(tmp_path):
    data = make_data_dir(tmp_path, [programme.SOURCE_ID, admission.SOURCE_ID])
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), admission.SOURCE_ID: html_of(ADMISSION)})
    (record,) = read(data, "programmes")
    assert (record["name"], record["tuition_raw"], record["tuition_basis"]) == ("Machine Learning", 1500, "per_semester")
    assert record["other_fees"][0]["amount"] == 200


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, programme, PROGRAMME, "4 semesters", "3 semesters", "duration_months")


def test_admission_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, admission, ADMISSION, "1500 Euros", "1600 Euros", "tuition_raw",
                                companions={programme: PROGRAMME})
