from adapters import nz_otago_business_intl_fees as fees
from adapters import nz_otago_global_masters_scholarship as award
from adapters import nz_otago_mbus_programme as programme
from extract import extract_source
from harness import NOW, REGISTRY, check_unchanged_and_changed, html_of, parse
from page import to_page

PROGRAMME, FEES, AWARD = "nz_otago_mbus_programme.html", "nz_otago_business_intl_fees.html", "nz_otago_global_masters_scholarship.html"
EXPECTED_FEES = {"accounting-finance": 64785, "business-analytics": 68145, "finance": 64785,
                 "international-business": 64785, "leadership-management": 64785, "marketing": 64785}


def rows(module, fixture):
    page = to_page(module.SOURCE_ID, REGISTRY[module.SOURCE_ID]["url"], html_of(fixture))
    out = extract_source(module, page, NOW)
    assert out.errors == {}
    return {pid: {e.evidence.field_path: e for e in facts} for pid, facts in out.programmes.items()}


def test_programme_rows_one_per_subject():
    got = rows(programme, PROGRAMME)
    assert set(got) == {f"nz-otago-master-mbus-{slug}-2027" for slug in EXPECTED_FEES}
    finance = got["nz-otago-master-mbus-finance-2027"]
    assert finance["name"].fact.value == "Master of Business (MBus) in Finance"
    assert finance["duration_months"].fact.value == 12
    assert "tuition_raw" not in finance  # the programme page only shows the 64,785-68,145 range


def test_fee_rows_per_subject_with_analytics_higher():
    got = rows(fees, FEES)
    for slug, amount in EXPECTED_FEES.items():
        facts = got[f"nz-otago-master-mbus-{slug}-2027"]
        assert facts["tuition_raw"].fact.value == {"tuition_raw": amount, "currency": "NZD", "tuition_basis": "per_year"}
        assert facts["credits"].fact.value == 180
    assert got["nz-otago-master-mbus-finance-2027"]["tuition_raw"].evidence.verification_status == "unverified"


def test_scholarship():
    facts = parse(award, AWARD)
    value = facts["scholarship.tuition_amount"].fact.value
    assert value["tuition_amount"] == 15000 and value["amount_is_cap"] and value["amount_levels"] == ["master"]
    nationals = facts["scholarship.international_eligible"].fact.value["eligible_nationalities"]
    assert "VN" in nationals and len(nationals) == 13
    assert len(facts["scholarship.eligible_programme_ids"].fact.value["eligible_programme_ids"]) == 6
    assert "scholarship.scope_university" not in facts  # the page lists degrees, not the whole university


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, fees, FEES, "$68,145", "$69,000", "tuition_raw",
                                companions={programme: PROGRAMME})


def test_scholarship_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, award, AWARD, "will be $15,000,", "will be $16,000,", "tuition_amount",
                                companions={programme: PROGRAMME})
