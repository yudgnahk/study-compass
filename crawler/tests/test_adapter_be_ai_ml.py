"""Belgian AI/ML sources: VUB, Antwerp, UCLouvain, KU Leuven (fees stated as fixed part plus per credit, never summed)."""

from adapters import be_kuleuven_inspiring_outstanding as kul
from adapters import be_uantwerp_high_potential as hpi
from adapters import be_uantwerp_master_mind as mind
from adapters import be_uantwerp_tuition as antwerp
from adapters import be_uclouvain_epl_excellence as epl
from adapters import be_uclouvain_sinf2m_programme as sinf2m
from adapters import be_uclouvain_tuition as ucl
from adapters import be_vub_tuition as vub
from extract import run_adapter
from harness import NOW, check_unchanged_and_changed, crawl_once, html_of, make_data_dir, page_of, parse, read
from page import to_page

VUB, ANTWERP, MIND, HPI = "be_vub_tuition.txt", "be_uantwerp_tuition.html", "be_uantwerp_master_mind.html", \
    "be_uantwerp_high_potential.html"
SINF2M = "be_uclouvain_sinf2m_programme.html"
UCL, EPL, KUL = "be_uclouvain_tuition.html", "be_uclouvain_epl_excellence.html", \
    "be_kuleuven_inspiring_outstanding.html"


def attrs(facts):
    merged = {}
    for item in (i for i in facts.values() if i.fact.field == "scholarship"):
        merged.update({k: v for k, v in item.fact.value.items() if k != "deadlines"})
    return merged


def test_vub_fee_is_the_stated_60_ects_total_with_components_in_the_note():
    facts = parse(vub, VUB)
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 6300, "currency": "EUR", "tuition_basis": "per_credits",
                              "tuition_basis_credits": 60}
    assert fee.evidence.academic_year == "2027" and fee.evidence.verification_status == "verified"
    assert facts["name"].fact.value == "MSc in Applied Sciences and Engineering: Computer Science"
    note = facts["tuition_note"].fact.value
    assert "EUR 1,500 fixed + EUR 80 per ECTS" in note and "ICP lists Vietnam" in note


def test_antwerp_fee_and_name_from_the_master_mind_list():
    fee = parse(antwerp, ANTWERP)["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 7800, "currency": "EUR", "tuition_basis": "per_credits",
                              "tuition_basis_credits": 60}
    assert fee.evidence.academic_year == "2027"
    facts = parse(mind, MIND)
    assert facts["name"].fact.value == "Data Science and Artificial Intelligence"
    assert facts["scholarship.eligible_programme_ids"].fact.value == {"eligible_programme_ids": [antwerp.IDENTITY.id]}


def test_master_mind_is_a_grant_plus_eea_rate_with_explicit_eligibility():
    got = attrs(parse(mind, MIND))
    assert (got["stipend_amount"], got["currency"], got["award_type"], got["amount_levels"]) == (
        5375, "EUR", "mixed", ["master"])
    assert "Russian" in got["eligibility_text"] and got["international_eligible"] is True
    assert "Erasmus Mundus" in got["stacking_rules"] and "stacking_allowed" not in got
    assert parse(mind, MIND)["scholarship.deadlines.2027-02-01"].fact.value["deadlines"][0]["precision"] == "day"


def test_high_potential_incentive_keeps_the_reduced_fee_as_text_and_links_no_programme():
    got = attrs(parse(hpi, HPI))
    assert "EUR 4,300" in got["award_period"] and "tuition_amount" not in got
    assert "eligible_programme_ids" not in got and got["international_eligible"] is True


def test_uclouvain_takes_no_tuition_because_the_page_states_none_for_non_eu_students():
    facts = parse(ucl, UCL)
    assert not any(k.startswith("tuition_raw") for k in facts)  # 1,194 is the EU fee, never the non-EU tuition
    fee = facts["other_fees.additional-contribution-for-non-eu-students"].fact.value
    assert fee == {"label": "Additional contribution for non-EU students", "amount": 4175, "currency": "EUR"}
    note = facts["tuition_note"].fact.value
    assert "unless exempt" in note and "1,194.00" in note and "4,175" in note


def test_uclouvain_programme_page_names_the_record(tmp_path):
    facts = parse(sinf2m, SINF2M)
    assert facts["name"].fact.value == "Master [120] in Computer Science"
    assert (facts["credits"].fact.value, facts["duration_months"].fact.value) == (120, 24)
    data = make_data_dir(tmp_path, [sinf2m.SOURCE_ID, ucl.SOURCE_ID])
    crawl_once(data, {sinf2m.SOURCE_ID: html_of(SINF2M), ucl.SOURCE_ID: html_of(UCL)})
    (record,) = read(data, "programmes")
    assert record["tuition_raw"] is None and record["other_fees"][0]["amount"] == 4175


def test_epl_scholarship_is_a_full_waiver_with_a_gpa_condition_and_no_invented_dates():
    facts = parse(epl, EPL)
    got = attrs(facts)
    assert got["award_type"] == "tuition_waiver" and "13/20" in got["renewal_conditions"]
    assert got["international_eligible"] is True and "eligible_programme_ids" not in got
    assert not any(k.startswith("scholarship.deadlines") for k in facts)  # 31 March / 31 May carry no year


def test_kuleuven_scholarship_amount_deadline_and_stacking():
    facts = parse(kul, KUL)
    got = attrs(facts)
    assert (got["tuition_amount"], got["currency"], got["award_type"]) == (13200, "EUR", "tuition_waiver")
    assert "full scholarship" in got["stacking_rules"] and "stacking_allowed" not in got
    assert facts["scholarship.deadlines.2027-01-15"].fact.value["deadlines"][0]["date"] == "2027-01-15"


def test_antwerp_sources_merge_into_one_programme_and_scholarships(tmp_path):
    data = make_data_dir(tmp_path, [antwerp.SOURCE_ID, mind.SOURCE_ID, hpi.SOURCE_ID])
    crawl_once(data, {antwerp.SOURCE_ID: html_of(ANTWERP), mind.SOURCE_ID: html_of(MIND),
                      hpi.SOURCE_ID: html_of(HPI)})
    (record,) = read(data, "programmes")
    assert record["name"] == "Data Science and Artificial Intelligence"
    assert (record["tuition_raw"], record["tuition_basis_credits"], record["tuition_status"]) == (7800, 60, "verified")
    ids = {s["id"]: s for s in read(data, "scholarships")}
    assert set(ids) == {"be-uantwerp-master-mind", "be-uantwerp-high-potential-incentive"}
    assert ids["be-uantwerp-master-mind"]["eligible_programme_ids"] == [record["id"]]


def test_vub_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, vub, VUB, "€ 6300", "€ 6400", "tuition_raw")


def test_antwerp_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, antwerp, ANTWERP, "7800 euro for 60", "8000 euro for 60", "tuition_raw",
                                companions={mind: MIND})


def test_master_mind_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, mind, MIND, "€5375", "€5500", "stipend_amount",
                                companions={antwerp: ANTWERP})


def test_high_potential_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, hpi, HPI, "4300", "4400", "award_period")


def test_kuleuven_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, kul, KUL, "13,200", "14,000", "tuition_amount")


def test_epl_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, epl, EPL, "(two years)", "(three years)", "award_period")


def test_uclouvain_contribution_change_is_detected(tmp_path):
    check_unchanged_and_changed(tmp_path, ucl, UCL, "€4,175", "€4,300", "other_fees",
                                companions={sinf2m: SINF2M})


def test_uclouvain_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, sinf2m, SINF2M, "120 credits", "90 credits", "credits")
