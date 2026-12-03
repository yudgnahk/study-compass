from adapters import nz_auckland_mds as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "nz_auckland_mds.html"
PID = m.IDENTITY.id


def test_parse():
    facts = parse(m, FIXTURE)
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 58258, "currency": "NZD", "tuition_basis": "per_year"}
    assert tuition.evidence.verification_status == "verified"
    assert facts[f"intakes.{PID}-sem1.start_date"].fact.value["start_date"] == "2027-03-01"
    assert facts[f"intakes.{PID}-sem1.application_deadline"].fact.value["application_deadline"] == "2026-12-08"
    assert facts[f"intakes.{PID}-sem2.application_deadline"].fact.value["application_deadline"] == "2027-07-04"
    assert "duration_months" not in facts and "credits" not in facts  # "Varies" / "180 or 240" are not one value


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "58,258", "61,000", "tuition_raw")


def test_deadline_change_is_a_deadline_event(tmp_path):
    from harness import crawl_once, html_of, make_data_dir, read

    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    html = html_of(FIXTURE)
    crawl_once(data, {m.SOURCE_ID: html})
    crawl_once(data, {m.SOURCE_ID: html.replace("8 December 2026", "15 December 2026")})
    event = next(e for e in read(data, "changes") if e["event_type"] == "deadline_changed")
    assert (event["old_value"], event["new_value"]) == ("2026-12-08", "2026-12-15")
