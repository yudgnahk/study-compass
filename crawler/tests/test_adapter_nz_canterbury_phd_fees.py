from adapters import nz_canterbury_phd_fees as m
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

FIXTURE = "nz_canterbury_phd_fees.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Doctor of Philosophy (PhD)"
    assert facts["credits"].fact.value == 360
    assert "tuition_raw" not in facts
    fee = facts["tuition_range_min"]
    assert fee.fact.value == {"tuition_range_min": 9084, "tuition_range_max": 10940, "currency": "NZD",
                              "tuition_basis": "per_year"}
    assert fee.evidence.academic_year == "2027"
    assert fee.evidence.verification_status == "unverified"  # bare "$": NZD is assumed


def test_range_is_stored_without_tuition_raw(tmp_path):
    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    crawl_once(data, {m.SOURCE_ID: html_of(FIXTURE)})
    (record,) = read(data, "programmes")
    assert record["tuition_raw"] is None
    assert (record["tuition_range_min"], record["tuition_range_max"]) == (9084, 10940)
    assert record["tuition_academic_year"] == "2027"


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "$9,084 - $10,940", "$9,084 - $11,000", "tuition_range_max")
