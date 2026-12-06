"""Issue #1304 stage-1 completion coverage for Wakayama City.

Wakayama City already has a Phase 15 reviewed package
(municipality, FY2026 initial budget total, FY2024 settlement,
FY2022-FY2024 ordinary-account settlements, and the long-term
comprehensive plan review), so this stage registers only the
missing items: Mayor Ozaki Taro's current term, the FY2026
city tax record, the executive source registrations, and the
mayoral manifesto source search.

Determinations and their primary-source basis:

* Official code 302015, already registered and cross-checked at
  stage 0 against the corporate number 6000020302015.
* Mayor's current term 2026-08-25 to 2030-08-24. The election
  of 2026-08-09 was a term-expiry election: the incumbent
  Obana Masahiro retired at the end of his third term and
  Ozaki Taro won with 30,215 votes in a six-candidate field
  (Katagiri Akihiro 22,998, Hamada Shinsuke 22,431, Tabita
  Takumu 14,039, Shibamoto Kazuki 9,145, Koumae Sora 7,136;
  sum 105,964, equal to the valid-vote total; 2,846 invalid
  votes, 108,814 voters, turnout 37.04 percent, 293,770
  eligible voters), per the city election commission's
  official results page. The start date 2026-08-25 is stated
  directly in the mayor's official profile and follows the
  proviso of Article 259 of the Public Offices Election Act
  from the previous term's expiry (2026-08-24, printed in the
  prefectural election commission's term-expiry list). No
  post-election official document prints the new expiry
  directly yet, so the end date is registered by the same
  construction and its cross-check is left as an open
  question in the evidence packet.
* FY2026 city tax: 62,155,253 thousand yen, printed in the
  revenue-by-item table (p.7) of the city's official FY2026
  initial-budget document; the 22 revenue items sum to the
  general-account total 165,768,945 thousand yen already
  registered at Phase 15.
* The 2026 mayoral election bulletin is published on the
  city's official site, so the manifesto source search is
  source_registered; promise extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "wakayama-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_wakayama_city_fy2026_city_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-302015-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-302015"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["unit"] == "yen"
    assert tax["review_status"] == "reviewed"
    assert tax["amount_yen"] == 62_155_253_000
    assert tax["sources"] == ["wakayama-budget-2026", "wakayama-budget-2026-naiji"]
    assert "62,155,253千円" in tax["note"]
    assert "検算済み" in tax["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["subject_id"] == "jp-local-302015-fiscal-2026-local-tax"
    )
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "wakayama_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_wakayama_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-302015-executive-2026-08-25"
    )
    assert term["person_name"] == "尾﨑 太郎"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2026-08-25"
    assert term["term_end"] == "2030-08-24"
    assert term["election_date"] == "2026-08-09"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "wakayama-city-mayor-election-2026-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-wakayama-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "30,215票" in election_claim["statement"]
    assert "105,964" in election_claim["statement"]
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
        if search["id"] == "manifesto-source-search-wakayama-city-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "wakayama-city-mayor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False
