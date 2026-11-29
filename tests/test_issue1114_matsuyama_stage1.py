"""Issue #1114: Ehime cluster stage 1 (Matsuyama City).

Matsuyama City's FY2022-FY2024 ordinary-account settlements and
the FY2026 initial-budget total were already registered under
Phase 15 / the fiscal-detail expansion programme (Issue #691), so
stage 1 covers only the registration of Mayor Nakano Taisei's
current term (elected 2026-11-15 in the first contested mayoral
election in eight years), the manifesto source search (the 2026
election bulletin was published on the election commission's
official page during the election and survives as a Wayback
Machine capture of the official URL), and the addition of the
FY2026 local tax, whose itemised breakdown sums exactly to the
printed total in the official budget book (Bill No. 9, passed as
proposed on 2026-03-19).

The term end (2030-11-27) is the statutory four-year calculation
from the term start; the Ehime Prefectural Election Commission's
term-expiry list still shows the previous mayor's expiry at the
time of registration, so the direct cross-check against the
updated list remains an open question.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/reviewed/matsuyama-city"
MID = "jp-local-382019"
TERM_ID = "jp-local-382019-executive-2026-11-28"
SEARCH_ID = "manifesto-source-search-matsuyama-city-2026"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_matsuyama_city_identity() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "382019"
    assert municipality["name_ja"] == "松山市"
    assert municipality["municipality_type"] == "core_city"
    assert municipality["data_status"] == "reviewed"


def test_matsuyama_settlements_were_already_registered() -> None:
    # Stage 1 does not touch the Phase 15 / Issue #691 settlements.
    records = load_json(BASE / "settlement_records.json")
    assert len(records) == 51
    assert {record["fiscal_year"] for record in records} == {2022, 2023, 2024}
    packets = load_json(BASE / "settlement_evidence_packets.json")
    assert {packet["subject_id"] for packet in packets} == {
        record["id"] for record in records
    }


def test_matsuyama_fy2026_local_tax_added() -> None:
    records = {r["id"]: r for r in load_json(BASE / "fiscal_records.json")}
    packets = load_json(BASE / "evidence_packets.json")
    assert {p["subject_id"] for p in packets} == set(records)

    # The FY2026 initial-budget total was already registered under
    # Phase 15 and is unchanged.
    total = records["jp-local-382019-fiscal-2026-total-expenditure"]
    assert total["amount_yen"] == 235_160_000_000

    # The FY2026 local tax was missing and is added. The budget
    # book (Bill No. 9) prints the city tax as 70,000,000 thousand
    # yen, and its six components sum to exactly that figure.
    # Bill No. 9 passed as proposed (原案可決, 2026-03-19), so the
    # printed proposal value is the enacted value.
    local_tax = records["jp-local-382019-fiscal-2026-local-tax"]
    assert local_tax["stage"] == "initial_budget"
    assert local_tax["metric"] == "local_tax"
    assert local_tax["amount_yen"] == 70_000_000_000
    assert local_tax["sources"] == ["matsuyama-budget-2026"]
    assert "原案可決" in local_tax["note"]
    components = [
        31_803_000,  # 市民税
        31_094_000,  # 固定資産税
        1_590_000,  # 軽自動車税
        3_320_000,  # 市たばこ税
        170_000,  # 入湯税
        2_023_000,  # 事業所税
    ]
    assert sum(components) == 70_000_000


def test_matsuyama_mayor_term_and_votes() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["person_name"] == "中野 泰誠"
    # The term starts the day after the previous mayor's expiry
    # (2026-11-27), which the Ehime Prefectural Election
    # Commission's term-expiry list states directly.
    assert term["term_start"] == "2026-11-28"
    # The end is the statutory four-year calculation from the
    # start (Article 259). The prefectural list had not yet been
    # updated to the new mayor at registration time, so the
    # direct cross-check remains an open question (see the
    # evidence packet); the value is not presented as read from
    # the list.
    assert term["term_end"] == "2030-11-27"
    assert term["election_date"] == "2026-11-15"
    # The bulletin was located (official page during the election;
    # Wayback capture of the official URL), so its source is
    # connected at stage 1 already.
    assert term["manifesto_source_ids"] == [
        "matsuyama-city-mayor-election-2026-bulletin"
    ]
    assert len([t for t in terms if t["municipality_id"] == MID]) == 1

    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    claims = {claim["field"]: claim for claim in packet["claims"]}
    # The vote count has no field on the term record; it is kept
    # in the evidence packet (84,859 votes in the 2026 election
    # per the city election commission's official result; the
    # three candidates' votes sum to the valid-vote total
    # 185,152).
    assert "84,859票" in claims["election_date"]["statement"]
    assert "185,152" in claims["election_date"]["statement"]
    assert claims["term_start"]["source_ids"] == [
        "ehime-pref-mayor-term-expiry-list",
        "matsuyama-city-mayor-election-2026-results",
    ]
    assert packet["open_questions"]


def test_matsuyama_manifesto_search_registered() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    # The bulletin was published on the commission's current page
    # during the election (confirmed at stage 0) and removed after
    # the election; the Wayback Machine capture of the official
    # URL (2026-11-12) was retrieved and visually confirmed to
    # carry all three candidates' columns, so the search is
    # registered as source_registered on the archived copy, not
    # as extant on the current page.
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "matsuyama-city-mayor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False
    assert "404" in search["review_note"]

    catalog = load_json("data/catalog/executive_sources.json")
    bulletin = next(
        r
        for r in catalog["records"]
        if r["id"] == "matsuyama-city-mayor-election-2026-bulletin"
    )
    assert "Wayback Machine" in bulletin["notes"]
    assert "d32036b5f240b0ab45d19a911cbd7bef57e191f23b2fa8248eaf9482372b7210" in (
        bulletin["notes"]
    )

    packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == SEARCH_ID)
    assert packet["review_status"] == "reviewed"
    assert packet["open_questions"]
