"""Dutch AI/CS programmes: RuG AI, Utrecht AI, TU Delft CS (programme + tuition), Radboud HCIS (admission + tuition)."""

from adapters import nl_radboud_hcis_admission as radboud_admission
from adapters import nl_radboud_hcis_tuition as radboud_tuition
from adapters import nl_rug_ai as rug
from adapters import nl_tudelft_cs_msc_programme as delft
from adapters import nl_tudelft_msc_tuition as delft_tuition
from adapters import nl_uu_ai as uu
from harness import check_unchanged_and_changed, parse

RUG, UU, DELFT, DELFT_FEES = "nl_rug_ai.html", "nl_uu_ai.html", "nl_tudelft_cs_msc_programme.html", "nl_tudelft_msc_tuition.html"
RADBOUD_ADMISSION, RADBOUD_FEES = "nl_radboud_hcis_admission.html", "nl_radboud_hcis_tuition.html"


def test_rug_ai_parse():
    facts = parse(rug, RUG)
    assert facts["name"].fact.value == "MSc in Artificial Intelligence"
    assert (facts["duration_months"].fact.value, facts["credits"].fact.value) == (24, 120)
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 24900, "currency": "EUR", "tuition_basis": "per_year"}
    assert tuition.evidence.academic_year == "2027"
    assert tuition.evidence.verification_status == "unverified"  # the table never says "per year"
    pid = rug.IDENTITY.id
    assert facts[f"intakes.{pid}-sep.application_deadline"].fact.value["application_deadline"] == "2027-05-01"
    assert facts[f"intakes.{pid}-sep.start_date"].fact.value["start_date"] == "2027-09-01"


def test_rug_ai_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, rug, RUG, "€ 24900", "€ 26000", "tuition_raw")


def test_uu_ai_parse():
    facts = parse(uu, UU)
    assert facts["name"].fact.value == "Artificial Intelligence (MSc)"
    assert facts["duration_months"].fact.value == 24
    assert "credits" not in facts  # the page prints no credit load
    tuition = facts["tuition_raw"]
    assert tuition.fact.value == {"tuition_raw": 22000, "currency": "EUR", "tuition_basis": "per_year"}
    assert (tuition.evidence.academic_year, tuition.evidence.verification_status) == ("2027", "unverified")


def test_uu_ai_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, uu, UU, "€22,000", "€23,000", "tuition_raw")


def test_delft_programme_parse():
    facts = parse(delft, DELFT)
    assert facts["name"].fact.value == "Master of Computer Science"
    assert (facts["duration_months"].fact.value, facts["credits"].fact.value) == (24, 120)


def test_delft_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, delft, DELFT, "120 EC, 24 Months", "120 EC, 18 Months", "duration_months")


def test_delft_tuition_picks_the_programme_year_msc_cell():
    fee = parse(delft_tuition, DELFT_FEES)["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 26479, "currency": "EUR", "tuition_basis": "per_year"}  # not 25.633, not BSc
    assert (fee.evidence.academic_year, fee.evidence.verification_status) == ("2027", "unverified")


def test_delft_tuition_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, delft_tuition, DELFT_FEES, "MSc € 26.479", "MSc € 27.100", "tuition_raw",
                                companions={delft: DELFT})


def test_radboud_admission_parse():
    facts = parse(radboud_admission, RADBOUD_ADMISSION)
    assert facts["name"].fact.value == "Human Centered Intelligent Systems"
    deadline = facts[f"intakes.{radboud_admission.IDENTITY.id}-sep.application_deadline"]
    assert deadline.fact.value["application_deadline"] == "2027-04-01"  # the route with a scholarship deadline
    assert deadline.evidence.verification_status == "unverified"  # the excerpt does not name the route


def test_radboud_admission_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, radboud_admission, RADBOUD_ADMISSION, "01 April 2027", "01 March 2027",
                                f"intakes.{radboud_admission.IDENTITY.id}-sep.application_deadline")


def test_radboud_tuition_parse():
    facts = parse(radboud_tuition, RADBOUD_FEES)
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 19555, "currency": "EUR", "tuition_basis": "per_year"}  # non-EEA, not 14,399
    assert (fee.evidence.academic_year, fee.evidence.verification_status) == ("2027", "unverified")
    assert facts["tuition_note"].fact.value == "Institutional fees are still subject to change"


def test_radboud_tuition_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, radboud_tuition, RADBOUD_FEES, "€19,555.00*", "€20,555.00*", "tuition_raw",
                                companions={radboud_admission: RADBOUD_ADMISSION})
