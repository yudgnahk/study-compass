from adapters import nl_tudelft_phd as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "nl_tudelft_phd.html"


def test_parse():
    facts = parse(m, FIXTURE)
    assert facts["name"].fact.value == "PhD Programme"
    fee = facts["tuition_raw"]
    assert fee.fact.value == {"tuition_raw": 11000, "currency": "EUR", "tuition_basis": "full_programme"}
    assert fee.evidence.verification_status == "unverified"  # no fee year on the page


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "11,000 euros", "12,000 euros", "tuition_raw")
