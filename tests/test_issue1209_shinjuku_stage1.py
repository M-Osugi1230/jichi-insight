"""Issue #1209: Tokyo cluster stage 1 (Shinjuku City).

Shinjuku City's municipality record, FY2026 initial-budget
total, FY2024 general-account settlement and FY2022-FY2024
ordinary-account settlements were already registered under
Phase 15, so stage 1 covers only the missing pieces: Mayor
Yoshizumi Kenichi's current term, the FY2026 special-ward
tax, the executive sources, and the initial manifesto source
search.

The mayor's term end (2030-11-23) is stated directly in the
Tokyo Metropolitan Election Commission's term-expiry list, so
it is not a calculated value. The term start (2026-11-24)
follows the four-year cycle from the first inauguration date
(2014-11-24) printed in the ward's official mayoral profile.
The previous term (2022-11-24 to 2026-11-23) is not
registered: the programme's stage-1 practice registers the
current term only, and the decision is recorded in the term
evidence packet. The 2026-11-15 election result (46,994.950
votes, the official figure including apportioned votes) is
taken from the ward election commission's official final
results page; the four candidates' votes sum to 76,316.999
against the valid-vote total 76,317.

The FY2026 special-ward tax (60,908,334 thousand yen) is
printed in the official itemised budget statement (revenue
volume); its twenty revenue items sum exactly to the printed
revenue total 187,835,560 thousand yen, and Bill No. 1 was
passed in the Reiwa 8 first regular session, so the printed
value is the enacted value. The vote date (2026-03-24) is
identified from the session schedule; confirmation against
the plenary minutes remains an open question for stage 4.

The election bulletin survives as an official ward PDF and
is registered with its SHA-256 digest; its candidate panels
are image-only, so promise registration is a later stage.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/reviewed/shinjuku-city"
MID = "jp-local-131040"
TERM_ID = "jp-local-131040-executive-2026-11-24"
SEARCH_ID = "manifesto-source-search-shinjuku-mayor-2026"
BULLETIN = "shinjuku-mayor-election-2026-bulletin"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_shinjuku_city_identity() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "131040"
    assert municipality["name_ja"] == "新宿区"
    assert municipality["municipality_type"] == "special_ward"
    assert municipality["data_status"] == "reviewed"


def test_shinjuku_settlements_were_already_registered() -> None:
    # Stage 1 does not touch the Phase 15 settlements.
    records = load_json(BASE / "settlement_records.json")
    assert len(records) == 51
    assert {record["fiscal_year"] for record in records} == {2022, 2023, 2024}
    packets = load_json(BASE / "settlement_evidence_packets.json")
    assert {packet["subject_id"] for packet in packets} == {
        record["id"] for record in records
    }


def test_shinjuku_fy2026_local_tax_added() -> None:
    records = {r["id"]: r for r in load_json(BASE / "fiscal_records.json")}
    packets = load_json(BASE / "evidence_packets.json")
    assert {p["subject_id"] for p in packets} == set(records)

    # The FY2026 initial-budget total was already registered
    # under Phase 15 as total expenditure and is unchanged.
    total = records["jp-local-131040-fiscal-2026-total-expenditure"]
    assert total["amount_yen"] == 187_835_560_000

    # The FY2026 special-ward tax was missing and is added from
    # the official itemised budget statement. The twenty revenue
    # items sum to the printed revenue total 187,835,560
    # thousand yen, and Bill No. 1 was passed in the first
    # regular session of Reiwa 8, so the printed value is the
    # enacted value.
    local_tax = records["jp-local-131040-fiscal-2026-local-tax"]
    assert local_tax["stage"] == "initial_budget"
    assert local_tax["metric"] == "local_tax"
    assert local_tax["amount_yen"] == 60_908_334_000
    assert local_tax["sources"] == ["shinjuku-budget-2026"]
    assert "検算済み" in local_tax["note"]


def test_shinjuku_mayor_term_and_votes() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["person_name"] == "吉住 健一"
    # The start follows the four-year cycle from the first
    # inauguration (2014-11-24) in the ward's official mayoral
    # profile; the end is stated directly in the Tokyo
    # Metropolitan Election Commission's term-expiry list
    # (令和12年11月23日), and the two agree exactly.
    assert term["term_start"] == "2026-11-24"
    assert term["term_end"] == "2030-11-23"
    assert term["election_date"] == "2026-11-15"
    assert term["manifesto_source_ids"] == [BULLETIN]
    # Only the current term is registered; the previous term
    # (2022-2026) is intentionally not registered at stage 1.
    assert len([t for t in terms if t["municipality_id"] == MID]) == 1

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    claims = {claim["field"]: claim for claim in packet["claims"]}
    # The vote count has no field on the term record; it is kept
    # in the evidence packet (46,994.950 votes, the official
    # figure including apportioned votes, per the ward election
    # commission's official final results page).
    assert "46,994.950票" in claims["election_date"]["statement"]
    assert "76,317" in claims["election_date"]["statement"]
    assert claims["term_end"]["source_ids"] == ["shinjuku-mayor-term-expiry-list"]
    # The decision not to register the previous term is recorded
    # in the packet, together with the open questions.
    assert "前任期" in claims["term_start"]["statement"]
    assert packet["open_questions"]


def test_shinjuku_manifesto_search_registered() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json("data/catalog/executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    assert "14f45e58db29ea0b43c527eab845522d963a7a49210204b9279f4385417053a7" in record["notes"]

    packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == SEARCH_ID)
    assert packet["review_status"] == "reviewed"
