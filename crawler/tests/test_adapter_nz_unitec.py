from adapters import nz_unitec_international_fees as fees
from adapters import nz_unitec_international_study_grant as grant
from adapters import nz_unitec_mab as programme
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

PROGRAMME, FEES, GRANT = "nz_unitec_mab.html", "nz_unitec_international_fees.html", "nz_unitec_international_study_grant.html"


def test_parse_programme_and_credit_band_note():
    facts = parse(programme, PROGRAMME)
    assert facts["name"].fact.value == "Master of Applied Business"
    assert (facts["duration_months"].fact.value, facts["credits"].fact.value) == (18, 180)
    assert "120 credits" in facts["tuition_note"].evidence.excerpt
    assert "tuition_raw" not in facts


def test_fee_is_a_per_120_credits_amount_never_scaled_by_the_crawler():
    fee = parse(fees, FEES)["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 31327.2, "currency": "NZD", "tuition_basis": "per_credits",
                              "tuition_basis_credits": 120}
    assert fee.evidence.academic_year == "2027"
    assert fee.evidence.verification_status == "unverified"


def test_parse_grant_is_tuition_reduction_with_explicit_stacking():
    facts = parse(grant, GRANT)
    amount = facts["scholarship.tuition_amount"].fact.value
    assert (amount["tuition_amount"], amount["award_type"], amount["eligible_programme_ids"]) == (
        3000, "tuition_fixed", [programme.IDENTITY.id])
    assert "stipend_amount" not in amount
    assert facts["scholarship.international_eligible"].fact.value["international_eligible"] is True
    assert facts["scholarship.stacking_allowed"].fact.value["stacking_allowed"] is False
    assert facts["scholarship.tuition_amount"].evidence.verification_status == "unverified"  # bare "$"


def test_sources_merge_and_grant_is_recorded(tmp_path):
    data = make_data_dir(tmp_path, [programme.SOURCE_ID, fees.SOURCE_ID, grant.SOURCE_ID])
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), fees.SOURCE_ID: html_of(FEES),
                      grant.SOURCE_ID: html_of(GRANT)})
    (record,) = read(data, "programmes")
    assert (record["tuition_raw"], record["tuition_basis"], record["tuition_basis_credits"], record["credits"]) == (
        31327.2, "per_credits", 120, 180)
    assert record["tuition_status"] == "unverified"  # basis comes from the programme page, "$" is bare
    assert "120 credits" in record["tuition_note"]
    (scholarship,) = read(data, "scholarships")
    assert scholarship["tuition_amount"] == 3000 and scholarship["stipend_amount"] is None
    assert [(d["date"], d["intake"].split(" (")[0], d["precision"]) for d in scholarship["deadlines"]] == [
        ("2026-11-18", "Semester 1 2027", "day"), ("2027-04-26", "Semester 2 2027", "day"),
        ("2027-08-06", "Semester 2B 2027", "day")]
    assert "Master of Applied Business" in scholarship["deadlines"][2]["intake"]


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, programme, PROGRAMME, "Full-time for 18 months", "Full-time for 24 months",
                                "duration_months")


def test_fees_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, fees, FEES, "<p>31327.20</p>\n<p>Postgraduate", "<p>32000.00</p>\n<p>Postgraduate",
                                "tuition_raw", companions={programme: PROGRAMME})


def test_grant_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, grant, GRANT, "$3,000", "$3,500", "tuition_amount",
                                companions={programme: PROGRAMME})


def test_grant_deadline_change_is_a_deadline_event(tmp_path):
    check_unchanged_and_changed(tmp_path, grant, GRANT, "26 April 2027", "30 April 2027", "deadlines",
                                companions={programme: PROGRAMME})
