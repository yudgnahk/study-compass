from adapters import de_saarland_dsai_programme as dsai
from adapters import de_saarland_fees as saarland_fees
from adapters import ie_tcd_cs_intelligent_systems_programme as tcd
from harness import check_unchanged_and_changed, parse

TCD, DSAI, FEES = ("ie_tcd_cs_intelligent_systems_programme.html", "de_saarland_dsai_programme.html",
                   "de_saarland_fees.html")


def test_tcd_programme_has_no_tuition():
    facts = parse(tcd, TCD)
    assert facts["name"].fact.value == "Computer Science - Intelligent Systems"
    assert facts["duration_months"].fact.value == 12
    assert facts["credits"].fact.value == 90
    assert not [k for k in facts if k.startswith("tuition_raw")]
    sep = "intakes.ie-tcd-master-cs-intelligent-systems-2027-sep."
    assert facts[sep + "start_date"].fact.value["start_date"] == "2027-09"
    assert facts[sep + "application_deadline"].fact.value["application_deadline"] == "2027-06-30"


def test_saarland_programme():
    facts = parse(dsai, DSAI)
    assert facts["duration_months"].fact.value == 24
    assert facts["credits"].fact.value == 120
    assert "tuition_raw" not in facts
    assert "not applicable" in facts["tuition_note"].fact.value


def test_saarland_fees_confirm_zero_tuition():
    tuition = parse(saarland_fees, FEES)["tuition_raw"]
    assert tuition.fact.value["tuition_raw"] == 0
    assert tuition.evidence.verification_status == "verified"


def test_tcd_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, tcd, TCD, "30 June 2027", "31 July 2027", "intakes.ie-tcd-master-cs-intelligent-systems-2027-sep.application_deadline")


def test_saarland_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, dsai, DSAI, "4 semesters", "3 semesters", "duration_months")
