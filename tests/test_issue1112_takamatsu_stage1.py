"""Issue #1112: Kagawa cluster stage 1 — Takamatsu City mayor term,
FY2026 local tax and the election-bulletin source search.

Takamatsu City was already registered at Phase 15 (fiscal and
settlement records reviewed), so stage 1 does not re-register any
of that: the settlement records (FY2022–FY2024, 51 records) and
the FY2026 initial-budget total (192,800,000 thousand yen) are left
unchanged and only re-verified here. Stage 1 adds the missing
FY2026 local-tax record, verified against the revenue table of the
city's official budget overview (『令和8年度当初予算の概要』):
the 23 revenue items printed there sum to the registered total.

The mayor's term start (2023-05-02) is stated directly by the
mayor himself in his official policy speech at the 2023 third
extraordinary session, and the term end (2027-05-01) is stated
directly by the mayor in the official record of his 2026-09-30
regular press conference, so neither endpoint depends on a
statutory construction. Cross-checking the end against the Kagawa
Prefectural Election Commission's term-expiry list is still
outstanding and is recorded as an open question in the evidence
packet. The vote count (90,485 votes per the city election
commission's official results record, with the candidate totals
summing to 143,283 valid votes) is kept in the executive evidence
packet, as in the other clusters.

The 2023 election bulletin was issued and distributed — the city
election commission's results record documents its printing and
distribution — but it is not extant on the commission's current
official page and no Wayback capture of an official URL was found.
A copy exists on a private election site, but its provenance
cannot be verified against an official capture, so the search is
registered as no_stable_primary_source_found and no manifesto
source is connected; the provenance question is revisited at
stage 3. The search does not claim the bulletin does not exist.

Review and promotion judgements for this registration were made by
Muse under the owner's delegation of 2026-11-15 (the owner
explicitly delegated review to Muse); they are not the owner's
personal review.
"""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
CITY = ROOT / "data/reviewed/takamatsu-city"
CATALOG = ROOT / "data/catalog/takamatsu_city_finance_sources.json"
MID = "jp-local-372013"
TERM_ID = "jp-local-372013-executive-2023-05-02"
SEARCH_ID = "manifesto-source-search-takamatsu-city-2023"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate(schema_name: str, instance) -> list:
    schema = load(ROOT / "schemas" / schema_name)
    return list(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(
            instance
        )
    )


def test_takamatsu_city_identity() -> None:
    municipality = load(CITY / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "372013"
    assert municipality["name_ja"] == "高松市"
    assert municipality["municipality_type"] == "core_city"
    assert municipality["data_status"] == "reviewed"


def test_settlement_records_unchanged_and_arithmetic_holds() -> None:
    records = load(CITY / "settlement_records.json")
    assert len(records) == 51
    assert {r["fiscal_year"] for r in records} == {2022, 2023, 2024}
    assert all(r["municipality_id"] == MID for r in records)
    assert all(r["review_status"] == "reviewed" for r in records)
    assert all(r["account_type"] == "ordinary" for r in records)
    for record in records:
        assert validate("fiscal_record.schema.json", record) == []
    by = {(r["fiscal_year"], r["metric"]): r for r in records}
    for year in (2022, 2023, 2024):
        revenue = by[(year, "total_revenue")]["amount_yen"]
        expenditure = by[(year, "total_expenditure")]["amount_yen"]
        formal = by[(year, "formal_balance")]["amount_yen"]
        carryover = by[(year, "carryover_resources")]["amount_yen"]
        real = by[(year, "real_balance")]["amount_yen"]
        assert revenue - expenditure == formal
        assert formal - carryover == real
    packets = load(CITY / "settlement_evidence_packets.json")
    assert len(packets) == 51
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_takamatsu_catalog_shape() -> None:
    catalog = load(CATALOG)
    assert catalog["scope"] == "phase15-core-capital-review"
    # Stage 1 added the budget overview and the council minutes as
    # the tenth and eleventh records.
    assert len(catalog["records"]) == 11
    assert {record["municipality_key"] for record in catalog["records"]} == {
        "takamatsu-city"
    }
    for record in catalog["records"]:
        assert record["url"].startswith("https://")
        assert record["review_status"] == "reviewed"
    overview = next(
        r for r in catalog["records"] if r["id"] == "takamatsu-budget-2026-overview"
    )
    assert overview["url"].endswith("R08_01gaiyou.pdf")
    minutes = next(
        r for r in catalog["records"] if r["id"] == "takamatsu-budget-2026-minutes"
    )
    assert minutes["url"].startswith("https://ssp.kaigiroku.net/")
    assert "原案のとおり可決" in minutes["notes"]


def test_fy2026_local_tax_added_and_total_unchanged() -> None:
    records = {r["id"]: r for r in load(CITY / "fiscal_records.json")}
    packets = load(CITY / "evidence_packets.json")
    assert {p["subject_id"] for p in packets} == set(records)

    # The FY2026 initial-budget total was registered at Phase 15
    # and is unchanged in amount. Stage 1 confirmed from the
    # plenary minutes of 2026-03-23 that Bill No. 2 was adopted as
    # proposed, so the total record now cites the minutes source
    # and records the as-proposed adoption.
    total = records[f"{MID}-fiscal-2026-total-expenditure"]
    assert total["amount_yen"] == 192_800_000_000
    assert total["stage"] == "initial_budget"
    assert total["sources"] == [
        "takamatsu-budget-2026",
        "takamatsu-budget-2026-minutes",
    ]
    assert "原案可決" in total["note"]
    assert "修正可決" not in total["note"]

    # The FY2026 local tax was missing and is added. It is verified
    # against the revenue table of the official budget overview:
    # the 23 revenue items printed there sum to the registered
    # general-account total, and the bill was adopted as proposed
    # on 2026-03-23, so the printed overview value is the enacted
    # value.
    local_tax = records[f"{MID}-fiscal-2026-local-tax"]
    assert local_tax["metric"] == "local_tax"
    assert local_tax["amount_yen"] == 70_024_825_000
    assert local_tax["stage"] == "initial_budget"
    assert local_tax["review_status"] == "reviewed"
    assert local_tax["sources"] == [
        "takamatsu-budget-2026-overview",
        "takamatsu-budget-2026",
        "takamatsu-budget-2026-minutes",
    ]
    assert "原案のとおり可決" in local_tax["note"]
    assert validate("fiscal_record.schema.json", local_tax) == []
    items = [
        70_024_825,  # 市税
        1_061_600,  # 地方譲与税
        262_000,  # 利子割交付金
        751_000,  # 配当割交付金
        1_087_000,  # 株式等譲渡所得割交付金
        1_403_000,  # 法人事業税交付金
        13_046_000,  # 地方消費税交付金
        26_000,  # ゴルフ場利用税交付金
        405,  # 環境性能割交付金
        826,  # 国有提供施設等所在市町村助成交付金
        631_670,  # 地方特例交付金
        21_850_000,  # 地方交付税
        52_242,  # 交通安全対策特別交付金
        862_697,  # 分担金及び負担金
        3_093_547,  # 使用料及び手数料
        38_429_505,  # 国庫支出金
        16_014_825,  # 県支出金
        1_066_234,  # 財産収入
        1_360_240,  # 寄附金
        6_394_923,  # 繰入金
        22_240,  # 繰越金
        4_578_021,  # 諸収入
        10_781_200,  # 市債
    ]
    assert sum(items) * 1000 == total["amount_yen"]


def test_plan_review_unchanged_from_phase15() -> None:
    plan = load(CITY / "plan_review.json")
    assert {record["id"] for record in plan["records"]} == {
        "takamatsu-current-plan-period",
        "takamatsu-current-policy-structure",
        "takamatsu-progress-governance-framework",
        "takamatsu-plan-transition",
        "takamatsu-fy2024-settlement-linkage",
    }


def test_mayor_term_and_votes() -> None:
    terms = load(ROOT / "data/entities/executives/executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "mayor"
    assert term["person_name"] == "大西 秀人"
    # The start is stated directly by the mayor in his official
    # policy speech (2023-05-30): the fifth term started on May 2.
    assert term["term_start"] == "2023-05-02"
    # The end is stated directly by the mayor in the official
    # record of his 2026-09-30 regular press conference.
    assert term["term_end"] == "2027-05-01"
    assert term["election_date"] == "2023-04-23"
    # Nothing was connected at stage 1; at stage 3 the archived
    # capture of the official bulletin URL was located and the
    # bulletin was connected (see the stage-3 test).
    assert term["manifesto_source_ids"] == [
        "takamatsu-city-mayor-election-2023-bulletin"
    ]
    assert len([t for t in terms if t["municipality_id"] == MID]) == 1

    packets = load(ROOT / "data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    claims = {claim["field"]: claim for claim in packet["claims"]}
    # The vote count has no field on the term record; it is kept in
    # the evidence packet (90,485 votes in the 2023 election per
    # the city election commission's official results record, with
    # the candidate totals summing to 143,283 valid votes).
    assert "90,485票" in claims["election_date"]["statement"]
    assert "143,283" in claims["election_date"]["review_note"]
    assert claims["term_start"]["source_ids"] == [
        "takamatsu-city-mayor-term-start-statement"
    ]
    assert claims["term_end"]["source_ids"] == [
        "takamatsu-city-mayor-term-end-statement"
    ]
    assert any("2027年5月1日" in q for q in packet["open_questions"])


def test_bulletin_search_registered_as_not_found() -> None:
    searches = load(ROOT / "data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    # At stage 1 the bulletin could not be verified as a primary
    # source: it was issued and distributed (documented in the
    # commission's own results record), but it was not extant on the
    # commission's current page, no Wayback capture of an official
    # URL had been found, and the private-site copy could not be
    # digest-verified, so the search honestly recorded that no
    # verifiable primary source had been found (without claiming
    # the bulletin does not exist). At stage 3 a full CDX
    # enumeration located the official URL's election-period
    # capture and the copy proved byte-identical to it, so the
    # search now records the registered source.
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "takamatsu-city-mayor-election-2023-bulletin"
    ]
    assert search["nonexistence_claim"] is False
    assert "takamatsu-city-mayor-election-2023-bulletin-copy" in (
        search["checked_source_ids"]
    )
    assert validate("manifesto_source_search.schema.json", search) == []

    packets = load(
        ROOT / "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == SEARCH_ID)
    assert packet["review_status"] == "reviewed"
    assert packet["open_questions"]
    assert validate("evidence_packet.schema.json", packet) == []


def test_takamatsu_web_wiring() -> None:
    executives = (ROOT / "apps/web/lib/executives.ts").read_text(encoding="utf-8")
    assert '"jp-local-372013": "takamatsu-city"' in executives
    catalog = (ROOT / "apps/web/lib/catalog.ts").read_text(encoding="utf-8")
    assert '"takamatsu-city"' in catalog
    data_quality = (ROOT / "apps/web/lib/dataQuality.ts").read_text(
        encoding="utf-8"
    )
    assert "takamatsuFiscalRecords" in data_quality
    assert '"takamatsu-city": "高松市"' in data_quality
