from adapters import nz_canterbury_mai as programme
from adapters import nz_canterbury_mai_fees as fees
from harness import check_unchanged_and_changed, parse

PROGRAMME, FEES = "nz_canterbury_mai.html", "nz_canterbury_mai_fees.html"


def test_parse_programme():
    facts = parse(programme, PROGRAMME)
    assert facts["name"].fact.value == "Master of Artificial Intelligence"
    assert facts["duration_months"].fact.value == 18
    assert facts["credits"].fact.value == 180


def test_parse_fees():
    fee = parse(fees, FEES)["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 59400, "currency": "NZD", "tuition_basis": "full_programme"}
    assert fee.evidence.academic_year == "2027"
    assert fee.evidence.verification_status == "unverified"  # bare "$": NZD is assumed


def test_two_sources_merge_into_one_programme(tmp_path):
    from harness import crawl_once, html_of, make_data_dir, read

    data = make_data_dir(tmp_path, [programme.SOURCE_ID, fees.SOURCE_ID])
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), fees.SOURCE_ID: html_of(FEES)})
    (record,) = read(data, "programmes")
    assert record["sources"] == sorted([programme.SOURCE_ID, fees.SOURCE_ID])
    assert (record["name"], record["tuition_raw"], record["duration_months"]) == (
        "Master of Artificial Intelligence", 59400, 18)


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, programme, PROGRAMME, "18 months full-time", "24 months full-time",
                                "duration_months")


def test_fees_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, fees, FEES, "$59,400 (180 points)", "$61,000 (180 points)", "tuition_raw",
                                companions={programme: PROGRAMME})
