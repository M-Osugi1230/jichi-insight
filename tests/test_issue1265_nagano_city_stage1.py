"""Issue #1265: Nagano cluster stage 1 (Nagano City).

Nagano City's municipality record, FY2026 initial-budget
total, FY2024 settlement and the FY2022-FY2024 settlement
indicator set were already registered under Phase 15, so
stage 1 covers only the missing pieces: Mayor Ogiwara
Kenji's current term, the FY2026 city tax, the executive
sources, and the manifesto source search.

Stage 1 also corrects the city's official code. The
Phase 15 registration recorded 202010; the authoritative
code is 202011, as printed in the Ministry of Internal
Affairs and Communications' official code list (Excel
edition of 1 January 2024), implied by the check digit of
the five-digit area code 20201, and consistent with the
corporate number 3000020202011 printed on the city's
official site, the prefecture's own municipal-code list
and e-Stat. Every record that carried the wrong code (the
reviewed package, the Phase 14 source inventory, the
Phase 15 candidate staging file and the Nagano catalog
files) is corrected in this stage; the stage-0 inventory
documents are historical records of the discrepancy and
are not rewritten.

The mayor was re-elected on 2025-10-26 with 78,076 votes
in a term-expiry election, confirmed by the city election
commission's official ballot-count result (the five
candidates sum to the valid-vote total 112,328, with
1,033 invalid votes and a turnout of 37.28 percent), read
through the Wayback Machine capture of the official URL
because the live page has been removed. The current term
runs 2025-11-11 to 2029-11-10: both endpoints are printed
directly in the city's official list of past mayors, and
the end is also stated in the prefectural election
commission's term-expiry list.

The FY2026 city tax (63,693,000 thousand yen) is printed
in Table 1 of Bill No. 1 in the city's FY2026 budget
book; its seven tax items sum to the same figure, and
the twenty-one revenue items sum to the
already-registered general account total 195,220,000
thousand yen. At stage 1 the 2025 election bulletin's
publication format could not be confirmed from the
city's current official site, the search engines, or
the Wayback CDX index of the city's election document
folders (which hold only turnout and ballot-count
files), so the search closed as
no_stable_primary_source_found (no nonexistence claim)
and no promises were created. Stage 3 re-searched the
Wayback CDX index by filename across the city official
domain and identified the bulletin at the official URL
documents/21680/sichokoho.pdf, captured during the
election period, so the search is now source_registered
and 36 promises are registered (see
test_issue1265_nagano_city_stage3.py).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "nagano-city"
MID = "jp-local-202011"
TERM_ID = "jp-local-202011-executive-2025-11-11"
SEARCH_ID = "manifesto-source-search-nagano-city-2025"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_nagano_city_code_corrected() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    # The Phase 15 value 202010 was wrong; the MIC's
    # official code list prints 202011 for Nagano City,
    # and the corporate number on the city's official
    # site is 3000020202011.
    assert municipality["official_code"] == "202011"
    assert municipality["name_ja"] == "長野市"
    assert municipality["data_status"] == "reviewed"

    # The correction reaches every Phase 15 record set.
    for name in (
        "fiscal_records.json",
        "settlement_records.json",
        "evidence_packets.json",
        "settlement_evidence_packets.json",
        "plan_review.json",
    ):
        text = (BASE / name).read_text(encoding="utf-8")
        assert "202010" not in text
        assert "202011" in text


def test_nagano_fy2026_local_tax_added() -> None:
    records = load_json(BASE / "fiscal_records.json")
    assert len(records) == 4
    tax = next(r for r in records if r["id"].endswith("fiscal-2026-local-tax"))
    assert tax["municipality_id"] == MID
    assert tax["metric"] == "local_tax"
    assert tax["stage"] == "initial_budget"
    assert tax["amount_yen"] == 63_693_000_000
    assert tax["sources"] == ["nagano-budget-2026"]
    # The thousand-yen figure comes from Table 1 of the
    # city's official FY2026 budget book; the seven tax
    # items and the twenty-one revenue items were summed
    # against the printed figures.
    assert "63,693,000千円" in tax["note"]
    assert "検算した" in tax["note"]

    packets = load_json(BASE / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == tax["id"])
    claim = next(c for c in packet["claims"] if c["field"] == "amount_yen")
    assert "63,693,000千円" in claim["statement"]


def test_nagano_mayor_term() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    mine = [t for t in terms if t["municipality_id"] == MID]
    assert len(mine) == 1
    term = mine[0]

    assert term["id"] == TERM_ID
    assert term["office"] == "mayor"
    assert term["person_name"] == "荻原 健司"
    assert term["status"] == "current"
    # Both endpoints are printed directly in the city's
    # official list of past mayors.
    assert term["term_start"] == "2025-11-11"
    assert term["term_end"] == "2029-11-10"
    assert term["election_date"] == "2025-10-26"
    # Stage 3 located the 2025 bulletin at the official
    # URL's election-period Wayback capture and connected
    # it to the term.
    assert term["manifesto_source_ids"] == [
        "nagano-city-mayor-election-2025-bulletin"
    ]
    assert len(term["sources"]) == 5

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == TERM_ID)
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The vote count is the city election commission's
    # official final tally, and the candidates sum to the
    # valid-vote total.
    assert "78,076票" in election_claim["statement"]
    assert "112,328票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2029年11月10日" in term_end_claims[0]["statement"]
    assert packet["open_questions"]


def test_nagano_mayor_manifesto_search() -> None:
    # Stage 1 closed the search without a stable source,
    # but stage 3 identified the bulletin at the official
    # URL's election-period Wayback capture, so the search
    # is now source_registered (still no nonexistence
    # claim was ever made).
    searches = load_json(
        "data/entities/executives/manifesto_source_searches.json"
    )
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["confidence"] == "high"
    assert search["manifesto_source_ids_found"] == [
        "nagano-city-mayor-election-2025-bulletin"
    ]
    assert search["nonexistence_claim"] is False
