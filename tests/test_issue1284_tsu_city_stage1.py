"""Issue #1284: Mie cluster stage 1 (Tsu City).

Tsu City's municipality record, FY2026 initial-budget
total, FY2024 settlement and the FY2022-FY2024 settlement
indicator set were already registered under Phase 15, so
stage 1 covers only the missing pieces: Mayor Maeba
Yasuyuki's current term, the FY2026 local tax, the
executive sources, and the initial manifesto source
search.

The mayor was elected on 2023-04-23 with 57,505 votes in a
term-expiry election (city election commission's official
result page; the opponent received 10,041 votes, the two
summing to the valid-vote total 67,546, with 2,479 invalid
votes and a turnout of 31.69 percent). The current term
runs 2023-04-26 to 2027-04-25: the end is stated directly
in the prefectural election commission's election-schedule
list (as of 2026-12-04), and the start is a construction
from the previous term's expiry (2023-04-25), recorded as
such in the evidence packet. The construction carried in
the stage-0 inventory (2023-04-25 to 2027-04-24) differs
by one day from the commission's printed expiry and was
not adopted.

The FY2026 local tax (43,929,473 thousand yen) is printed
to the thousand yen in the text of the city's official
FY2026 initial-budget outline, and the revenue total
agrees with the already-registered general account total
124,187,000 thousand yen. The web publication of the 2023
election bulletin could not be confirmed at stage 1, so
the search record is no_stable_primary_source_found (no
nonexistence claim); stage 3 re-checks the city election
commission's publications.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "tsu-city"
MID = "jp-local-242012"
TERM_ID = "jp-local-242012-executive-2023-04-26"
SEARCH_ID = "manifesto-source-search-tsu-city-2023"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_tsu_city_identity_was_already_registered() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "242012"
    assert municipality["name_ja"] == "津市"
    # Stage 1 does not touch the Phase 15 municipality record.
    assert municipality["data_status"] == "reviewed"


def test_tsu_fy2026_local_tax_added() -> None:
    records = load_json(BASE / "fiscal_records.json")
    assert len(records) == 4
    tax = next(r for r in records if r["id"].endswith("fiscal-2026-local-tax"))
    assert tax["municipality_id"] == MID
    assert tax["metric"] == "local_tax"
    assert tax["stage"] == "initial_budget"
    assert tax["amount_yen"] == 43_929_473_000
    assert tax["sources"] == [
        "tsu-budget-2026",
        "tsu-budget-2026-overview-document",
    ]
    # The thousand-yen figure is printed in the text of the
    # city's official budget outline and agrees with the
    # registered general account total.
    assert "43,929,473千円" in tax["note"]

    packets = load_json(BASE / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == tax["id"])
    claim = next(c for c in packet["claims"] if c["field"] == "amount_yen")
    assert "43,929,473千円" in claim["statement"]


def test_tsu_mayor_term() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    mine = [t for t in terms if t["municipality_id"] == MID]
    assert len(mine) == 1
    term = mine[0]

    assert term["id"] == TERM_ID
    assert term["office"] == "mayor"
    assert term["person_name"] == "前葉 泰幸"
    assert term["status"] == "current"
    # The end is printed in the prefectural commission's
    # schedule list; the start is a construction from the
    # previous term's expiry in a term-expiry election.
    assert term["term_start"] == "2023-04-26"
    assert term["term_end"] == "2027-04-25"
    assert term["election_date"] == "2023-04-23"
    # The 2023 bulletin could not be confirmed on the web at
    # stage 1, so nothing is connected yet.
    assert term["manifesto_source_ids"] == []
    assert len(term["sources"]) == 3

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == TERM_ID)
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    assert "57,505票" in election_claim["statement"]
    assert "67,546票" in election_claim["statement"]
    end_claim = next(c for c in packet["claims"] if c["field"] == "term_end")
    assert "2027年4月25日" in end_claim["statement"]
    assert packet["open_questions"]


def test_tsu_mayor_manifesto_search() -> None:
    # The bulletin's web publication could not be confirmed
    # from the city's current site at stage 1; no
    # nonexistence claim is made.
    searches = load_json(
        "data/entities/executives/manifesto_source_searches.json"
    )
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
