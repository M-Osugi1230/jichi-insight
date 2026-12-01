"""Issue #1208: Gunma cluster stage 1 (Maebashi City).

Maebashi City's municipality record, FY2026 initial-budget
total, FY2024 settlement and the settlement indicator set were
already registered under Phase 15, so stage 1 covers only the
missing pieces: Mayor Ogawa Akira's two terms, the FY2026
local tax, the executive sources, and the initial manifesto
source search for the current term.

The mayor was first elected on 2024-02-04 in a term-expiry
election and took office on 2024-02-28 (the day after the
predecessor's expiry, Article 259 proviso; the Gunma Mayors'
Association roster states the date directly). She resigned
effective 2025-11-27 and was re-elected in the snap election
of 2026-01-12 with 62,893.536 votes (including
proportional-allocation fractions, as printed in the city's
official newsletter "広報まえばし令和8年2月号"), so the first
term is registered as completed and the current term runs to
the original expiry 2028-02-27 under Article 259-2, which the
newsletter states directly ("任期は令和10年2月27日まで").

The current term's start is registered as 2026-01-13: no
official document printing the start day was located, but the
city newsletter places the certificate ceremony on
2026-01-13 and a wire report attributed a "from the 13th"
explanation to the city. The first day at the office
(2026-01-14, per press reports) is not the legal start and
was not adopted; the packet records the reasoning and keeps
the printed-official-document confirmation as an open
question. The 2024 vote
counts (Ogawa 60,486, Yamamoto 46,387) remain press-reported
values pending the city election commission's official ballot
report.

The FY2026 local tax (57,467,368 thousand yen) is printed in
Table 2 of the city's FY2026 initial-budget materials; the 22
revenue items sum to the already-registered general account
total 161,841,682 thousand yen, and the mayor's rounded
summary figure was not used. At stage 1 neither the 2026 nor
the 2024 election bulletin could be located from the city's
current official pages, so the search record stayed
follow_up_required; at stage 3 the 2026 bulletin was found on
the city's current official site and the search closed as
source_registered (see test_issue1208_maebashi_city_stage3.py).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "maebashi-city"
MID = "jp-local-102016"
TERM1_ID = "jp-local-102016-executive-2024-02-28"
TERM2_ID = "jp-local-102016-executive-2026-01-13"
SEARCH_ID = "manifesto-source-search-maebashi-city-2026"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_maebashi_city_identity_was_already_registered() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "102016"
    assert municipality["name_ja"] == "前橋市"
    # Stage 1 does not touch the Phase 15 municipality record.
    assert municipality["data_status"] == "reviewed"


def test_maebashi_fy2026_local_tax_added() -> None:
    records = load_json(BASE / "fiscal_records.json")
    assert len(records) == 4
    tax = next(r for r in records if r["id"].endswith("fiscal-2026-local-tax"))
    assert tax["municipality_id"] == MID
    assert tax["metric"] == "local_tax"
    assert tax["stage"] == "initial_budget"
    assert tax["amount_yen"] == 57_467_368_000
    assert tax["sources"] == ["maebashi-budget-2026"]
    # The thousand-yen figure comes from Table 2 of the budget
    # materials, not from the mayor's rounded summary.
    assert "57,467,368千円" in tax["note"]
    assert "検算" in tax["note"]

    packets = load_json(BASE / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == tax["id"])
    claim = next(c for c in packet["claims"] if c["field"] == "amount_yen")
    assert "57,467,368千円" in claim["statement"]


def test_maebashi_mayor_terms() -> None:
    terms = load_json(
        "data/entities/executives/executive_terms.json"
    )
    mine = [t for t in terms if t["municipality_id"] == MID]
    assert len(mine) == 2
    first = next(t for t in mine if t["id"] == TERM1_ID)
    current = next(t for t in mine if t["id"] == TERM2_ID)

    assert first["person_name"] == "小川 晶"
    assert first["status"] == "completed"
    assert first["term_start"] == "2024-02-28"
    # The first term ended with the resignation, not at the
    # original 2028-02-27 expiry.
    assert first["term_end"] == "2025-11-27"
    assert first["election_date"] == "2024-02-04"
    assert first["manifesto_source_ids"] == []

    assert current["person_name"] == "小川 晶"
    assert current["status"] == "current"
    assert current["term_start"] == "2026-01-13"
    # The current term is the residue of the 2024 cycle under
    # Article 259-2; the expiry is stated directly in the
    # city's official newsletter.
    assert current["term_end"] == "2028-02-27"
    assert current["election_date"] == "2026-01-12"
    # Stage 3 registered the 2026 bulletin and connected it.
    assert current["manifesto_source_ids"] == [
        "maebashi-city-mayor-election-2026-bulletin"
    ]

    packets = load_json("data/entities/executives/evidence_packets.json")
    first_packet = next(p for p in packets if p["subject_id"] == TERM1_ID)
    first_election = next(
        c for c in first_packet["claims"] if c["field"] == "election_date"
    )
    # The 2024 votes are press-reported values and are labelled
    # as such in the packet.
    assert "60,486票" in first_election["statement"]
    assert "報道値" in first_election["statement"]

    current_packet = next(p for p in packets if p["subject_id"] == TERM2_ID)
    election_claim = next(
        c for c in current_packet["claims"] if c["field"] == "election_date"
    )
    # The 2026 votes are printed in the city's official
    # newsletter, including the allocation fractions.
    assert "62,893.536票" in election_claim["statement"]
    end_claim = next(
        c for c in current_packet["claims"] if c["field"] == "term_end"
    )
    assert "2028年2月27日" in end_claim["statement"]
    start_claim = next(
        c for c in current_packet["claims"] if c["field"] == "term_start"
    )
    # The start is registered as a constructed value, with the
    # alternative (the 13th) on the record.
    assert "構成値" in start_claim["statement"]
    assert "13日" in start_claim["statement"]
    assert current_packet["open_questions"]


def test_maebashi_manifesto_search_closed_at_stage3() -> None:
    # Stage 1 left the search follow_up_required; stage 3 found
    # the 2026 bulletin on the city's current official site and
    # closed the search as source_registered.
    searches = load_json(
        "data/entities/executives/manifesto_source_searches.json"
    )
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM2_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "maebashi-city-mayor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False
