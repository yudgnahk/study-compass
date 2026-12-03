"""Dutch scholarships: UvA AMS, VU VUFP, Radboud programme, and the NL Scholarship shared by RuG and Study in NL."""

from adapters import nl_radboud_scholarships as radboud
from adapters import nl_rug_nl_scholarship as rug
from adapters import nl_studyinnl_nl_scholarship as studyinnl
from adapters import nl_uva_amsterdam_merit_scholarship as uva
from adapters import nl_vu_incoming_master_scholarships as vu
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

UVA, VU, RADBOUD = "nl_uva_amsterdam_merit_scholarship.html", "nl_vu_incoming_master_scholarships.html", "nl_radboud_scholarships.html"
RUG, STUDYINNL = "nl_rug_nl_scholarship.html", "nl_studyinnl_nl_scholarship.html"


def test_uva_ams_is_a_stipend_not_a_waiver():
    facts = parse(uva, UVA)
    assert facts["scholarship.stipend_amount"].fact.value == {"stipend_amount": 26125, "currency": "EUR"}
    assert facts["scholarship.award_type"].fact.value == {"award_type": "stipend"}
    assert facts["scholarship.international_eligible"].fact.value == {"international_eligible": True}
    assert "scholarship.deadlines" not in "".join(facts)  # "15 January" prints no year
    assert "scholarship.stacking_allowed" not in facts


def test_uva_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, uva, UVA, "26,125", "27,000", "stipend_amount")


def test_vu_vufp_is_a_tuition_waiver_with_deadline():
    facts = parse(vu, VU)
    assert facts["scholarship.award_type"].fact.value == {"award_type": "tuition_waiver"}
    assert facts["scholarship.deadlines.2027-02-01"].fact.value["deadlines"][0]["precision"] == "day"
    assert facts["scholarship.stacking_rules"].fact.value == {"stacking_rules": "Can be combined with the NL Scholarship"}
    assert not any(k.endswith(("stipend_amount", "tuition_percent", "stacking_allowed")) for k in facts)


def test_vu_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, vu, VU, "1 February 2027 (23:59 CET)", "1 March 2027 (23:59 CET)",
                                "deadlines")


def test_radboud_overview_has_no_amount():
    facts = parse(radboud, RADBOUD)
    assert facts["scholarship.international_eligible"].fact.value == {"international_eligible": True}
    assert not any("amount" in k for k in facts)


def test_radboud_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, radboud, RADBOUD, "non-EU/EEA students with outstanding",
                                "non-EU/EEA students with excellent", "eligibility_text")


def test_nl_scholarship_is_one_record_fed_by_two_sources(tmp_path):
    assert rug.SCHOLARSHIP.id == studyinnl.SCHOLARSHIP.id == "nl-nl-scholarship"
    data = make_data_dir(tmp_path, [rug.SOURCE_ID, studyinnl.SOURCE_ID])
    crawl_once(data, {rug.SOURCE_ID: html_of(RUG), studyinnl.SOURCE_ID: html_of(STUDYINNL)})
    (award,) = read(data, "scholarships")
    assert award["source_ids"] == sorted([rug.SOURCE_ID, studyinnl.SOURCE_ID])
    assert (award["stipend_amount"], award["currency"], award["award_type"]) == (5000, "EUR", "stipend")
    assert award["stipend_period"] == "total"  # received once, in the first year
    assert award["international_eligible"] is True
    assert [d["date"] for d in award["deadlines"]] == ["2027-02-01"]
    assert award["eligible_programme_ids"] == []  # neither page names a programme


def test_rug_nl_scholarship_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, rug, RUG, "€5,000 to contribute", "€6,000 to contribute", "stipend_amount",
                                companions={studyinnl: STUDYINNL})


def test_studyinnl_nl_scholarship_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, studyinnl, STUDYINNL, "in the first year of your studies",
                                "in the second year of your studies", "award_period",
                                companions={rug: RUG})
