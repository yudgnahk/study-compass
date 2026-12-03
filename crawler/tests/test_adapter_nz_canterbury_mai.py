from adapters import nz_canterbury_mai as programme
from adapters import nz_canterbury_mai_fees as fees
from harness import check_unchanged_and_changed, html_of, parse

PROGRAMME, FEES = "nz_canterbury_mai.html", "nz_canterbury_mai_fees.html"


def all_programmes():
    from adapters import (nz_canterbury_applied_finance_economics, nz_canterbury_business_management,
                          nz_canterbury_commerce, nz_canterbury_financial_analysis, nz_canterbury_marketing)

    others = (nz_canterbury_applied_finance_economics, nz_canterbury_business_management, nz_canterbury_commerce,
              nz_canterbury_financial_analysis, nz_canterbury_marketing)
    return {programme: PROGRAMME, **{m: f"{m.__name__.split('.')[-1]}.html" for m in others}}


def fee_evidence(programme_id):
    from datetime import UTC, datetime

    from extract import extract_source
    from harness import REGISTRY
    from page import to_page

    page = to_page(fees.SOURCE_ID, REGISTRY[fees.SOURCE_ID]["url"], html_of(FEES))
    out = extract_source(fees, page, datetime(2026, 12, 3, tzinfo=UTC))
    assert out.errors == {}
    return out.programmes[programme_id]


def test_parse_programme():
    facts = parse(programme, PROGRAMME)
    assert facts["name"].fact.value == "Master of Artificial Intelligence"
    assert facts["duration_months"].fact.value == 18
    assert facts["credits"].fact.value == 180


def test_parse_fees():
    fee = next(e for e in fee_evidence(programme.IDENTITY.id) if e.evidence.field_path == "tuition_raw")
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
                                companions=all_programmes())


def test_fee_page_yields_each_programme_its_own_row():
    from adapters import (nz_canterbury_applied_finance_economics, nz_canterbury_business_management,
                          nz_canterbury_commerce, nz_canterbury_financial_analysis, nz_canterbury_marketing)

    expected = {programme.IDENTITY.id: 59400, nz_canterbury_business_management.IDENTITY.id: 59000,
                nz_canterbury_marketing.IDENTITY.id: 59100, nz_canterbury_applied_finance_economics.IDENTITY.id: 59200,
                nz_canterbury_commerce.IDENTITY.id: 59300, nz_canterbury_financial_analysis.IDENTITY.id: 59500}
    got = {pid: fee_evidence(pid)[0].fact.value["tuition_raw"] for pid in expected}
    assert got == expected
