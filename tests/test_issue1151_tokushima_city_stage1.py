"""Issue #1151: Tokushima cluster stage 1 (Tokushima City).

Tokushima City's FY2022-FY2024 ordinary-account settlements,
the FY2026 initial-budget total and the FY2024 general-account
settlement were already registered under Phase 15 / the
fiscal-detail expansion programme (Issue #691), so stage 1
covers only the registration of Mayor Endo Akiyoshi's current
term (his second term in total, won in the 2024-04-07 mayoral
election), the initial manifesto source search, and the
addition of the FY2026 local tax, whose printed figure in the
official budget explanation book (43,863,412 thousand yen)
cross-checks against the mayor's press-conference annex and
sums with the other revenue items to the enacted total.

The term end (2028-04-17) is stated directly in the Tokushima
Prefectural Election Commission's official term-expiry list
(2026-01-01 edition: Tokushima City mayor R10.4.17), so it is
not a calculated value. The election bulletin itself was not
registered at stage 1: the city election commission's official
election record (令和6年度徳島市長選挙結果調) reprints the
bulletin (pages 32-33), but the reprint is image-only and its
candidate panels have not yet been visually verified, so the
search is recorded as follow_up_required for the full stage-3
search; no nonexistence is claimed.  At stage 3 (Issue #1167)
the reprint was visually verified and the reproduced bulletin
was registered as the primary source (the Kawasaki precedent),
so the assertions below now reflect the stage-3 state.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/reviewed/tokushima-city"
MID = "jp-local-362018"
TERM_ID = "jp-local-362018-executive-2024-04-18"
SEARCH_ID = "manifesto-source-search-tokushima-city-2024"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_tokushima_city_identity() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "362018"
    assert municipality["name_ja"] == "徳島市"
    assert municipality["municipality_type"] == "city"
    assert municipality["data_status"] == "reviewed"


def test_tokushima_settlements_were_already_registered() -> None:
    # Stage 1 does not touch the Phase 15 / Issue #691 settlements.
    records = load_json(BASE / "settlement_records.json")
    assert len(records) == 51
    assert {record["fiscal_year"] for record in records} == {2022, 2023, 2024}
    packets = load_json(BASE / "settlement_evidence_packets.json")
    assert {packet["subject_id"] for packet in packets} == {
        record["id"] for record in records
    }


def test_tokushima_fy2026_local_tax_added() -> None:
    records = {r["id"]: r for r in load_json(BASE / "fiscal_records.json")}
    packets = load_json(BASE / "evidence_packets.json")
    assert {p["subject_id"] for p in packets} == set(records)

    # The FY2026 initial-budget total was already registered under
    # Phase 15 and is unchanged.
    total = records["jp-local-362018-fiscal-2026-total-expenditure"]
    assert total["amount_yen"] == 123_140_000_000

    # The FY2026 local tax was missing and is added. The budget
    # explanation book prints the city tax as 43,863,412 thousand
    # yen (previous year 43,246,172 thousand yen, +617,240), the
    # mayor's press-conference annex prints the same figure, and
    # the revenue items sum to the general-account total
    # 123,140,000 thousand yen. Bill No. 1 passed as proposed
    # (原案可決, 2026-03-24), so the printed proposal value is
    # the enacted value.
    local_tax = records["jp-local-362018-fiscal-2026-local-tax"]
    assert local_tax["stage"] == "initial_budget"
    assert local_tax["metric"] == "local_tax"
    assert local_tax["amount_yen"] == 43_863_412_000
    assert local_tax["sources"] == ["tokushima-budget-2026"]
    assert "原案可決" in local_tax["note"]


def test_tokushima_mayor_term_and_votes() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["person_name"] == "遠藤 彰良"
    # The term start is recorded in the city's official magazine
    # (the new mayor's first attendance at city hall on the
    # morning of 2024-04-18).
    assert term["term_start"] == "2024-04-18"
    # The end is stated directly in the Tokushima Prefectural
    # Election Commission's term-expiry list (2026-01-01 edition:
    # Tokushima City mayor R10.4.17); it is not a calculation.
    assert term["term_end"] == "2028-04-17"
    assert term["election_date"] == "2024-04-07"
    # The bulletin was not registered as a primary source at
    # stage 1; at stage 3 (Issue #1167) the reproduced bulletin
    # in the commission's official record was visually verified
    # and registered, and is now connected to the term.
    assert term["manifesto_source_ids"] == [
        "tokushima-city-mayor-election-2024-bulletin"
    ]
    assert len([t for t in terms if t["municipality_id"] == MID]) == 1

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    claims = {claim["field"]: claim for claim in packet["claims"]}
    # The vote count has no field on the term record; it is kept
    # in the evidence packet (48,292 votes in the 2024 election
    # per the city election commission's official result; the two
    # candidates' votes sum to the valid-vote total 83,510,
    # cross-checked in the commission's official election record).
    assert "48,292票" in claims["election_date"]["statement"]
    assert "83,510" in claims["election_date"]["statement"]
    assert claims["term_end"]["source_ids"] == [
        "tokushima-pref-mayor-term-expiry-list"
    ]
    assert packet["open_questions"]


def test_tokushima_manifesto_search_registered() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    # Stage 1 was the initial search (follow_up_required). The
    # full stage-3 search (Issue #1167) visually verified the
    # reprint in the commission's official record, re-checked the
    # current pages and enumerated the Wayback Machine captures;
    # the reproduced bulletin was adopted as the primary source
    # (the Kawasaki precedent) and the search is now closed as
    # source_registered.
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "tokushima-city-mayor-election-2024-bulletin"
    ]
    assert search["nonexistence_claim"] is False
    assert "結果調" in search["review_note"]

    catalog = load_json("data/catalog/executive_sources.json")
    record = next(
        r
        for r in catalog["records"]
        if r["id"] == "tokushima-city-mayor-election-2024-record"
    )
    assert "83,510" in record["notes"]

    packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == SEARCH_ID)
    assert packet["review_status"] == "reviewed"
    assert packet["open_questions"]
