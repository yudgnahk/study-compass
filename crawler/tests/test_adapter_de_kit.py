from adapters import de_kit_informatics_int_programme as programme
from adapters import de_kit_tuition_international as tuition
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

PROGRAMME, TUITION = "de_kit_informatics_int_programme.html", "de_kit_tuition_international.html"


def test_parse_programme_gives_only_the_name():
    facts = parse(programme, PROGRAMME)
    assert set(facts) == {"name"}  # deadlines print no year, no duration or ECTS


def test_parse_tuition():
    fee = parse(tuition, TUITION)["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 1500, "currency": "EUR", "tuition_basis": "per_semester"}
    assert fee.evidence.verification_status == "unverified"  # page states no year


def test_two_sources_merge(tmp_path):
    data = make_data_dir(tmp_path, [programme.SOURCE_ID, tuition.SOURCE_ID])
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), tuition.SOURCE_ID: html_of(TUITION)})
    (record,) = read(data, "programmes")
    assert (record["name"], record["tuition_raw"]) == ("Computer Science M.Sc. (INT)", 1500)


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, programme, PROGRAMME, "(INT)",
                                "(INTL)", "name")


def test_tuition_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, tuition, TUITION, "EUR 1,500", "EUR 1,600", "tuition_raw",
                                companions={programme: PROGRAMME})
