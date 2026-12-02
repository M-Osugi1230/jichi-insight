"""Issue #1266 stage-1 coverage for Gifu City.

The city was already registered in Phase 15 (FY2026 initial-budget
total, FY2024 settlement, 51 ordinary-account settlement records,
plan review). Stage 1 adds only the four missing pieces: the
mayor's current term, the FY2026 city tax record, the executive
sources, and the manifesto source search.

Determinations and their primary-source basis:

* Official code 212016, cross-checked at stage 1 against the
  corporate number 6000020212016 on the National Tax Agency's
  corporate-number site, resolving the stage-0 open item.
* Mayor's current term 2026-02-24 to 2030-02-23 (third term).
  The end (2030-02-23) and the election count (3) are stated
  directly in the prefectural election commission's
  municipal-executives list (as of 2026-11-17). The start is a
  construction: the election of 2026-02-01 was a term-expiry
  election, so under the proviso of Article 259 of the Public
  Offices Election Act the term runs from the day after the
  previous term expired (2026-02-23); the start printed in the
  commission's list (2018-02-24) is cumulative from the mayor's
  first election and is not the current term's start. The
  construction is recorded in the evidence packet. The 81,423
  votes are from the city election commission's official ballot
  results (final); the two candidates (Shibahashi Masanao
  81,423, Osuka Shizuka 20,049) sum to the valid-vote total
  101,472 (1,609 invalid votes, 103,083 voters, turnout 31.45
  percent, 327,787 eligible voters).
* FY2026 city tax 69,739,726 thousand yen, printed in the total
  table of the general-account revenue/expenditure budget detail
  statement in the city's official FY2026 budget statement
  volume, and identical in the initial-budget proposal
  materials; the revenue items sum to the already-registered
  general account total of 200,680,000 thousand yen.
* The 2026 mayoral election bulletin is published on the city
  election commission's pages of the city's official site, so
  the manifesto source search is source_registered; promise
  extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "gifu-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_gifu_city_fy2026_local_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-212016-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-212016"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["amount_yen"] == 69_739_726_000
    assert tax["review_status"] == "reviewed"
    assert tax["sources"] == ["gifu-budget-2026", "gifu-city-budget-2026-statement"]

    total = next(
        record
        for record in records
        if record["id"] == "jp-local-212016-fiscal-2026-total-expenditure"
    )
    assert total["amount_yen"] == 200_680_000_000

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["id"] == "evidence-gifu-city-2026-local-tax"
    )
    assert packet["subject_id"] == tax["id"]
    assert "69,739,726千円" in packet["claims"][0]["statement"]


def test_gifu_city_budget_statement_source_is_registered():
    catalog = load_json(ROOT / "data" / "catalog" / "gifu_city_finance_sources.json")
    ids = {record["id"] for record in catalog["records"]}
    assert "gifu-city-budget-2026-statement" in ids
    assert catalog["updated_at"] == "2026-12-02"


def test_gifu_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-212016-executive-2026-02-24"
    )
    assert term["person_name"] == "柴橋 正直"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2026-02-24"
    assert term["term_end"] == "2030-02-23"
    assert term["election_date"] == "2026-02-01"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "gifu-city-mayor-election-2026-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-gifu-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "81,423票" in election_claim["statement"]
    assert "101,472" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    assert "構成" in start_claim["statement"]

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
        if search["id"] == "manifesto-source-search-gifu-city-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "gifu-city-mayor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False
