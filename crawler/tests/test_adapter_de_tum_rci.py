from adapters import de_tum_rci_programme as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "de_tum_rci_programme.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Robotics, Cognition, Intelligence"
    assert facts["duration_months"].fact.value == 24
    assert facts["credits"].fact.value == 120
    assert "tuition_raw" not in facts


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "120 ECTS", "90 ECTS", "credits")
