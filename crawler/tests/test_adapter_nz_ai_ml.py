"""NZ AI/ML sources: Auckland MAI (fee range) and shared fee page, Massey MInfSc, Canterbury SEA scholarship page."""

from adapters import nz_auckland_mai_programme as mai
from adapters import nz_auckland_pg_international_fees as pg_fees
from adapters import nz_canterbury_business_from_vietnam as vietnam
from adapters import nz_canterbury_intl_equity_scholarships as equity
from adapters import nz_canterbury_sea_high_achievers_regs as sea_regs
from adapters import nz_massey_minfsc_programme as minfsc
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

MAI, PG_FEES = "nz_auckland_mai_programme.html", "nz_auckland_pg_international_fees.html"
MINFSC, EQUITY = "nz_massey_minfsc_programme.html", "nz_canterbury_intl_equity_scholarships.html"
PID = mai.IDENTITY.id


def test_mai_fee_is_a_range_and_dates_are_per_intake():
    facts = parse(mai, MAI)
    fee = facts["tuition_range_min"]
    assert fee.fact.value == {"tuition_range_min": 57292, "tuition_range_max": 57293, "currency": "NZD",
                              "tuition_basis": "per_year"}
    assert "tuition_raw" not in facts and fee.evidence.verification_status == "verified"
    assert facts[f"intakes.{PID}-sem1.start_date"].fact.value["start_date"] == "2027-03-01"
    assert facts[f"intakes.{PID}-sem1.application_deadline"].fact.value["application_deadline"] == "2026-12-08"
    assert "duration_months" not in facts and "credits" not in facts  # "Varies" and "120 or 180" are not one value


def test_shared_fee_page_gives_no_mai_estimate_only_a_note_and_the_services_fee():
    facts = parse(pg_fees, PG_FEES)
    assert not {"tuition_raw", "tuition_range_min"} & facts.keys()
    assert "no annual fee estimate" in facts["tuition_note"].fact.value
    fee = facts["other_fees.student-services-fee-120-points-full-time"].fact.value
    assert (fee["amount"], fee["currency"]) == (1158, "NZD")


def test_minfsc_fee_is_for_120_credits_and_stays_unverified():
    facts = parse(minfsc, MINFSC)
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 47490, "currency": "NZD", "tuition_basis": "per_credits",
                              "tuition_basis_credits": 120}
    assert fee.evidence.academic_year == "2027" and fee.evidence.verification_status == "unverified"  # bare "$"
    assert (facts["duration_months"].fact.value, facts["credits"].fact.value) == (18, 180)
    assert facts["other_fees.student-services-fee-on-campus-120-credits-full-time"].fact.value["amount"] == 1236


def test_equity_page_feeds_the_existing_sea_scholarship_with_its_postgraduate_value():
    assert equity.SCHOLARSHIP is vietnam.SEA
    fact = parse(equity, EQUITY)["scholarship.tuition_amount"]
    assert fact.fact.value == {"tuition_amount": 20000, "currency": "NZD", "amount_levels": ["master"]}
    assert fact.evidence.verification_status == "unverified"  # bare "$"


def test_auckland_sources_merge_into_one_programme(tmp_path):
    data = make_data_dir(tmp_path, [mai.SOURCE_ID, pg_fees.SOURCE_ID])
    crawl_once(data, {mai.SOURCE_ID: html_of(MAI), pg_fees.SOURCE_ID: html_of(PG_FEES)})
    (record,) = read(data, "programmes")
    assert (record["tuition_range_min"], record["tuition_range_max"], record["tuition_raw"]) == (57292, 57293, None)
    assert record["tuition_academic_year"] == "2027" and "interfaculty" in record["tuition_note"]
    assert record["other_fees"][0]["amount"] == 1158


def test_equity_source_joins_the_sea_regulations_record(tmp_path):
    regs = "nz_canterbury_sea_high_achievers_regs.txt"
    data = make_data_dir(tmp_path, [equity.SOURCE_ID, sea_regs.SOURCE_ID])
    crawl_once(data, {equity.SOURCE_ID: html_of(EQUITY), sea_regs.SOURCE_ID: html_of(regs)})
    (award,) = read(data, "scholarships")
    assert award["id"] == "nz-canterbury-sea-high-achievers" and award["tuition_amount"] == 20000
    assert award["source_ids"] == sorted([equity.SOURCE_ID, sea_regs.SOURCE_ID])


def test_mai_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, mai, MAI, "$57,293", "$57,500", "tuition_range_max",
                                companions={pg_fees: PG_FEES})


def test_mai_deadline_change_is_a_deadline_event(tmp_path):
    data = make_data_dir(tmp_path, [mai.SOURCE_ID])
    html = html_of(MAI)
    crawl_once(data, {mai.SOURCE_ID: html})
    crawl_once(data, {mai.SOURCE_ID: html.replace("8 December 2026", "15 December 2026")})
    event = next(e for e in read(data, "changes") if e["event_type"] == "deadline_changed")
    assert (event["old_value"], event["new_value"]) == ("2026-12-08", "2026-12-15")


def test_pg_fees_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, pg_fees, PG_FEES, "$1,158.00", "$1,200.00", "other_fees",
                                companions={mai: MAI})


def test_minfsc_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, minfsc, MINFSC, "$47,490", "$48,000", "tuition_raw")


def test_equity_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, equity, EQUITY, "$20,000", "$22,000", "tuition_amount")
