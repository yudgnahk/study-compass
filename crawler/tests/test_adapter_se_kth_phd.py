from adapters import se_kth_phd as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "se_kth_phd.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Doctoral studies (PhD)"
    assert facts["duration_months"].fact.value == 48
    assert "tuition_raw" not in facts  # no tuition is stated; salary is not a programme field
    assert {f.evidence.verification_status for f in facts.values()} == {"unverified"}


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "Doctor of Philosophy (four years",
                                "Doctor of Philosophy (three years", "duration_months")
