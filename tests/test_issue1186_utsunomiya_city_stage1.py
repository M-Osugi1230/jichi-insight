"""Issue #1186: Tochigi cluster stage 1 (Utsunomiya City).

Utsunomiya City's municipality record, FY2022-FY2024
ordinary-account settlements, the FY2026 initial-budget total
and the FY2024 settlement were already registered under
Phase 15 / the fiscal-detail expansion programme, so stage 1
covers only the missing pieces: Mayor Sato Eiichi's current
term, the FY2026 total revenue and local tax, the executive
sources, and the initial manifesto source search.

The mayor's term end (2028-11-27) is stated directly in the
city election commission's official upcoming-elections table
（令和10年11月27日）, so it is not a calculated value. The term
start (2024-11-28) follows the four-year cycle from the first
inauguration date (2004-11-28) printed in the city's official
list of past mayors and in the city statistics volume, and the
two values agree exactly. The 2024-11-17 election result
(85,860 votes) is taken from the city election commission's
official vote-count page, which has been removed from the
current site; the Wayback Machine capture of 2024-12-02 is
used and the four candidates' votes sum to 160,630.

The FY2026 local tax (103,793,000 thousand yen) is printed in
the official budget outline （当初予算案の大綱）; its eight tax
items sum exactly to the printed city-tax figure, and Bill
No. 18 passed as proposed on 2026-03-24, so the printed
proposal value is the enacted value.

The election bulletin was published as an official city PDF
but returns 404 on the current site; three Wayback Machine
captures of the PDF share one digest, so the capture is
registered as the primary source with its SHA-256 digest.
Its candidate panels are image-only, so promise registration
is a later stage.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/reviewed/utsunomiya-city"
MID = "jp-local-092011"
TERM_ID = "jp-local-092011-executive-2024-11-28"
SEARCH_ID = "manifesto-source-search-utsunomiya-city-2024"
BULLETIN = "utsunomiya-city-mayor-election-2024-bulletin"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_utsunomiya_city_identity() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "092011"
    assert municipality["name_ja"] == "宇都宮市"
    assert municipality["municipality_type"] == "core_city"
    assert municipality["data_status"] == "reviewed"


def test_utsunomiya_settlements_were_already_registered() -> None:
    # Stage 1 does not touch the Phase 15 settlements.
    records = load_json(BASE / "settlement_records.json")
    assert len(records) == 51
    assert {record["fiscal_year"] for record in records} == {2022, 2023, 2024}
    packets = load_json(BASE / "settlement_evidence_packets.json")
    assert {packet["subject_id"] for packet in packets} == {
        record["id"] for record in records
    }


def test_utsunomiya_fy2026_revenue_and_local_tax_added() -> None:
    records = {r["id"]: r for r in load_json(BASE / "fiscal_records.json")}
    packets = load_json(BASE / "evidence_packets.json")
    assert {p["subject_id"] for p in packets} == set(records)

    # The FY2026 initial-budget total was already registered
    # under Phase 15 as total expenditure and is unchanged.
    total = records["jp-local-092011-fiscal-2026-total-expenditure"]
    assert total["amount_yen"] == 246_550_000_000

    # The FY2026 total revenue and local tax were missing and
    # are added from the official budget outline. The eight tax
    # items sum to the printed city-tax figure 103,793,000
    # thousand yen, and Bill No. 18 passed as proposed
    # (原案可決, 2026-03-24), so the printed proposal values
    # are the enacted values.
    revenue = records["jp-local-092011-fiscal-2026-total-revenue"]
    assert revenue["stage"] == "initial_budget"
    assert revenue["metric"] == "total_revenue"
    assert revenue["amount_yen"] == 246_550_000_000
    local_tax = records["jp-local-092011-fiscal-2026-local-tax"]
    assert local_tax["stage"] == "initial_budget"
    assert local_tax["metric"] == "local_tax"
    assert local_tax["amount_yen"] == 103_793_000_000
    assert local_tax["sources"] == [
        "utsunomiya-budget-2026-outline",
        "utsunomiya-budget-2026-enactment",
    ]
    assert "原案可決" in local_tax["note"]
    assert "検算済み" in local_tax["note"]


def test_utsunomiya_mayor_term_and_votes() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["person_name"] == "佐藤 栄一"
    # The start follows the four-year cycle from the first
    # inauguration (2004-11-28) in the city's official list of
    # past mayors; the end is stated directly in the city
    # election commission's upcoming-elections table
    # (令和10年11月27日), and the two agree exactly.
    assert term["term_start"] == "2024-11-28"
    assert term["term_end"] == "2028-11-27"
    assert term["election_date"] == "2024-11-17"
    assert term["manifesto_source_ids"] == [BULLETIN]
    assert len([t for t in terms if t["municipality_id"] == MID]) == 1

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    claims = {claim["field"]: claim for claim in packet["claims"]}
    # The vote count has no field on the term record; it is kept
    # in the evidence packet (85,860 votes in the 2024 election
    # per the city election commission's official result page,
    # Wayback capture of 2024-12-02; the four candidates' votes
    # sum to 160,630).
    assert "85,860票" in claims["election_date"]["statement"]
    assert "160,630" in claims["election_date"]["statement"]
    assert claims["term_end"]["source_ids"] == [
        "utsunomiya-city-election-schedule"
    ]
    assert packet["open_questions"]


def test_utsunomiya_manifesto_search_registered() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json("data/catalog/executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    assert "40fc4fda8e13cdaeed0356c565779279f4d86ac723c313ebafc196fd42438716" in record["notes"]

    packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == SEARCH_ID)
    assert packet["review_status"] == "reviewed"
