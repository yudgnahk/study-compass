from adapters import it_polimi_deadlines as deadlines
from adapters import it_polimi_fees as fees
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

FEES, DEADLINES = "it_polimi_fees.html", "it_polimi_deadlines.html"


def test_parse_fees_is_a_maximum_band():
    fee = parse(fees, FEES)["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 3943.04, "currency": "EUR", "tuition_basis": "per_year"}
    assert "maximum of" in fee.evidence.excerpt
    assert fee.evidence.academic_year == "2026"  # the 2026/27 band keeps its own year
    assert fee.evidence.verification_status == "verified"  # EUR and "one academic year" are printed


def test_note_says_who_pays_the_maximum():
    note = parse(fees, FEES)["tuition_note"]
    assert note.fact.value.startswith("Maximum band")
    assert "not been awarded a scholarship" in note.evidence.excerpt


def test_parse_deadlines_records_start_but_no_deadline():
    facts = parse(deadlines, DEADLINES)
    pid = deadlines.IDENTITY.id
    assert facts[f"intakes.{pid}-sep.start_date"].fact.value["start_date"] == "2027-09"
    assert facts[f"intakes.{pid}-sep.start_date"].evidence.verification_status == "verified"
    assert not any(k.endswith("application_deadline") for k in facts)


def test_two_sources_merge_into_one_programme(tmp_path):
    data = make_data_dir(tmp_path, [fees.SOURCE_ID, deadlines.SOURCE_ID])
    crawl_once(data, {fees.SOURCE_ID: html_of(FEES), deadlines.SOURCE_ID: html_of(DEADLINES)})
    (record,) = read(data, "programmes")
    assert (record["name"], record["tuition_raw"], record["tuition_status"]) == ("Laurea Magistrale", 3943.04,
                                                                               "verified")
    assert record["tuition_academic_year"] == "2026" and record["tuition_range_min"] is None
    assert record["tuition_note"].startswith("Maximum band")
    assert record["intakes"][0]["start_date"] == "2027-09"


def test_fees_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, fees, FEES, "3,943.04", "4,000.00", "tuition_raw",
                                companions={deadlines: DEADLINES})


def test_deadlines_unchanged_and_changed(tmp_path):
    pid = deadlines.IDENTITY.id
    check_unchanged_and_changed(tmp_path, deadlines, DEADLINES, "September 2027 intake (1st semester) - General",
                                "October 2027 intake (1st semester) - General", f"intakes.{pid}-sep.start_date",
                                companions={fees: FEES})
