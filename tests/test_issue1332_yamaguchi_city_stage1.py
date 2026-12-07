"""Issue #1332 stage-1 completion coverage for Yamaguchi City.

Yamaguchi City already has a Phase 15 reviewed package
(municipality, FY2026 initial budget total, FY2024 settlement,
FY2022-FY2024 ordinary-account settlements, and the
comprehensive plan review), so this stage registers only the
missing items: Mayor Ito Kazuki's current term, the FY2026
city tax record, the executive source registrations, and the
mayoral manifesto source search.

Determinations and their primary-source basis:

* Official code 352039, already registered and cross-checked
  at stage 0 against the corporate number 2000020352039.
* Mayor's current term 2025-11-13 to 2029-11-12 (second
  term). The election of 2025-10-26 was a term-expiry
  election; Ito won with 40,677 votes against Sasaki Tadao's
  3,291, and the two candidates' votes sum to the valid-vote
  total 43,968 on the city election commission's tally (647
  invalid votes, 44,615 voters, turnout 28.99 percent,
  153,905 eligible voters, per the commission's final voter
  results). The expiry 2029-11-12 is printed directly in the
  prefectural election commission's list of municipal mayors'
  term-expiry dates. The start date follows the chain from
  the previous term (begun 2021-11-13, expired 2025-11-12)
  and is recorded as a construction in the evidence packet.
* FY2026 city tax: 29,406,281 thousand yen, printed in the
  revenue table of the city's official FY2026 initial budget
  documents; its printed share (31.1 percent) agrees with the
  general-account total 94,480,000 thousand yen already
  registered at Phase 15.
* No bulletin for the 2025 mayoral election could be located
  in the city election commission's current pages, its
  election-period Wayback captures, the city site, general
  web search or election-information sites. The city does
  issue bulletins for city assembly elections, so whether a
  mayoral bulletin was issued at all is unconfirmed; the
  manifesto source search is no_stable_primary_source_found
  with no nonexistence claim, and the issuance question is
  re-checked at stage 3. (Stage 3 update: the bulletin was
  located on the Senkyo Dot Com CDN and verified against
  its election-period Wayback capture, so the search is now
  source_registered, the term carries the bulletin source,
  and the mayor's ten promises are registered; see
  test_issue1332_yamaguchi_city_stage3.py.)
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "yamaguchi-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_yamaguchi_city_fy2026_city_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-352039-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-352039"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["unit"] == "yen"
    assert tax["review_status"] == "reviewed"
    assert tax["amount_yen"] == 29_406_281_000
    assert tax["sources"] == ["yamaguchi-budget-2026", "yamaguchi-budget-2026-book"]
    assert "29,406,281千円" in tax["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["subject_id"] == "jp-local-352039-fiscal-2026-local-tax"
    )
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "yamaguchi_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_yamaguchi_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-352039-executive-2025-11-13"
    )
    assert term["person_name"] == "伊藤 和貴"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2025-11-13"
    assert term["term_end"] == "2029-11-12"
    assert term["election_date"] == "2025-10-26"
    assert term["status"] == "current"
    # Updated at stage 3: the bulletin was located and the
    # term now carries it (see the stage-3 test file).
    assert term["manifesto_source_ids"] == [
        "yamaguchi-city-mayor-election-2025-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-yamaguchi-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "40,677票" in election_claim["statement"]
    assert "43,968" in election_claim["statement"]
    end_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_end"
    )
    assert "直接印字" in end_claim["statement"]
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
        if search["id"] == "manifesto-source-search-yamaguchi-city-2025"
    )
    assert search["executive_term_id"] == term["id"]
    # Updated at stage 3: the bulletin was located on the
    # Senkyo Dot Com CDN and verified against its
    # election-period Wayback capture.
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "yamaguchi-city-mayor-election-2025-bulletin"
    ]
    assert search["nonexistence_claim"] is False
