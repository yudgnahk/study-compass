from adapters import ie_galway_cs_ai_programme as programme
from adapters import ie_galway_pg_fees_2027_28 as fees
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

PROGRAMME, FEES = "ie_galway_cs_ai_programme.html", "ie_galway_pg_fees_2027_28.html"


def test_parse_programme():
    facts = parse(programme, PROGRAMME)
    assert facts["name"].fact.value == "Computer Science-Artificial Intelligence"
    assert facts["duration_months"].fact.value == 12
    assert facts["credits"].fact.value == 90
    assert facts[f"intakes.{programme.IDENTITY.id}-sep.start_date"].fact.value["start_date"] == "2027-09"
    assert "tuition_raw" not in facts  # the fee comes from the fee table source


def test_parse_fees_takes_the_non_eu_total_for_the_row():
    facts = parse(fees, FEES)
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 29450, "currency": "EUR", "tuition_basis": "per_year"}
    assert fee.fact.academic_year == "2027" and fee.evidence.verification_status == "verified"
    assert "levies" in facts["tuition_note"].fact.value


def test_two_sources_merge(tmp_path):
    data = make_data_dir(tmp_path, [programme.SOURCE_ID, fees.SOURCE_ID])
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), fees.SOURCE_ID: html_of(FEES)})
    (record,) = read(data, "programmes")
    assert (record["tuition_raw"], record["tuition_academic_year"], record["credits"]) == (29450, "2027", 90)


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, programme, PROGRAMME, "<p>90</p>", "<p>60</p>", "credits")


def test_fees_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, fees, FEES, "€29,450", "€30,000", "tuition_raw",
                                companions={programme: PROGRAMME})
