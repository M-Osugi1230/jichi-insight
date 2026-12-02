"""Issue #1248: Yamanashi cluster stage 1 (Kofu City).

Kofu City's municipality record, FY2026 initial-budget total,
FY2024 settlement and the FY2022-FY2024 settlement indicator
set were already registered under Phase 15, so stage 1 covers
only the missing pieces: Mayor Higuchi Yuichi's current term,
the FY2026 city tax, the executive sources, and the manifesto
source search.

The mayor was re-elected on 2023-01-22 with 56,482 votes in a
term-expiry election. At stage 0 the figure was media-reported
only; it is now confirmed by the city election commission's
official ballot-count page (final tally at 23:32 on election
night; the three candidates sum to the valid-vote total
68,858, with 1,837 invalid votes and a turnout of 46.18
percent), read through the Wayback Machine capture of the
official URL because the renewed city site no longer serves
the page. The current term runs 2023-02-02 to 2027-02-01:
the end is stated directly in the Ministry of Internal
Affairs and Communications' term-expiry survey (Reiwa 8
edition), and the start is a construction from the previous
term's expiry (2023-02-01) stated on the city election
commission's official page, under the Article 259 proviso.

The FY2026 city tax (31,726,983 thousand yen) is printed in
the city's FY2026 initial-budget materials; the twenty-one
revenue items sum to the already-registered general account
total 91,787,060 thousand yen, and the printed 34.57 percent
share agrees. The 2023 election bulletin was issued and
distributed as a newspaper insert on 2023-01-19, and the city
announced it would post the bulletin on its website, but no
bulletin PDF is linked from the archived captures of the
official election page and none appears in the archived
records of the commission's document folder, so the search
closed as no_stable_primary_source_found (no nonexistence
claim) and no promises were created.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "kofu-city"
MID = "jp-local-192015"
TERM_ID = "jp-local-192015-executive-2023-02-02"
SEARCH_ID = "manifesto-source-search-kofu-city-2023"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_kofu_city_identity_was_already_registered() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    # The official code is cross-checked against the corporate
    # number 1000020192015 printed on the city's official site.
    assert municipality["official_code"] == "192015"
    assert municipality["name_ja"] == "甲府市"
    # Stage 1 does not touch the Phase 15 municipality record.
    assert municipality["data_status"] == "reviewed"


def test_kofu_fy2026_local_tax_added() -> None:
    records = load_json(BASE / "fiscal_records.json")
    assert len(records) == 4
    tax = next(r for r in records if r["id"].endswith("fiscal-2026-local-tax"))
    assert tax["municipality_id"] == MID
    assert tax["metric"] == "local_tax"
    assert tax["stage"] == "initial_budget"
    assert tax["amount_yen"] == 31_726_983_000
    assert tax["sources"] == ["kofu-budget-2026"]
    # The thousand-yen figure comes from the city's official
    # FY2026 initial-budget materials; the twenty-one revenue
    # items sum to the registered general account total.
    assert "31,726,983千円" in tax["note"]
    assert "検算済み" in tax["note"]

    packets = load_json(BASE / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == tax["id"])
    claim = next(c for c in packet["claims"] if c["field"] == "amount_yen")
    assert "31,726,983千円" in claim["statement"]


def test_kofu_mayor_term() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    mine = [t for t in terms if t["municipality_id"] == MID]
    assert len(mine) == 1
    term = mine[0]

    assert term["id"] == TERM_ID
    assert term["office"] == "mayor"
    assert term["person_name"] == "樋口 雄一"
    assert term["status"] == "current"
    # The start is a construction from the previous term's
    # expiry (2023-02-01) stated on the city election
    # commission's official page, under the Article 259
    # proviso.
    assert term["term_start"] == "2023-02-02"
    # The end is stated directly in the MIC's term-expiry
    # survey (Reiwa 8 edition).
    assert term["term_end"] == "2027-02-01"
    assert term["election_date"] == "2023-01-22"
    # The 2023 bulletin could not be stably located, so no
    # manifesto source is connected to the term.
    assert term["manifesto_source_ids"] == []
    assert len(term["sources"]) == 4

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == TERM_ID)
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The vote count is the city election commission's official
    # final tally, and the candidates sum to the valid-vote
    # total.
    assert "56,482票" in election_claim["statement"]
    assert "68,858票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2027年2月1日" in term_end_claims[0]["statement"]
    # The start date is a construction; the open questions
    # record that no official document printing the start day
    # itself has been located.
    assert packet["open_questions"]


def test_kofu_mayor_manifesto_search() -> None:
    # The bulletin was issued on paper, but no stable primary
    # web source survives, so the search closed without a
    # nonexistence claim and no promises were created.
    searches = load_json(
        "data/entities/executives/manifesto_source_searches.json"
    )
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["confidence"] == "medium"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
