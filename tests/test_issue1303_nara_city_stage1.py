"""Issue #1303 stage-1 completion coverage for Nara City.

Nara City already has a Phase 15 reviewed package (municipality,
FY2026 initial budget total expenditure, FY2024 settlement,
FY2022-FY2024 ordinary-account settlements, and the fifth
comprehensive plan review), so this stage registers only the
missing items: Mayor Nakagawa Motonobu's current term, the
FY2026 revenue total and city tax records, the executive source
registrations, and the mayoral manifesto source search.

Determinations and their primary-source basis:

* Official code 292010, already registered and cross-checked at
  stage 0 against the corporate number 4000020292010.
* Mayor's current term 2025-07-31 to 2029-07-30 (fifth term).
  The city newsletter "Nara Shimindayori" (September 2025
  issue) states the start directly ("the fifth Nakagawa
  administration began on 31 July"); the previous term expired
  on 2025-07-30 as stated in the city election commission's
  official election record, consistent with the proviso of
  Article 259 of the Public Offices Election Act; and the
  expiry (2029-07-30) is printed directly in the commission's
  list of past winners. The election of 2025-07-20 was a
  term-expiry election in which the incumbent Nakagawa
  Motonobu (commonly Nakagawa Gen) won his fifth term with
  93,079 votes; the five candidates sum to the valid-vote
  total 176,538 (7,482 invalid votes, 184,020 ballots cast,
  turnout 62.87 percent, 292,710 eligible voters).
* FY2026 revenue total 193,425,597 thousand yen and city tax
  57,764,040 thousand yen, printed in the city's official
  enacted-budget summary chart; the budget was passed with
  amendments (Bill No. 16, 修正可決 on 2026-03-26), as
  already registered in the Phase 15 expenditure record.
* The 2025 mayoral election bulletin is not currently
  published on the city's official site, so the manifesto
  source search is no_stable_primary_source_found; promise
  extraction is deferred until an official original is
  located.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nara-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_nara_city_fy2026_revenue_and_tax_records():
    records = load_json(PKG / "fiscal_records.json")
    revenue = next(
        record
        for record in records
        if record["id"] == "jp-local-292010-fiscal-2026-total-revenue"
    )
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-292010-fiscal-2026-local-tax"
    )
    for record in (revenue, tax):
        assert record["municipality_id"] == "jp-local-292010"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["sources"] == ["nara-budget-2026", "nara-budget-2026-chart"]
    assert revenue["amount_yen"] == 193_425_597_000
    assert tax["amount_yen"] == 57_764_040_000
    assert "57,764,040千円" in tax["note"]
    assert "修正可決" in revenue["note"]

    packets = load_json(PKG / "evidence_packets.json")
    for subject in (
        "jp-local-292010-fiscal-2026-total-revenue",
        "jp-local-292010-fiscal-2026-local-tax",
    ):
        packet = next(
            packet for packet in packets if packet["subject_id"] == subject
        )
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "nara_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_nara_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-292010-executive-2025-07-31"
    )
    assert term["person_name"] == "仲川 元庸"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2025-07-31"
    assert term["term_end"] == "2029-07-30"
    assert term["election_date"] == "2025-07-20"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-nara-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "93,079票" in election_claim["statement"]
    assert "176,538" in election_claim["statement"]

    searches = load_json(
        ROOT
        / "data"
        / "entities"
        / "executives"
        / "manifesto_source_searches.json"
    )
    search = next(
        search
        for search in searches
        if search["id"] == "manifesto-source-search-nara-city-2025"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
