import pytest

from adapters import nz_waikato_intl_tuition_fees as fees
from adapters import nz_waikato_maf_programme as maf
from adapters import nz_waikato_mbm_programme as mbm
from adapters import nz_waikato_mbus_programme as mbus
from adapters import nz_waikato_mdigibus_programme as mdigibus
from adapters import nz_waikato_mmgt_programme as mmgt
from adapters import nz_waikato_vcies_sea_scholarship as sea
from extract import extract_source
from facts import ExtractionError
from harness import (NOW, REGISTRY, check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read)
from page import to_page

FEES = "nz_waikato_intl_tuition_fees.html"
COMPANIONS = {maf: "nz_waikato_maf_programme.html", mbm: "nz_waikato_mbm_programme.html",
              mbus: "nz_waikato_mbus_programme.html", mdigibus: "nz_waikato_mdigibus_programme.html",
              mmgt: "nz_waikato_mmgt_programme.html"}


def facts_of(module, fixture):
    page = to_page(module.SOURCE_ID, REGISTRY[module.SOURCE_ID]["url"], html_of(fixture))
    return {pid: {e.evidence.field_path: e for e in evs} for pid, evs in extract_source(module, page, NOW).programmes.items()}


def test_fee_table_feeds_six_programmes():
    rows = facts_of(fees, FEES)
    single = {"applied-finance", "business-management", "management-marketing", "management-fintech"}
    for slug in single:
        fee = rows[f"nz-waikato-master-{slug}-2027"]["tuition_raw"]
        assert fee.fact.value == {"tuition_raw": 62748, "currency": "NZD", "tuition_basis": "full_programme"}
        assert fee.fact.academic_year == "2027" and fee.evidence.verification_status == "unverified"  # bare "$"
    digital = rows["nz-waikato-master-digital-business-2027"]["tuition_range_min"].fact.value
    business = rows["nz-waikato-master-business-2027"]["tuition_range_min"].fact.value
    assert (digital["tuition_range_min"], digital["tuition_range_max"]) == (41832, 62748)
    assert (business["tuition_range_min"], business["tuition_range_max"]) == (43239, 64859)
    assert "tuition_raw" not in rows["nz-waikato-master-business-2027"]


def test_fee_table_rejects_changed_columns():
    html = html_of(FEES).replace("<p>2027 Estimated Fees</p>", "<p>2028 Estimated Fees</p>")
    page = to_page(fees.SOURCE_ID, "https://example.test", html)
    with pytest.raises(ExtractionError, match="fee table columns changed"):
        extract_source(fees, page, NOW)


def test_programme_pages():
    got = parse(maf, COMPANIONS[maf])
    assert (got["name"].fact.value, got["duration_months"].fact.value, got["credits"].fact.value) == (
        "Master of Applied Finance", 12, 180)
    assert (parse(mbm, COMPANIONS[mbm])["credits"].fact.value) == 180
    assert set(parse(mbus, COMPANIONS[mbus])) == {"name"}  # 120 or 180 points: no single duration or points
    assert parse(mdigibus, COMPANIONS[mdigibus])["duration_months"].fact.value == 12


def test_management_page_yields_two_programmes():
    rows = facts_of(mmgt, COMPANIONS[mmgt])
    names = {pid: r["name"].fact.value for pid, r in rows.items()}
    assert names == {"nz-waikato-master-management-marketing-2027": "Master of Management in Marketing",
                     "nz-waikato-master-management-fintech-2027":
                         "Master of Management in Finance and Technology (FinTech)"}
    fintech = rows["nz-waikato-master-management-fintech-2027"]
    (key,) = [k for k in fintech if k.startswith("intakes.")]
    assert fintech[key].fact.value["start_date"] == "2027-07"  # month precision, the page gives no day
    assert not [k for k in rows["nz-waikato-master-management-marketing-2027"] if k.startswith("intakes.")]


def test_web_page_keeps_the_all_levels_cap_as_text_and_counts_nothing(tmp_path):
    data = make_data_dir(tmp_path, [sea.SOURCE_ID])
    crawl_once(data, {sea.SOURCE_ID: html_of("nz_waikato_vcies_sea_scholarship.html")})
    (award,) = read(data, "scholarships")
    assert (award["tuition_amount"], award["stipend_amount"], award["amount_is_cap"]) == (None, None, False)
    assert award["international_eligible"] is None and award["eligible_nationalities"] is None
    assert award["stacking_allowed"] is None and award["eligible_programme_ids"] == []
    assert award["deadlines"] == [] and "Up to NZD$15,000" in award["eligibility_text"]


def test_programmes_merge_across_sources(tmp_path):
    mods = [fees, *COMPANIONS]
    data = make_data_dir(tmp_path, [m.SOURCE_ID for m in mods])
    crawl_once(data, {fees.SOURCE_ID: html_of(FEES), **{m.SOURCE_ID: html_of(f) for m, f in COMPANIONS.items()}})
    records = {p["id"]: p for p in read(data, "programmes")}
    assert len(records) == 6
    assert records["nz-waikato-master-applied-finance-2027"]["tuition_raw"] == 62748
    assert records["nz-waikato-master-business-2027"]["tuition_range_max"] == 64859


def test_fee_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, fees, FEES, "$64,859", "$66,000", "tuition_range_max", companions=COMPANIONS)


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, maf, COMPANIONS[maf], "180 points, 12 months", "180 points, 15 months",
                                "duration_months")


def test_scholarship_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, sea, "nz_waikato_vcies_sea_scholarship.html", "NZD$15,000", "NZD$12,000",
                                "eligibility_text")
