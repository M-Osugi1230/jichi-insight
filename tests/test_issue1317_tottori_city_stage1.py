"""Issue #1317 stage-1 coverage for Tottori City (gaps only).

Tottori City already had a Phase 15 reviewed package
(municipality, FY2026 initial-budget total, FY2024 settlement
totals and the 51 ordinary-account settlement records), so
this stage fills only the gaps: the FY2026 city tax record,
Mayor Fukazawa Yoshihiko's current term, and the mayor's
manifesto source search.

Determinations and their primary-source basis:

* City tax FY2026: 25,185,565 thousand yen, printed in the
  revenue table of the city's official FY2026 budget outline;
  the ten revenue items sum to the general-account total
  108,700,000 thousand yen already registered at Phase 15.
  The budget (Bill No. 6) was passed as proposed on
  2026-03-19, so the proposal value is the enacted value.
* Mayor's current term 2026-04-15 to 2030-04-14 (fourth
  term). The start date is stated directly in the mayor's
  official inauguration greeting ("from 15 April 2026"); the
  expiry is printed directly in the prefectural election
  commission's municipal term-expiry list (R12.4.14). The
  27,467 votes are from the city election commission's
  official tally; the three candidates (Fukazawa 27,467,
  Yanagi Daichi 19,626, Ota Masayuki 5,769) sum to the
  valid-vote total 52,862 (658 invalid votes, 53,520 voters,
  turnout 36.27 percent, 147,577 eligible voters).
* The city's official code is 312011 (verified at stage 0
  against the corporate number 9000020312011). It was
  originally registered in this repository as 312010, and
  this stage registered under the then-existing municipality
  key jp-local-312010, creating no new key on the wrong code;
  the dedicated correction under Issue #706 has since
  re-keyed the registration to jp-local-312011 (2026-12-09).
* The 2026 mayoral election bulletin was issued and posted
  on the city's official site during the election (per the
  city newsletter), but no stable primary-source copy
  survives on the current official site, so the manifesto
  source search is no_stable_primary_source_found.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tottori-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_tottori_city_fy2026_local_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    record = next(
        record
        for record in records
        if record["id"] == "jp-local-312011-fiscal-2026-local-tax"
    )
    assert record["municipality_id"] == "jp-local-312011"
    assert record["fiscal_year"] == 2026
    assert record["stage"] == "initial_budget"
    assert record["account_type"] == "general"
    assert record["unit"] == "yen"
    assert record["review_status"] == "reviewed"
    assert record["amount_yen"] == 25_185_565_000
    assert record["sources"] == [
        "tottori-budget-2026",
        "tottori-budget-2026-overview",
    ]
    assert "検算済み" in record["note"]
    assert "108,700,000千円" in record["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["id"] == "evidence-tottori-city-2026-local-tax"
    )
    assert packet["subject_id"] == record["id"]
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]


def test_tottori_city_catalog_has_overview_source():
    catalog = load_json(
        ROOT / "data" / "catalog" / "tottori_city_finance_sources.json"
    )
    ids = {record["id"] for record in catalog["records"]}
    assert "tottori-budget-2026-overview" in ids


def test_tottori_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-312011-executive-2026-04-15"
    )
    assert term["person_name"] == "深澤 義彦"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2026-04-15"
    assert term["term_end"] == "2030-04-14"
    assert term["election_date"] == "2026-03-29"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-tottori-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "27,467票" in election_claim["statement"]
    assert "52,862" in election_claim["statement"]
    assert any(
        "312011" in question for question in packet["open_questions"]
    )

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
        if search["id"] == "manifesto-source-search-tottori-city-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
