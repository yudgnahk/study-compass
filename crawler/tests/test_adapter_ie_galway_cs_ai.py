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
    assert facts["tuition_raw"].fact.value == {"tuition_raw": 29300, "currency": "EUR", "tuition_basis": "per_year"}
    assert facts["tuition_raw"].fact.academic_year == "2027"
    assert facts["other_fees.student-levy"].fact.value == {"label": "Student levy", "amount": 150, "currency": "EUR"}


def test_fee_table_total_is_a_note_never_tuition():
    facts = parse(fees, FEES)
    assert "tuition_raw" not in facts
    assert "29,450" in facts["tuition_note"].fact.value and "excluding the levy" in facts["tuition_note"].fact.value


def test_two_sources_merge(tmp_path):
    data = make_data_dir(tmp_path, [programme.SOURCE_ID, fees.SOURCE_ID])
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), fees.SOURCE_ID: html_of(FEES)})
    (record,) = read(data, "programmes")
    assert (record["tuition_raw"], record["tuition_academic_year"], record["credits"]) == (29300, "2027", 90)
    assert record["other_fees"] == [{"label": "Student levy", "amount": 150, "currency": "EUR"}]


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, programme, PROGRAMME, "<p>90</p>", "<p>60</p>", "credits")


def test_fee_table_change_updates_the_note_not_tuition(tmp_path):
    data = make_data_dir(tmp_path, [programme.SOURCE_ID, fees.SOURCE_ID])
    pages = {programme.SOURCE_ID: html_of(PROGRAMME), fees.SOURCE_ID: html_of(FEES).replace("€29,450", "€30,000")}
    crawl_once(data, pages)
    (record,) = read(data, "programmes")
    assert record["tuition_raw"] == 29300 and "30,000" in record["tuition_note"]
