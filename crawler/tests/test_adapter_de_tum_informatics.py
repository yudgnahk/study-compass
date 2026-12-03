from adapters import de_tum_informatics as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "de_tum_informatics.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Master Informatics"
    assert facts["duration_months"].fact.value == 24  # "4 semesters" at 6 months each
    assert facts["credits"].fact.value == 120
    assert "tuition_raw" not in facts  # the fee page only gives a 4,000/6,000 band
    assert {f.evidence.verification_status for f in facts.values()} == {"unverified"}


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "4 semesters", "3 semesters", "duration_months")
