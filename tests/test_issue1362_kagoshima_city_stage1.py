"""Issue #1362 stage-1 completion coverage for Kagoshima City.

Kagoshima City already has a Phase 15 reviewed package
(municipality, FY2026 initial budget total, FY2024 settlement,
FY2022-FY2024 ordinary-account settlements, and the Sixth
Kagoshima City Comprehensive Plan review), so this stage
registers only the missing items: Mayor Shimozuru Takao's
current term, the FY2026 city tax record, the executive
source registrations, and the mayoral manifesto source
search.

Determinations and their primary-source basis:

* Official code 462012 (corporate number 1000020462012),
  cross-checked at stage 0; no correction is needed.
* Mayor's current term 2024-12-23 to 2028-12-22 (second
  term). The election of 2024-11-24 was a term-expiry
  election; Shimozuru won with 109,408 votes against
  Katsurada Michiko's 21,278, and the two candidates' votes
  sum to the valid-vote total 130,686 on the city election
  commission's final tally (2,344 invalid votes, 7 ballots
  taken away, 133,037 voters, turnout 27.21 percent,
  488,917 eligible voters). Both the start date and the
  expiry are printed directly in the prefecture's official
  roster of municipal mayors' terms (長の任期等).
* FY2026 city tax: 94,945,272 thousand yen, printed both in
  the City Tax Division's FY2026 city tax initial budget
  (assessed estimate 96,703,817 thousand yen, booking rate
  98.18 percent) and in the Finance Division's FY2026
  initial budget overview (31.1 percent of the general
  account); the overview's printed revenue total
  (304,837,000 thousand yen) agrees with the general-account
  total already registered at Phase 15, and the budget
  (Bill No. 195, 定第195号議案) was passed as proposed by
  majority on 2026-03-19.
* The 2024 mayoral election bulletin is published by the
  city election commission on its official results page
  under the name "candidate materials (mayoral election)":
  a four-page PDF printing the bulletin's title and both
  candidates' panels, so the manifesto source search is
  source_registered; promise extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "kagoshima-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_kagoshima_city_fy2026_city_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-462012-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-462012"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["unit"] == "yen"
    assert tax["review_status"] == "reviewed"
    assert tax["amount_yen"] == 94_945_272_000
    assert tax["sources"] == [
        "kagoshima-city-tax-budget-fy2026",
        "kagoshima-city-budget-2026-outline",
    ]
    assert "94,945,272千円" in tax["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["subject_id"] == "jp-local-462012-fiscal-2026-local-tax"
    )
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "kagoshima_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_kagoshima_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-462012-executive-2024-12-23"
    )
    assert term["person_name"] == "下鶴 隆央"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2024-12-23"
    assert term["term_end"] == "2028-12-22"
    assert term["election_date"] == "2024-11-24"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "kagoshima-city-mayor-election-2024-bulletin",
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-kagoshima-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "109,408票" in election_claim["statement"]
    assert "130,686" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    # Both term dates are fixed by direct print in the
    # prefecture's official roster of municipal mayors'
    # terms, not by a chain construction.
    assert "直接印字" in start_claim["statement"]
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
        if search["id"] == "manifesto-source-search-kagoshima-city-2024"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "kagoshima-city-mayor-election-2024-bulletin",
    ]
    assert search["nonexistence_claim"] is False
