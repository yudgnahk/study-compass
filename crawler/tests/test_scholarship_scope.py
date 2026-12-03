"""Scholarship eligibility scope: set only where the page states it, evidenced, and aligned with programme ids."""

import json

import pytest
from pydantic import ValidationError

from adapters import (au_adelaide_research_scholarships as adelaide, au_sydney_rtp_international as sydney,
                      be_kuleuven_inspiring_outstanding as kul, be_uantwerp_high_potential as antwerp,
                      de_tuda_deutschlandstipendium_faq as tuda, it_polimi_merit as polimi,
                      nl_vu_incoming_master_scholarships as vu, nz_auckland_doctoral_scholarship_intl as auckland,
                      nz_canterbury_doctoral_scholarships as uc_doc, nz_canterbury_sea_high_achievers_regs as uc_sea,
                      nz_massey_pg_intl_study_grants as massey, nz_waikato_vcies_sea_regulations as waikato)
from harness import DATA, parse
from models import Scholarship, university_id

SCOPED = [
    (uc_sea, "nz_canterbury_sea_high_achievers_regs.txt", "nz-canterbury", ["master"]),
    (waikato, "nz_waikato_vcies_sea_regulations.txt", "nz-waikato", ["master"]),
    (uc_doc, "nz_canterbury_doctoral_scholarships.html", "nz-canterbury", ["phd"]),
    (auckland, "nz_auckland_doctoral_scholarship_intl.html", "nz-auckland", ["phd"]),
    (sydney, "au_sydney_rtp_international.html", "au-sydney", ["phd"]),
    (adelaide, "au_adelaide_research_scholarships.html", "au-adelaide", ["phd"]),
    (kul, "be_kuleuven_inspiring_outstanding.html", "be-kuleuven", ["master"]),
    (antwerp, "be_uantwerp_high_potential.html", "be-uantwerp", ["master"]),
    (tuda, "de_tuda_deutschlandstipendium_faq.html", "de-tuda", ["master"]),
    (polimi, "it_polimi_merit.html", "it-polimi", ["master"]),
    (vu, "nl_vu_incoming_master_scholarships.html", "nl-vu", ["master"]),
]


@pytest.mark.parametrize("module,fixture,university,levels", SCOPED, ids=lambda x: getattr(x, "__name__", None))
def test_page_stated_scope_is_extracted_with_evidence(module, fixture, university, levels):
    fact = parse(module, fixture)["scholarship.scope_university"]
    assert fact.fact.value == {"scope_university": university, "scope_levels": levels, "scope_all_programmes": True}
    assert fact.evidence.excerpt


def test_massey_grant_lists_degrees_so_it_has_no_scope():
    facts = parse(massey, "nz_massey_pg_intl_study_grants.html")
    assert "scholarship.scope_university" not in facts
    text = facts["scholarship.eligibility_text"].fact.value["eligibility_text"]
    assert "21 postgraduate degrees" in text and "Toroa" in text


@pytest.mark.parametrize("module,fixture,path", [
    (waikato, "nz_waikato_vcies_sea_regulations.txt", "scholarship.competitive"),
    (sydney, "au_sydney_rtp_international.html", "scholarship.competitive"),
    (adelaide, "au_adelaide_research_scholarships.html", "scholarship.competitive"),
    (polimi, "it_polimi_merit.html", "scholarship.competitive"),
    (vu, "nl_vu_incoming_master_scholarships.html", "scholarship.competitive"),
    (antwerp, "be_uantwerp_high_potential.html", "scholarship.competitive"),
])
def test_competitive_only_where_the_page_says_so(module, fixture, path):
    assert parse(module, fixture)[path].fact.value == {"competitive": True}


def test_uc_sea_does_not_claim_competitive():
    assert "scholarship.competitive" not in parse(uc_sea, "nz_canterbury_sea_high_achievers_regs.txt")


@pytest.mark.parametrize("extra", [
    {"scope_levels": ["master"]},
    {"scope_all_programmes": True},
    {"scope_university": "de-tuda", "country": "NZ"},
    {"scope_university": "Bad_ID"},
    {"scope_university": "nz-x", "scope_levels": ["bachelor"]},
])
def test_invalid_scope_rejected(extra):
    with pytest.raises(ValidationError):
        Scholarship.model_validate({"id": "s", "name": "S", **extra})


def test_valid_scope_accepted():
    s = Scholarship.model_validate({"id": "s", "name": "S", "country": "NZ", "scope_university": "nz-x",
                                    "scope_levels": ["master"], "scope_all_programmes": True})
    assert s.scope_university == "nz-x"


def test_university_id_is_cc_and_slug():
    assert university_id("nz-canterbury-master-marketing-2027") == "nz-canterbury"


def test_data_programme_ids_follow_the_university_key_convention():
    for p in json.loads((DATA / "programmes.json").read_text()):
        assert p["id"].startswith(f"{p['country'].lower()}-"), p["id"]


def test_data_scopes_use_known_key_shape():
    for s in json.loads((DATA / "scholarships.json").read_text()):
        if s["scope_university"]:
            assert s["scope_university"].startswith(f"{s['country'].lower()}-"), s["id"]
            assert s["scope_all_programmes"] is True and s["scope_levels"], s["id"]
