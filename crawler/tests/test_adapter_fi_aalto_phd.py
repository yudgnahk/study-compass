from adapters import fi_aalto_phd as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "fi_aalto_phd.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Aalto Doctoral Programme in Science (SCI)"
    assert facts[f"intakes.{m.IDENTITY.id}-rolling.status"].fact.value["status"] == "rolling"
    assert "tuition_raw" not in facts
    assert {f.evidence.verification_status for f in facts.values()} == {"unverified"}


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "Programme in Science (SCI)",
                                "Programme in Natural Science (SCI)", "name")
