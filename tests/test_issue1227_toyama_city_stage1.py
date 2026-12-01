"""Issue #1227: Toyama cluster stage 1 (Toyama City).

Toyama City's municipality record, FY2026 initial-budget
total, FY2024 settlement and the FY2022-FY2024 settlement
indicator set were already registered under Phase 15, so
stage 1 covers only the missing pieces: Mayor Fujii
Hirohisa's current term, the FY2026 local tax, the executive
sources, and the initial manifesto source search.

The mayor was re-elected on 2025-04-20 with 106,515 votes in
a term-expiry election (city election commission's official
ballot-count table; the opponent received 34,536 votes and
the turnout was 42.96 percent). The current term runs
2025-04-24 to 2029-04-23: the start is stated directly by
the mayor himself in the city's official press conference
record of 2025-04-21 ("my term starts on April 24"), the
previous term's expiry (2025-04-23) is stated by the mayor
in the record of 2025-02-20, and the current expiry follows
the Article 259 proviso chain from that stated expiry; the
cross-check against a printed term-expiry list stays an open
question.

The FY2026 local tax (81,555,167 thousand yen) is printed in
the city's FY2026 initial-budget press materials; it
cross-checks against the already-registered general account
total 199,776,107 thousand yen (40.8 percent share, as
printed) and against the previous year's figure (102.4
percent). At stage 1 the 2025 election bulletin could not be
located from the city's current official site, so the search
record stayed follow_up_required; at stage 3 the bulletin
was found on the city's current official site and the search
closed as source_registered
(see test_issue1227_toyama_city_stage3.py).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "toyama-city"
MID = "jp-local-162019"
TERM_ID = "jp-local-162019-executive-2025-04-24"
SEARCH_ID = "manifesto-source-search-toyama-city-2025"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_toyama_city_identity_was_already_registered() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "162019"
    assert municipality["name_ja"] == "富山市"
    # Stage 1 does not touch the Phase 15 municipality record.
    assert municipality["data_status"] == "reviewed"


def test_toyama_fy2026_local_tax_added() -> None:
    records = load_json(BASE / "fiscal_records.json")
    assert len(records) == 4
    tax = next(r for r in records if r["id"].endswith("fiscal-2026-local-tax"))
    assert tax["municipality_id"] == MID
    assert tax["metric"] == "local_tax"
    assert tax["stage"] == "initial_budget"
    assert tax["amount_yen"] == 81_555_167_000
    assert tax["sources"] == ["toyama-budget-2026"]
    # The thousand-yen figure comes from the city's official
    # budget press materials and was cross-checked against the
    # registered general account total and the previous year.
    assert "81,555,167千円" in tax["note"]
    assert "検算済み" in tax["note"]

    packets = load_json(BASE / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == tax["id"])
    claim = next(c for c in packet["claims"] if c["field"] == "amount_yen")
    assert "81,555,167千円" in claim["statement"]


def test_toyama_mayor_term() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    mine = [t for t in terms if t["municipality_id"] == MID]
    assert len(mine) == 1
    term = mine[0]

    assert term["id"] == TERM_ID
    assert term["office"] == "mayor"
    assert term["person_name"] == "藤井 裕久"
    assert term["status"] == "current"
    # The start is the mayor's own statement in the city's
    # official press conference record, not a construction.
    assert term["term_start"] == "2025-04-24"
    # The end follows the Article 259 proviso chain from the
    # previous expiry (2025-04-23) stated by the mayor in the
    # 2025-02-20 record.
    assert term["term_end"] == "2029-04-23"
    assert term["election_date"] == "2025-04-20"
    # Stage 3 registered the 2025 bulletin and connected it.
    assert term["manifesto_source_ids"] == [
        "toyama-city-mayor-election-2025-bulletin"
    ]
    assert len(term["sources"]) == 5

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == TERM_ID)
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    assert "106,515票" in election_claim["statement"]
    start_claim = next(c for c in packet["claims"] if c["field"] == "term_start")
    assert "4月24日から" in start_claim["statement"]
    # The cross-check against a printed term-expiry list is
    # still outstanding.
    assert packet["open_questions"]


def test_toyama_mayor_manifesto_search() -> None:
    # Stage 1 left the search follow_up_required; stage 3 found
    # the 2025 bulletin on the city's current official site and
    # closed the search as source_registered.
    searches = load_json(
        "data/entities/executives/manifesto_source_searches.json"
    )
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "toyama-city-mayor-election-2025-bulletin"
    ]
    assert search["nonexistence_claim"] is False
