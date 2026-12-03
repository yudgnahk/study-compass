from adapters import de_mannheim_deadlines as m
from adapters import de_mannheim_mmds as programme
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

FIXTURE, PROGRAMME = "de_mannheim_deadlines.html", "de_mannheim_mmds.html"


def test_parse():
    facts = parse(m, FIXTURE)
    pid = m.IDENTITY.id
    assert facts[f"intakes.{pid}-fall.application_deadline"].fact.value["application_deadline"] == "2027-05-15"
    assert facts[f"intakes.{pid}-spring.application_deadline"].fact.value["application_deadline"] == "2026-11-15"
    assert {f.evidence.verification_status for f in facts.values()} == {"unverified"}  # row carries no year


def test_merges_into_existing_programme(tmp_path):
    data = make_data_dir(tmp_path, [programme.SOURCE_ID, m.SOURCE_ID])
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), m.SOURCE_ID: html_of(FIXTURE)})
    (record,) = read(data, "programmes")
    assert record["duration_months"] == 24
    assert sorted(i["id"] for i in record["intakes"]) == [f"{m.IDENTITY.id}-fall", f"{m.IDENTITY.id}-spring"]


def test_unchanged_and_changed(tmp_path):
    pid = m.IDENTITY.id
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "Data Science (taught in English)</p>\n<p>1 April – 15 May",
                                "Data Science (taught in English)</p>\n<p>1 April – 31 May",
                                f"intakes.{pid}-fall.application_deadline")
