"""Issue #1361 stage-1 completion coverage for Miyazaki City.

Miyazaki City already has a Phase 15 reviewed package
(municipality, FY2026 initial budget total, FY2024 settlement,
FY2022-FY2024 ordinary-account settlements, and the
comprehensive plan review), so this stage registers only the
missing items: Mayor Kiyoyama Tomonori's current term, the
FY2026 city tax record, the executive source registrations,
and the mayoral manifesto source search.

Determinations and their primary-source basis:

* Official code 452017, cross-checked at stage 0 against the
  corporate number 6000020452017 on the National Tax Agency's
  corporate-number site; it agrees with the repository's
  existing registration key jp-local-452017, so no correction
  issue arises.
* Mayor's current term 2026-02-06 to 2030-02-05 (second
  term). The election of 2026-01-25 was a term-expiry
  election. The election day and the first term's expiry
  (2026-02-05) are printed directly in the prefectural
  election commission's official term-expiry list (as of
  2026-01-01); the start date follows Article 259's proviso
  as the day after that expiry, and the current expiry
  (2030-02-05) is the four-year construction from the start.
  Both constructions are recorded in the evidence packet.
  The city election commission's final tally could not be
  located online, so no vote counts are registered (the
  reported figures, Kiyoyama 96,430 votes against Sato
  Kenjiro's 8,997, are recorded in the evidence packet only
  as an unverified limitation).
* FY2026 city tax: 59,916,000 thousand yen, printed in the
  city's official FY2026 initial budget overview; its eight
  printed components sum to the printed figure, the printed
  revenue total (204,000,000 thousand yen) agrees with the
  general-account total already registered at Phase 15, and
  the budget (Mayor-submitted Bill No. 2) was passed as
  proposed on 2026-03-13.
* The city's official site carries the 2018 mayoral election
  bulletin, so the city does issue mayoral bulletins, but no
  bulletin for the 2026 mayoral election could be located in
  the city election commission's pages, the city site,
  general web search or election-information sites. Whether
  the 2026 bulletin was issued is therefore unconfirmed, the
  manifesto source search is no_stable_primary_source_found
  with no nonexistence claim, and the question is re-checked
  at stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "miyazaki-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_miyazaki_city_fy2026_city_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-452017-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-452017"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["unit"] == "yen"
    assert tax["review_status"] == "reviewed"
    assert tax["amount_yen"] == 59_916_000_000
    assert tax["sources"] == ["miyazaki-budget-2026", "miyazaki-budget-2026-book"]
    assert "59,916,000千円" in tax["note"]
    assert "検算済み" in tax["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["subject_id"] == "jp-local-452017-fiscal-2026-local-tax"
    )
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "miyazaki_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_miyazaki_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-452017-executive-2026-02-06"
    )
    assert term["person_name"] == "清山 知憲"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2026-02-06"
    assert term["term_end"] == "2030-02-05"
    assert term["election_date"] == "2026-01-25"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-miyazaki-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    # The city election commission's tally was not located, so
    # the packet records the reported votes only as an
    # explicitly unadopted limitation.
    assert "確定値として採用しない" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    assert "構成" in start_claim["statement"]
    end_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_end"
    )
    assert "構成" in end_claim["statement"]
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
        if search["id"] == "manifesto-source-search-miyazaki-city-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
