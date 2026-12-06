"""Issue #1318 stage-1 completion coverage for Matsue City.

Matsue City already has a Phase 15 reviewed package
(municipality, FY2026 initial budget total, FY2024 settlement,
FY2022-FY2024 ordinary-account settlements, and the
comprehensive plan review), so this stage registers only the
missing items: Mayor Uesada Akihito's current term, the FY2026
city tax record, the executive source registrations, and the
mayoral manifesto source search.

Determinations and their primary-source basis:

* Official code 322016, already registered and cross-checked at
  stage 0 against the corporate number 3000020322016.
* Mayor's current term 2025-04-24 to 2029-04-23 (second term).
  The election of 2025-04-20 was a term-expiry election;
  Uesada won with 61,756 votes in a three-candidate field
  (Muraho Eriko 10,004, Nakasumi Masahiko 9,433; sum 81,193,
  equal to the printed total on the city election commission's
  per-candidate tally; 159,354 eligible voters, 83,060 voters,
  turnout 52.12 percent per the commission's ballot flash
  report). The number of invalid votes is not printed in the
  city's published materials and is not registered. The start
  and end dates follow the proviso of Article 259 of the
  Public Offices Election Act from the previous term
  (2021-04-24 to 2025-04-23) and are recorded as constructions
  in the evidence packet.
* FY2026 city tax: 35,553,212 thousand yen, printed in
  Table 1 (revenue) of the city's official FY2026 general-
  and special-account budget book; the seven tax items sum
  to the printed tax figure, and the book's Article 1 total
  is the general-account total 119,391,000 thousand yen
  already registered at Phase 15. The earlier
  matsue-budget-2026 catalog URL had gone 404 and was
  replaced with the city's current official budget-outline
  page.
* The 2025 mayoral election bulletin is no longer published
  at its original city URL (404) but was located as the
  Wayback Machine's capture of the official URL taken during
  the election period, so the manifesto source search is
  source_registered; promise extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "matsue-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_matsue_city_fy2026_city_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-322016-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-322016"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["unit"] == "yen"
    assert tax["review_status"] == "reviewed"
    assert tax["amount_yen"] == 35_553_212_000
    assert tax["sources"] == ["matsue-budget-2026", "matsue-budget-2026-book"]
    assert "35,553,212千円" in tax["note"]
    assert "検算済み" in tax["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["subject_id"] == "jp-local-322016-fiscal-2026-local-tax"
    )
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "matsue_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_matsue_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-322016-executive-2025-04-24"
    )
    assert term["person_name"] == "上定 昭仁"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2025-04-24"
    assert term["term_end"] == "2029-04-23"
    assert term["election_date"] == "2025-04-20"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "matsue-city-mayor-election-2025-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-matsue-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "61,756票" in election_claim["statement"]
    assert "81,193" in election_claim["statement"]
    assert packet["open_questions"]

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
        if search["id"] == "manifesto-source-search-matsue-city-2025"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "matsue-city-mayor-election-2025-bulletin"
    ]
    assert search["nonexistence_claim"] is False
