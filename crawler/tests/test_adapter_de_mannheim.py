from adapters import de_mannheim_mmds as programme
from adapters import de_mannheim_tuition as tuition
from harness import check_unchanged_and_changed, parse

PROGRAMME, TUITION = "de_mannheim_mmds.html", "de_mannheim_tuition.html"


def test_parse_programme():
    facts = parse(programme, PROGRAMME)
    assert facts["name"].fact.value == "Mannheim Master in Data Science"
    assert facts["duration_months"].fact.value == 24
    assert facts["credits"].fact.value == 120
    assert {f.evidence.verification_status for f in facts.values()} == {"unverified"}  # page states no year


def test_parse_tuition():
    fee = parse(tuition, TUITION)["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 1500, "currency": "EUR", "tuition_basis": "per_semester"}
    assert fee.evidence.verification_status == "unverified"


def test_two_sources_merge_into_one_programme(tmp_path):
    from harness import crawl_once, html_of, make_data_dir, read

    data = make_data_dir(tmp_path, [programme.SOURCE_ID, tuition.SOURCE_ID])
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), tuition.SOURCE_ID: html_of(TUITION)})
    (record,) = read(data, "programmes")
    assert record["sources"] == sorted([programme.SOURCE_ID, tuition.SOURCE_ID])
    assert (record["name"], record["tuition_raw"], record["duration_months"]) == (
        "Mannheim Master in Data Science", 1500, 24)


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, programme, PROGRAMME, "4 semesters (2 years)", "3 semesters (1.5 years)",
                                "duration_months")


def test_tuition_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, tuition, TUITION, "1,500 euros", "1,600 euros", "tuition_raw",
                                companions={programme: PROGRAMME})
