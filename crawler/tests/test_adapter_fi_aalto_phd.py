from adapters import fi_aalto_phd as m
from harness import NOW, FakeFetcher, check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read
from main import run

FIXTURE = "fi_aalto_phd.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Aalto Doctoral Programme in Science (SCI)"
    assert facts[f"intakes.{m.IDENTITY.id}-rolling.status"].fact.value["status"] == "rolling"
    zero = facts["tuition_raw"]
    assert zero.fact.value == {"tuition_raw": 0, "currency": None, "tuition_basis": None}
    assert "free of tuition fees" in zero.evidence.excerpt
    assert zero.evidence.verification_status == "verified"
    assert facts["name"].evidence.verification_status == "unverified"


def test_confirmed_zero_reaches_the_record(tmp_path):
    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    crawl_once(data, {m.SOURCE_ID: html_of(FIXTURE)})
    (record,) = read(data, "programmes")
    assert (record["tuition_raw"], record["tuition_status"], record["tuition_academic_year"]) == (0, "verified", None)


def test_free_tuition_must_be_stated(tmp_path):
    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    page = html_of(FIXTURE).replace("free of tuition fees", "subject to fees")
    code, report = run(data, fetcher=FakeFetcher({m.SOURCE_ID: page}), now=NOW)
    assert code == 0 and any("rejected" in line for line in report)
    assert read(data, "programmes") == []


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "Programme in Science (SCI)",
                                "Programme in Natural Science (SCI)", "name")
