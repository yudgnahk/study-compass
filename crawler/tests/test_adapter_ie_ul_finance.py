from adapters import ie_ul_finance as m
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

FIXTURE = "ie_ul_finance.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Masters of Science in Finance"
    assert facts["name"].evidence.verification_status == "verified"
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 18296, "currency": "EUR", "tuition_basis": "per_year"}  # 18400 - levy
    assert "18400" in fee.evidence.excerpt
    assert fee.evidence.academic_year == "2026"  # a 2026-27 table stays 2026
    assert fee.evidence.verification_status == "unverified"  # the page states no fee basis
    levy = facts["other_fees.student-levy"]
    assert levy.fact.value == {"label": "Student levy", "amount": 104, "currency": "EUR"}
    assert levy.evidence.verification_status == "verified"


def test_levy_is_stored_separately(tmp_path):
    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    crawl_once(data, {m.SOURCE_ID: html_of(FIXTURE)})
    (record,) = read(data, "programmes")
    assert record["tuition_raw"] == 18296
    assert record["other_fees"] == [{"label": "Student levy", "amount": 104, "currency": "EUR"}]


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "€18400", "€19000", "tuition_raw")
