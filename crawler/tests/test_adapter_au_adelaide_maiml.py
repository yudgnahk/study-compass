from adapters import au_adelaide_maiml as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "au_adelaide_maiml.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "Master of Artificial Intelligence and Machine Learning"
    assert facts["duration_months"].fact.value == 24
    assert facts["tuition_raw"].fact.value == {"tuition_raw": 57100, "currency": "AUD", "tuition_basis": "per_year"}
    assert facts["tuition_raw"].evidence.verification_status == "unverified"
    starts = {k: v.fact.value["start_date"] for k, v in facts.items() if k.endswith("start_date")}
    assert sorted(starts.values()) == ["2027-02", "2027-07"]  # month precision, no day invented


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "$57,100", "$58,000", "tuition_raw")
