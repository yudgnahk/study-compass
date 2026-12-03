import pytest

from adapters import nz_vuw_international_fees as fees
from adapters import nz_vuw_mai_programme as mai
from adapters import nz_vuw_mcom_programme as mcom
from adapters import nz_vuw_mgb_programme as mgb
from adapters import nz_vuw_pg_international_scholarship as sch
from extract import extract_source
from facts import ExtractionError
from harness import NOW, check_unchanged_and_changed, page_of, parse

MCOM, MGB, MAI = "nz_vuw_mcom_programme.html", "nz_vuw_mgb_programme.html", "nz_vuw_mai_programme.html"
FEES, SCH = "nz_vuw_international_fees.html", "nz_vuw_pg_international_scholarship.html"


def test_mcom_programme_uses_the_international_dates_block():
    facts = parse(mcom, MCOM)
    assert facts["name"].fact.value == "Master of Commerce"
    assert facts["duration_months"].fact.value == 18
    assert facts["credits"].fact.value == 180
    assert "tuition_raw" not in facts  # the page's domestic fee is never international tuition
    t1, t2 = "intakes.nz-vuw-master-commerce-2027-t1.", "intakes.nz-vuw-master-commerce-2027-t2."
    assert facts[t1 + "application_deadline"].fact.value["application_deadline"] == "2026-12-07"
    assert facts[t2 + "application_deadline"].fact.value["application_deadline"] == "2027-05-04"
    assert facts[t1 + "start_date"].fact.value["start_date"] == "2027-02-22"


@pytest.mark.parametrize("module,fixture,months", [(mgb, MGB, 12), (mai, MAI, 12)])
def test_programmes_closed_to_international_applicants(module, fixture, months):
    facts = parse(module, fixture)
    assert facts["duration_months"].fact.value == months
    assert facts["credits"].fact.value == 180
    assert "not available" in facts["tuition_note"].fact.value
    assert not [e for e in facts.values() if e.fact.field == "intake"]


def test_fees_per_credits_estimate_from_2027_table():
    tuition = parse(fees, FEES)["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 41118.0, "currency": "NZD", "tuition_basis": "per_credits",
                                  "tuition_basis_credits": 120}
    assert tuition.evidence.verification_status == "unverified"  # bare "$"
    assert tuition.evidence.academic_year == "2027"


def test_fees_reject_when_2027_table_missing():
    page = page_of(fees, FEES)
    broken = type(page)(page.source_id, page.url, tuple(l.replace("for 2027", "for 2028") for l in page.lines))
    with pytest.raises(ExtractionError):
        extract_source(fees, broken, NOW)


def test_mcom_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, mcom, MCOM, "180", "120", "credits")


def test_fees_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, fees, FEES, "41,118.00", "42,000.00", "tuition_raw",
                                companions={mcom: MCOM})


def test_scholarship_fixed_credit_with_master_scope():
    facts = parse(sch, SCH)
    assert facts["scholarship.tuition_amount"].fact.value == {"tuition_amount": 10000.0, "currency": "NZD", "award_type": "tuition_fixed"}
    assert facts["scholarship.tuition_amount"].evidence.verification_status == "verified"
    assert facts["scholarship.international_eligible"].fact.value["international_eligible"] is True
    scope = facts["scholarship.scope_university"].fact.value
    assert scope == {"scope_university": "nz-vuw", "scope_levels": ["master"], "scope_all_programmes": True}


def test_scholarship_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, sch, SCH, "NZ$10,000.", "NZ$12,000.", "tuition_amount")
