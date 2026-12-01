"""Issue #1188: Ibaraki cluster stage 1 (Mito City).

Mito City was already reviewed_complete under Phase 15 (the
FY2026 initial-budget total, the FY2024 settlement totals, the
FY2022-FY2024 ordinary-account settlements and the plan review
are registered); stage 1 adds only what was missing: Mayor
Takahashi Yasushi's current term and the FY2026 local tax.

The mayor's term end (2027-05-28) and fourth term are stated
directly in the Ibaraki Prefectural Government's official list
of municipal executives (as of 2026-11-01); the term start
(2023-05-29) is constructed as the day after the previous
term's expiry. The vote count (Takahashi 67,194, Ouchi 24,788)
was initially carried only as the agreeing figure of two major
newspaper reports, because the city election commission's own
results document could not be located at stage 1. A 2026-12-02
recheck located the city's official results page (the
投・開票状況 page, still live), whose final count table prints
the same figures plus 2,294 invalid ballots; the evidence
packet now treats the count as officially confirmed with that
page as the primary source. The 2023 election bulletin could
not be located on the current official pages either, so the
manifesto search is recorded as follow_up_required for the
full stage-3 search and no promises are created.

Stage 3 (a later change) closed both open points: the
bulletin original was identified as a Wayback Machine capture
of the city's official PDF and three promises were registered,
and the city's official results page was confirmed to exist on
the current official site (the vote count itself was still not
registered anywhere). The assertions below reflect that
post-stage-3 state where they concern the search and the term's
manifesto sources.

The FY2026 local tax (46,137,000 thousand yen) is printed in
the city's official budget overview; its seven breakdown items
sum exactly to the printed total, and the revenue total agrees
with the already-registered general-account total.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/reviewed/mito-city"
MID = "jp-local-082015"
TERM_ID = "jp-local-082015-executive-2023-05-29"
SEARCH_ID = "manifesto-source-search-mito-city-2023"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_mito_city_identity() -> None:
    municipality = load_json(BASE / "municipality.json")
    assert municipality["id"] == MID
    # The official code is 082015 (the 082019 in the work order
    # exists nowhere in this repository).
    assert municipality["official_code"] == "082015"
    assert municipality["name_ja"] == "水戸市"
    assert municipality["municipality_type"] == "core_city"
    assert municipality["data_status"] == "reviewed"


def test_mito_settlements_were_already_registered() -> None:
    # Stage 1 does not touch the Phase 15 / Issue #691 settlements.
    records = load_json(BASE / "settlement_records.json")
    assert len(records) == 51
    assert {record["fiscal_year"] for record in records} == {2022, 2023, 2024}
    packets = load_json(BASE / "settlement_evidence_packets.json")
    assert {packet["subject_id"] for packet in packets} == {
        record["id"] for record in records
    }


def test_mito_fy2026_local_tax_added() -> None:
    records = {r["id"]: r for r in load_json(BASE / "fiscal_records.json")}
    packets = load_json(BASE / "evidence_packets.json")
    assert {p["subject_id"] for p in packets} == set(records)

    # The FY2026 initial-budget total was already registered
    # under Phase 15 and is unchanged.
    total = records["jp-local-082015-fiscal-2026-total-expenditure"]
    assert total["amount_yen"] == 130_814_000_000

    # The FY2026 local tax was missing and is added. The city's
    # official budget overview prints the city tax as
    # 46,137,000 thousand yen, and its seven breakdown items
    # (citizen tax 23,884,197; fixed asset tax 17,588,278;
    # light vehicle tax 792,816; tobacco tax 2,099,916; bathing
    # tax 15,480; city planning tax 1,746,958; former-law tax
    # 9,355) sum exactly to that printed total. Bill No. 26
    # passed as proposed (原案可決, 2026-03-18), so the printed
    # proposal value is the enacted value.
    local_tax = records["jp-local-082015-fiscal-2026-local-tax"]
    assert local_tax["stage"] == "initial_budget"
    assert local_tax["metric"] == "local_tax"
    assert local_tax["amount_yen"] == 46_137_000_000
    assert local_tax["sources"] == ["mito-budget-2026"]
    assert "原案可決" in local_tax["note"]
    assert "検算済み" in local_tax["note"]


def test_mito_mayor_term_and_votes() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["person_name"] == "高橋 靖"
    assert term["term_start"] == "2023-05-29"
    # The end is stated directly in the Ibaraki Prefectural
    # Government's official list of municipal executives (as of
    # 2026-11-01: Mito mayor R9.5.28, fourth term); it is not a
    # calculation.
    assert term["term_end"] == "2027-05-28"
    assert term["election_date"] == "2023-04-23"
    # Stage 1 connected no manifesto source; stage 3 located
    # the bulletin (a Wayback Machine capture of the city's
    # official PDF) and connected it to the term.
    assert term["manifesto_source_ids"] == [
        "mito-city-mayor-election-2023-bulletin"
    ]
    assert len([t for t in terms if t["municipality_id"] == MID]) == 1

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    claims = {claim["field"]: claim for claim in packet["claims"]}
    # The vote count has no field on the term record; it is kept
    # in the evidence packet. Stage 1 carried it as the agreeing
    # figure of two newspaper reports; the 2026-12-02 recheck
    # located the city's official results page, so the packet
    # now records it as officially confirmed (the valid-vote
    # checksum against the candidate figures passes; the printed
    # turnout differs by one ballot, as recorded in the packet).
    assert "67,194票" in claims["election_date"]["statement"]
    assert "公式確定値" in claims["election_date"]["statement"]
    assert claims["election_date"]["source_ids"][0] == (
        "mito-city-mayor-election-2023-results"
    )
    assert claims["term_end"]["source_ids"] == ["mito-mayor-term-expiry-list"]
    assert packet["open_questions"]


def test_mito_manifesto_search_registered() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    # Stage 1 was the initial search (follow_up_required). The
    # stage-3 full search identified the bulletin as a Wayback
    # Machine capture of the city's official PDF (digest-matched
    # against the go2senkyo copy), so the search is now closed
    # as source_registered. No nonexistence was ever claimed.
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "mito-city-mayor-election-2023-bulletin"
    ]
    assert search["nonexistence_claim"] is False
    assert search["confidence"] == "high"

    catalog = load_json("data/catalog/executive_sources.json")
    record = next(
        r for r in catalog["records"] if r["id"] == "mito-mayor-term-expiry-list"
    )
    assert "2027年5月28日" in record["notes"]

    packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == SEARCH_ID)
    assert packet["review_status"] == "reviewed"
    assert packet["open_questions"]
