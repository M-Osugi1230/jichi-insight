"""Issue #1247: Fukui cluster stage 1 (Fukui City).

Fukui City's municipality record, FY2026 initial-budget
total, FY2024 settlement and the FY2022-FY2024 settlement
indicator set were already registered under Phase 15, so
stage 1 covers only the missing pieces: Mayor Saigyo
Shigeru's current term, the FY2026 local tax, the executive
sources, and the initial manifesto source search.

The mayor was elected on 2023-12-10 with 44,218 votes in a
term-expiry election (prefectural election commission's
official election result report; the opponent received
41,895 votes, the two summing to the valid-vote total
86,113, with 903 invalid votes and a turnout of 41.16
percent). The current term runs 2023-12-23 to 2027-12-22:
the end is stated directly in the prefectural election
commission's term-expiry list, and the start is a
construction from the previous term's expiry (2023-12-22),
recorded as such in the evidence packet.

The FY2026 local tax (48,212,000 thousand yen) is printed in
the city's official FY2026 budget statement volume, both in
the general-account revenue summary and in the tax-by-tax
comparison table, whose six tax items sum to the same
figure; the revenue items sum to the already-registered
general account total 137,700,000 thousand yen. The
publication format of the 2023 election bulletin could not
be confirmed at stage 1, so the search record started as
no_stable_primary_source_found (no nonexistence claim);
stage 3 located the bulletin reproduced in the city election
commission's official election record and registered it
(source_registered, six promises; see the stage-3 test).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "fukui-city"
MID = "jp-local-182010"
TERM_ID = "jp-local-182010-executive-2023-12-23"
SEARCH_ID = "manifesto-source-search-fukui-city-2023"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_fukui_city_identity_was_already_registered() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "182010"
    assert municipality["name_ja"] == "福井市"
    # Stage 1 does not touch the Phase 15 municipality record.
    assert municipality["data_status"] == "reviewed"


def test_fukui_fy2026_local_tax_added() -> None:
    records = load_json(BASE / "fiscal_records.json")
    assert len(records) == 4
    tax = next(r for r in records if r["id"].endswith("fiscal-2026-local-tax"))
    assert tax["municipality_id"] == MID
    assert tax["metric"] == "local_tax"
    assert tax["stage"] == "initial_budget"
    assert tax["amount_yen"] == 48_212_000_000
    assert tax["sources"] == [
        "fukui-budget-2026",
        "fukui-city-budget-2026-statement",
    ]
    # The thousand-yen figure comes from the city's official
    # budget statement volume and was cross-checked between
    # its two tables and against the registered total.
    assert "48,212,000千円" in tax["note"]
    assert "検算済み" in tax["note"]

    packets = load_json(BASE / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == tax["id"])
    claim = next(c for c in packet["claims"] if c["field"] == "amount_yen")
    assert "48,212,000千円" in claim["statement"]


def test_fukui_mayor_term() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    mine = [t for t in terms if t["municipality_id"] == MID]
    assert len(mine) == 1
    term = mine[0]

    assert term["id"] == TERM_ID
    assert term["office"] == "mayor"
    assert term["person_name"] == "西行 茂"
    assert term["status"] == "current"
    # The start is a construction from the previous term's
    # expiry in a term-expiry election; the end is printed in
    # the prefectural commission's term-expiry list.
    assert term["term_start"] == "2023-12-23"
    assert term["term_end"] == "2027-12-22"
    assert term["election_date"] == "2023-12-10"
    # The 2023 bulletin was located and connected at stage 3
    # (reproduced in the election commission's official record).
    assert term["manifesto_source_ids"] == [
        "fukui-city-mayor-election-2023-bulletin"
    ]
    assert len(term["sources"]) == 4

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == TERM_ID)
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    assert "44,218票" in election_claim["statement"]
    assert "86,113票" in election_claim["statement"]
    end_claim = next(c for c in packet["claims"] if c["field"] == "term_end")
    assert "2027年12月22日" in end_claim["statement"]
    assert packet["open_questions"]


def test_fukui_mayor_manifesto_search() -> None:
    # The bulletin's publication format could not be confirmed
    # from the city's current site, search engines, or the
    # Wayback CDX index at stage 1; at stage 3 the bulletin was
    # found reproduced in the election commission's official
    # election record and registered. No nonexistence claim.
    searches = load_json(
        "data/entities/executives/manifesto_source_searches.json"
    )
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "fukui-city-mayor-election-2023-bulletin"
    ]
    assert search["nonexistence_claim"] is False
