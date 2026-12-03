from adapters import de_tuda_aiml_programme as programme
from adapters import de_tuda_deutschlandstipendium_faq as stipend
from adapters import de_tuda_master_deadlines as deadlines
from adapters import de_tuda_student_costs as costs
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

PROGRAMME, DEADLINES, COSTS, STIPEND = (
    "de_tuda_aiml_programme.html", "de_tuda_master_deadlines.html", "de_tuda_student_costs.html",
    "de_tuda_deutschlandstipendium_faq.html")


def test_parse_programme():
    facts = parse(programme, PROGRAMME)
    assert facts["name"].fact.value == "Artificial Intelligence and Machine Learning"
    assert facts["duration_months"].fact.value == 24  # 4 semesters


def test_parse_deadline_is_the_announced_summer_window():
    facts = parse(deadlines, DEADLINES)
    assert facts[f"intakes.{programme.IDENTITY.id}-spring.application_deadline"].fact.value[
        "application_deadline"] == "2027-01-15"


def test_costs_page_gives_a_note_not_a_zero_fee():
    facts = parse(costs, COSTS)
    assert set(facts) == {"tuition_note"}


def test_parse_deutschlandstipendium():
    facts = parse(stipend, STIPEND)
    assert facts["scholarship.stipend_amount"].fact.value == {"stipend_amount": 300, "stipend_period": "month", "currency": "EUR"}
    assert facts["scholarship.international_eligible"].fact.value["international_eligible"] is True
    assert "per month" in facts["scholarship.award_period"].fact.value["award_period"]
    assert not {"scholarship.stacking_allowed", "scholarship.eligible_nationalities"} & set(facts)


def test_deutschlandstipendium_record(tmp_path):
    data = make_data_dir(tmp_path, [stipend.SOURCE_ID])
    crawl_once(data, {stipend.SOURCE_ID: html_of(STIPEND)})
    (award,) = read(data, "scholarships")
    assert (award["award_type"], award["stipend_amount"], award["tuition_percent"]) == ("stipend", 300, None)
    assert award["stacking_allowed"] is None and award["eligible_programme_ids"] == []


def test_sources_merge_into_one_programme(tmp_path):
    ids = [programme.SOURCE_ID, deadlines.SOURCE_ID, costs.SOURCE_ID]
    data = make_data_dir(tmp_path, ids)
    crawl_once(data, {programme.SOURCE_ID: html_of(PROGRAMME), deadlines.SOURCE_ID: html_of(DEADLINES),
                      costs.SOURCE_ID: html_of(COSTS)})
    (record,) = read(data, "programmes")
    assert record["tuition_raw"] is None and record["tuition_note"]
    assert record["intakes"][0]["application_deadline"] == "2027-01-15"


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, programme, PROGRAMME, "<p>4</p>", "<p>3</p>", "duration_months")


def test_deadline_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, deadlines, DEADLINES, "15.01.27", "31.01.27",
                                f"intakes.{programme.IDENTITY.id}-spring.application_deadline",
                                companions={programme: PROGRAMME})


def test_stipend_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, stipend, STIPEND, "300 Euro per month", "350 Euro per month",
                                "stipend_amount")
