"""Issue #1153: Kochi cluster stage 1 (Kochi City).

Kochi City's FY2022-FY2024 ordinary-account settlements, the
FY2026 initial-budget total and the FY2024 general-account
settlement were already registered under Phase 15 / the
fiscal-detail expansion programme (Issue #691), so stage 1
covers only the registration of Mayor Kuwana Ryugo's current
term (his first term, won in the 2023-11-26 mayoral election),
the initial manifesto source search, and the addition of the
FY2026 local tax, whose printed figure in the Finance
Division's official overview of the FY2026 initial budget
(47,265,000 thousand yen) agrees with the first table of the
budget book (Bill City No. 4).

The city election commission publishes no election record of
its own for the 2023 mayoral election (the city's election
record page has not been updated since 2018), so the term's
primary source is the Kochi Prefectural Election Commission's
official election record, which prints the election date, the
reason for the election (the previous term expired on
2023-11-29), the candidate vote counts (Kuwana 54,600;
Okazaki 52,539) and the valid-vote total (107,139), against
which the candidate votes were cross-checked. The term end
(2027-11-29) is stated directly in the city election
commission's official term-expiry list. The term start
(2023-11-30) is a construction from the previous term's
expiry and is kept as an open question. The election bulletin
could not be located on the city's current official pages at
this initial search, so the search is recorded as
no_stable_primary_source_found with no nonexistence claim;
the full search is stage 3.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/reviewed/kochi-city"
MID = "jp-local-392014"
TERM_ID = "jp-local-392014-executive-2023-11-30"
SEARCH_ID = "manifesto-source-search-kochi-city-2023"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_kochi_city_identity() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "392014"
    assert municipality["name_ja"] == "高知市"
    assert municipality["municipality_type"] == "core_city"
    assert municipality["data_status"] == "reviewed"


def test_kochi_settlements_were_already_registered() -> None:
    # Stage 1 does not touch the Phase 15 / Issue #691 settlements.
    records = load_json(BASE / "settlement_records.json")
    assert len(records) == 51
    assert {record["fiscal_year"] for record in records} == {2022, 2023, 2024}
    packets = load_json(BASE / "settlement_evidence_packets.json")
    assert {packet["subject_id"] for packet in packets} == {
        record["id"] for record in records
    }


def test_kochi_fy2026_local_tax_added() -> None:
    records = {r["id"]: r for r in load_json(BASE / "fiscal_records.json")}
    packets = load_json(BASE / "evidence_packets.json")
    assert {p["subject_id"] for p in packets} == set(records)

    # The FY2026 initial-budget total was already registered under
    # Phase 15 and is unchanged.
    total = records["jp-local-392014-fiscal-2026-total-expenditure"]
    assert total["amount_yen"] == 168_400_000_000

    # The FY2026 local tax was missing and is added. The Finance
    # Division's official overview of the FY2026 initial budget
    # prints the city tax as 47,265,000 thousand yen in its
    # revenue-by-item table (previous year 47,108,000 thousand
    # yen, +157,000), agreeing with the first table of the
    # budget book (Bill City No. 4), and the revenue items sum
    # to the general-account total 168,400,000 thousand yen.
    # Bill City No. 4 was recorded as "approved by majority"
    # (可決（多数）) in the assembly's official voting results,
    # so the printed proposal value is the enacted value.
    local_tax = records["jp-local-392014-fiscal-2026-local-tax"]
    assert local_tax["stage"] == "initial_budget"
    assert local_tax["metric"] == "local_tax"
    assert local_tax["amount_yen"] == 47_265_000_000
    assert local_tax["sources"] == ["kochi-budget-2026"]
    assert "可決（多数）" in local_tax["note"]


def test_kochi_mayor_term_and_votes() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["person_name"] == "桑名 龍吾"
    # The start is a construction: the prefectural election
    # record states the 2023 election was held because the
    # previous term expired on 2023-11-29, so the new term
    # starts the next day. No official document printing the
    # inauguration date itself has been confirmed yet.
    assert term["term_start"] == "2023-11-30"
    # The end is stated directly in the city election
    # commission's official term-expiry list (mayoral term
    # expiry 2027-11-29); it is not a calculation.
    assert term["term_end"] == "2027-11-29"
    assert term["election_date"] == "2023-11-26"
    # The bulletin has not been located as a primary source at
    # stage 1 (see the search test below), so no manifesto
    # source is connected yet.
    assert term["manifesto_source_ids"] == []
    assert len([t for t in terms if t["municipality_id"] == MID]) == 1

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    claims = {claim["field"]: claim for claim in packet["claims"]}
    # The vote count has no field on the term record; it is kept
    # in the evidence packet (54,600 votes in the 2023 election
    # per the prefectural election commission's official
    # election record; the two candidates' votes sum to the
    # valid-vote total 107,139, cross-checked in the record).
    assert "54,600票" in claims["election_date"]["statement"]
    assert "107,139" in claims["election_date"]["statement"]
    assert claims["term_end"]["source_ids"] == [
        "kochi-city-mayor-term-expiry-list"
    ]
    assert packet["open_questions"]


def test_kochi_manifesto_search_registered() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    # Stage 1 is the initial search. The city publishes no
    # election record of its own for the 2023 mayoral election
    # and no bulletin link could be found on the city's current
    # official pages, so no stable primary source was located;
    # this is not a claim that the bulletin does not exist, and
    # the full search (including Wayback Machine CDX
    # enumeration of the official URLs) is stage 3.
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
    assert "選挙の記録" in search["review_note"]

    catalog = load_json("data/catalog/executive_sources.json")
    record = next(
        r
        for r in catalog["records"]
        if r["id"] == "kochi-pref-election-record-2023"
    )
    assert "107,139" in record["notes"]

    packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == SEARCH_ID)
    assert packet["review_status"] == "reviewed"
    assert packet["open_questions"]
