"""Italian AI/ML sources: Bologna, Pisa, PoliMi merit scholarships, Lazio DiSCo (income-banded, so notes not totals)."""

from adapters import it_lazio_disco_borsa as borsa
from adapters import it_lazio_disco_international as faq
from adapters import it_pisa_aide_call as call
from adapters import it_pisa_aide_programme as pisa
from adapters import it_pisa_tuition as pisa_fees
from adapters import it_polimi_merit as merit
from adapters import it_unibo_ai_enrol as unibo
from adapters import it_unibo_tuition as unibo_fees
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

UNIBO, UNIBO_FEES = "it_unibo_ai_enrol.html", "it_unibo_tuition.html"
PISA, CALL, PISA_FEES = "it_pisa_aide_programme.html", "it_pisa_aide_call.html", "it_pisa_tuition.html"
MERIT, BORSA, FAQ = "it_polimi_merit.html", "it_lazio_disco_borsa.html", "it_lazio_disco_international.html"
PID = pisa.IDENTITY.id


def attrs(facts):
    merged = {}
    for item in (i for i in facts.values() if i.fact.field == "scholarship"):
        merged.update({k: v for k, v in item.fact.value.items() if k != "deadlines"})
    return merged


def test_unibo_name_and_fee_notes_without_a_total():
    assert parse(unibo, UNIBO)["name"].fact.value == "Artificial intelligence"
    facts = parse(unibo_fees, UNIBO_FEES)
    assert "tuition_raw" not in facts and "tuition_range_min" not in facts  # the maximum is in an Italian PDF
    assert facts["other_fees.fixed-instalment-always-due"].fact.value["amount"] == 157.04
    assert "maximum all-inclusive contribution" in facts["tuition_note"].evidence.excerpt


def test_pisa_programme_deadline_and_country_based_range():
    assert parse(pisa, PISA)["duration_months"].fact.value == 24
    facts = parse(call, CALL)
    deadline = facts[f"intakes.{PID}-main.application_deadline"]
    assert deadline.fact.value["application_deadline"] == "2027-02-01" and "GMT" in deadline.evidence.excerpt
    fee = facts["tuition_range_min"]
    assert fee.fact.value == {"tuition_range_min": 290, "tuition_range_max": 2900, "currency": "EUR",
                              "tuition_basis": "per_year"}
    assert fee.evidence.academic_year == "2026"  # the 2026/27 fees, not the 2027/28 programme year


def test_pisa_fee_page_keeps_coefficient_note_and_taxes_separate():
    facts = parse(pisa_fees, PISA_FEES)
    assert "tuition_raw" not in facts
    assert "multiplied by a fixed coefficient" in facts["tuition_note"].evidence.excerpt
    assert facts["other_fees.regional-tax"].fact.value["amount"] == 140
    assert facts["other_fees.stamp-duty-first-enrolment-only"].fact.value["amount"] == 16


def test_polimi_merit_waiver_plus_capped_allowance():
    facts = parse(merit, MERIT)
    got = attrs(facts)
    assert (got["award_type"], got["stipend_amount"], got["amount_is_cap"], got["currency"]) == (
        "mixed", 10000, True, "EUR")
    assert got["international_eligible"] is True and "eligible_programme_ids" not in got
    assert facts["scholarship.deadlines.2027-03-04"].fact.value["deadlines"][0]["intake"] == "English certificate"


def test_lazio_amount_is_a_capped_stipend_and_means_test_is_explicit():
    amounts = parse(borsa, BORSA)["scholarship.stipend_amount"]
    assert amounts.fact.value["stipend_amount"] == 6571.11 and amounts.fact.value["amount_is_cap"] is True
    assert "amount_levels" not in amounts.fact.value  # the page does not name a degree level
    facts = parse(faq, FAQ)
    assert "Means-tested" in facts["scholarship.eligibility_text"].fact.value["eligibility_text"]
    assert facts["scholarship.international_eligible"].fact.value == {"international_eligible": True}
    assert facts["scholarship.deadlines.2026-12-10"].fact.value["deadlines"][0]["intake"] == "ISEEUP signature"


def test_lazio_two_sources_merge_into_one_scholarship(tmp_path):
    data = make_data_dir(tmp_path, [borsa.SOURCE_ID, faq.SOURCE_ID])
    crawl_once(data, {borsa.SOURCE_ID: html_of(BORSA), faq.SOURCE_ID: html_of(FAQ)})
    (award,) = read(data, "scholarships")
    assert (award["stipend_amount"], award["amount_is_cap"], award["award_type"]) == (6571.11, True, "stipend")
    assert award["source_ids"] == sorted([borsa.SOURCE_ID, faq.SOURCE_ID])
    assert [d["date"] for d in award["deadlines"]] == ["2026-12-10", "2027-02-10"]


def test_pisa_sources_merge_into_one_programme(tmp_path):
    ids = [pisa.SOURCE_ID, call.SOURCE_ID, pisa_fees.SOURCE_ID]
    data = make_data_dir(tmp_path, ids)
    crawl_once(data, {pisa.SOURCE_ID: html_of(PISA), call.SOURCE_ID: html_of(CALL),
                      pisa_fees.SOURCE_ID: html_of(PISA_FEES)})
    (record,) = read(data, "programmes")
    assert (record["tuition_range_min"], record["tuition_range_max"], record["tuition_raw"]) == (290, 2900, None)
    assert record["tuition_academic_year"] == "2026" and record["duration_months"] == 24
    assert {f["label"] for f in record["other_fees"]} == {"Regional tax", "Stamp duty, first enrolment only"}
    assert record["intakes"][0]["application_deadline"] == "2027-02-01"


def test_unibo_sources_merge_into_one_programme(tmp_path):
    data = make_data_dir(tmp_path, [unibo.SOURCE_ID, unibo_fees.SOURCE_ID])
    crawl_once(data, {unibo.SOURCE_ID: html_of(UNIBO), unibo_fees.SOURCE_ID: html_of(UNIBO_FEES)})
    (record,) = read(data, "programmes")
    assert record["name"] == "Artificial intelligence" and record["tuition_raw"] is None
    assert record["other_fees"][0]["amount"] == 157.04 and "maximum" in record["tuition_note"]


def test_unibo_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, unibo, UNIBO, "Artificial intelligence", "Artificial Intelligence", "name",
                                companions={unibo_fees: UNIBO_FEES})


def test_unibo_fees_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, unibo_fees, UNIBO_FEES, "a fixed instalment of €157.04",
                                "a fixed instalment of €160.00", "other_fees", companions={unibo: UNIBO})


def test_pisa_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, pisa, PISA, "2 years", "3 years", "duration_months")


def test_pisa_call_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, call, CALL, "€2,900", "€3,000", "tuition_range_max",
                                companions={pisa: PISA})


def test_pisa_fees_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, pisa_fees, PISA_FEES, "€ 140 regional tax", "€ 150 regional tax",
                                "other_fees", companions={pisa: PISA})


def test_polimi_merit_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, merit, MERIT, "10,000€/year", "12,000€/year", "stipend_amount")


def test_lazio_borsa_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, borsa, BORSA, "6.571,11", "6.600,00", "stipend_amount",
                                companions={faq: FAQ})


def test_lazio_faq_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, faq, FAQ, "10 dicembre 2026", "11 dicembre 2026", "deadlines",
                                companions={borsa: BORSA})
