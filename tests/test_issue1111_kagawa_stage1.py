"""Issue #1111: Kagawa cluster stage 1 — Kagawa Prefecture registration.

Pins the reviewed package registered for Kagawa Prefecture in
cluster 21 stage 1: municipality identity, the FY2022-FY2024
ordinary-account settlements cross-checked between the MIC
settlement cards and the fiscal situation collections published
for Kagawa on the MIC site (with the cross-check design limit
recorded: both systems rest on the same national settlement
statistics, so the check detects transcription errors but is
not an independent verification of the statistics themselves),
the FY2026 general-account initial budget from Bill No. 1 of
the February 2026 regular session (passed 2026-03-16, result
stated verbatim as 「原案可決」 in the assembly's bill list),
the current prefectural plan review, and Governor Ikeda
Toyohito's current term (2026-09-05 to 2030-09-04) with its
evidence packet. The governor's vote count (193,244) is the
figure printed in the federation of prefectural election
commissions' governor list; the prefectural election
commission's own ballot-count record was not found published
on the web, so the all-candidate sum check against the
official valid-vote total is recorded as incomplete in the
evidence packet (stage-0 open question OQ-3), and the term
start is constructed from the printed term end and the
previous term's start because no prefectural document prints
the start date itself (OQ-2). No press figure is used. The
2026 election bulletin could not be located on the election
commission's current official pages, so the search record is
no_stable_primary_source_found and no manifesto source is
registered. Kagawa Prefecture had no earlier reviewed
deep-dive registration in this repository, so the package is
a new registration and nothing was replaced.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "kagawa-prefecture"
MID = "jp-local-370002"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def settlement(fiscal_year: int) -> dict[str, dict]:
    records = load_json(PKG / "settlement_records.json")
    return {
        r["metric"]: r
        for r in records
        if r["municipality_id"] == MID and r["fiscal_year"] == fiscal_year
    }


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "370002"
    assert municipality["name_ja"] == "香川県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-11-29"


def test_settlement_record_count_and_coverage() -> None:
    records = load_json(PKG / "settlement_records.json")
    assert len(records) == 51
    assert {r["fiscal_year"] for r in records} == {2022, 2023, 2024}
    assert all(r["municipality_id"] == MID for r in records)
    assert all(r["account_type"] == "ordinary" for r in records)
    assert all(r["review_status"] == "reviewed" for r in records)
    ids = [r["id"] for r in records]
    assert len(set(ids)) == 51


def test_settlement_headline_values() -> None:
    expected = {
        2022: (515_593_484_000, 501_282_880_000, 146_612_420_000),
        2023: (477_854_963_000, 462_664_477_000, 147_991_488_000),
        2024: (491_138_881_000, 471_173_633_000, 154_912_671_000),
    }
    for year, (revenue, expenditure, tax) in expected.items():
        by_metric = settlement(year)
        assert by_metric["total_revenue"]["amount_yen"] == revenue
        assert by_metric["total_expenditure"]["amount_yen"] == expenditure
        assert by_metric["local_tax"]["amount_yen"] == tax


def test_settlement_arithmetic_identity() -> None:
    for year in (2022, 2023, 2024):
        by_metric = settlement(year)
        revenue = by_metric["total_revenue"]["amount_yen"]
        expenditure = by_metric["total_expenditure"]["amount_yen"]
        assert revenue - expenditure == by_metric["formal_balance"]["amount_yen"]
        formal = by_metric["formal_balance"]["amount_yen"]
        carryover = by_metric["carryover_resources"]["amount_yen"]
        assert formal - carryover == by_metric["real_balance"]["amount_yen"]
        purpose = by_metric["expenditure_by_purpose"]["breakdown"]
        assert sum(b["amount_yen"] for b in purpose) == expenditure
        nature = by_metric["expenditure_by_nature"]["breakdown"]
        # Parent category rows coexist with their children; only the
        # top-level rows sum to the total.
        top_level = [b for b in nature if b["parent_key"] is None]
        assert sum(b["amount_yen"] for b in top_level) == expenditure
        fund = by_metric["fund_balance"]["breakdown"]
        assert sum(b["amount_yen"] for b in fund) == by_metric["fund_balance"]["amount_yen"]
        assert {b["key"] for b in fund} == {
            "fiscal_adjustment_fund",
            "debt_redemption_fund",
            "other_specific_purpose_funds",
        }
        debt = by_metric["debt_balance"]["breakdown"]
        assert sum(b["amount_yen"] for b in debt) == by_metric["debt_balance"]["amount_yen"]
        # The excluding-temporary-fiscal-bonds row is the printed
        # value in each collection's summary table.
        excl = next(
            b["amount_yen"] for b in debt if b["key"] == "bonds_excluding_temporary_fiscal"
        )
        assert excl == {
            2022: 474_291_934_000,
            2023: 467_971_810_000,
            2024: 469_122_243_000,
        }[year]


def test_settlement_unpublished_categories_are_not_invented() -> None:
    for year in (2022, 2023, 2024):
        by_metric = settlement(year)
        purpose_keys = {b["key"] for b in by_metric["expenditure_by_purpose"]["breakdown"]}
        # Printed as "-" in both sources; never zero-filled.
        assert "fire_service" not in purpose_keys
        assert "miscellaneous_expenditures" not in purpose_keys
        assert "prior_year_advance_appropriation" not in purpose_keys
        assert "separate_taxation_allocation_grant" not in purpose_keys
        assert "special_local_consumption_tax_grant" not in purpose_keys
        assert "light_oil_tax_grant" not in purpose_keys
        assert "special_ward_fiscal_adjustment_grant" not in purpose_keys
        nature_keys = {b["key"] for b in by_metric["expenditure_by_nature"]["breakdown"]}
        assert "prior_year_advance_appropriation" not in nature_keys
        assert "unemployment_relief_project" not in nature_keys
    # The special local consumption tax grant is printed as "-" in
    # FY2022/FY2023, and the FY2024 card has no such row at all;
    # the FY2024 record's note states this explicitly.
    fy2024_purpose_note = settlement(2024)["expenditure_by_purpose"]["note"]
    assert "区分自体が存在しない" in fy2024_purpose_note
    # Equity investments are printed as "-" in FY2023 only.
    fy2023_nature_keys = {
        b["key"] for b in settlement(2023)["expenditure_by_nature"]["breakdown"]
    }
    assert "equity_investments" not in fy2023_nature_keys
    # FY2022/FY2023 carry small printed values for the automobile
    # acquisition tax grant.
    fy2022 = {
        b["key"]: b["amount_yen"]
        for b in settlement(2022)["expenditure_by_purpose"]["breakdown"]
    }
    assert fy2022["automobile_acquisition_tax_grant"] == 9_351_000
    fy2023 = {
        b["key"]: b["amount_yen"]
        for b in settlement(2023)["expenditure_by_purpose"]["breakdown"]
    }
    assert fy2023["automobile_acquisition_tax_grant"] == 38_819_000


def test_settlement_ratios_are_published_values() -> None:
    fy2024 = settlement(2024)
    assert fy2024["current_balance_ratio"]["value"] == 93.2
    assert fy2024["real_debt_service_ratio"]["value"] == 10.9
    assert fy2024["future_burden_ratio"]["value"] == 159.7
    assert fy2024["fiscal_strength_index"]["value"] == 0.4589
    assert fy2024["real_balance_ratio"]["value"] == 2.9
    assert fy2024["population"]["value"] == 939_965
    # The labelled current-balance ratio is used, not the
    # parenthesised variant printed on the following row.
    assert settlement(2023)["current_balance_ratio"]["value"] == 92.4
    assert settlement(2022)["current_balance_ratio"]["value"] == 94.0


def test_settlement_evidence_packets_cover_every_record() -> None:
    records = load_json(PKG / "settlement_records.json")
    packets = load_json(PKG / "settlement_evidence_packets.json")
    assert len(packets) == 51
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}
    for packet in packets:
        assert packet["review_status"] == "reviewed"
        claim = packet["claims"][0]
        assert claim["decision"] == "accepted"
        assert claim["source_ids"] == [
            f"kagawa-prefecture-mic-settlement-card-fy{packet['subject_id'].split('-')[4]}",
            (
                "kagawa-prefecture-fiscal-situation-collection-fy"
                f"{packet['subject_id'].split('-')[4]}"
            ),
        ]
        # The cross-check design limit is recorded in every packet:
        # both systems rest on the same settlement statistics.
        assert any("同一の決算統計" in q for q in packet["open_questions"])


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 522_199_000_000
    assert by_metric["total_expenditure"]["amount_yen"] == 522_199_000_000
    assert by_metric["local_tax"]["amount_yen"] == 141_421_012_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The result is stated verbatim as 「原案可決」 on 2026-03-16
    # in the assembly's bill list for Bill No. 1.
    revenue_note = by_metric["total_revenue"]["note"]
    assert "「原案可決」" in revenue_note
    assert "2026年3月16日" in revenue_note
    assert "議案第1号" in revenue_note
    # The tax figure is the printed thousand-yen value in the
    # fiscal report's revenue table and agrees with the tax
    # breakdown table (ordinary tax plus the hunting purpose tax).
    assert "141,417,012千円" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "370002"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "人生100年時代のフロンティア県・香川" in joined
    assert "重点政策" in joined
    assert "県民100万人計画" in joined
    assert "デジタル田園都市100計画" in joined
    assert "にぎわい100計画" in joined
    assert "82件" in joined
    assert "135件" in joined


def test_governor_term_registration() -> None:
    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == "jp-local-370002-executive-2026-09-05"
    assert term["office"] == "governor"
    assert term["person_name"] == "池田 豊人"
    assert term["term_start"] == "2026-09-05"
    assert term["term_end"] == "2030-09-04"
    assert term["election_date"] == "2026-08-30"
    assert term["status"] == "current"
    # The 2026 bulletin could not be located on the election
    # commission's current official pages, so no manifesto
    # source is registered and promise extraction is deferred
    # to stage 3.
    assert term["manifesto_source_ids"] == []
    assert len(term["sources"]) == 4

    packets = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(c for c in packet["claims"] if c["field"] == "election_date")
    # The vote count is the figure printed in the federation of
    # prefectural election commissions' governor list.
    assert "193,244票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2030年9月4日" in term_end_claims[0]["statement"]
    # The packet records the OQ-2/OQ-3 limits as open questions:
    # no prefectural document prints the start date itself, and
    # the all-candidate vote-sum check is incomplete.
    assert packet["open_questions"]
    joined_oq = " ".join(packet["open_questions"])
    assert "271,751" in joined_oq
    assert "2026年9月5日" in joined_oq


def test_manifesto_source_search_registration() -> None:
    searches = load_json(
        ROOT / "data" / "entities" / "executives" / "manifesto_source_searches.json"
    )
    search = next(
        s for s in searches if s["executive_term_id"] == "jp-local-370002-executive-2026-09-05"
    )
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
    # The record is honest about the official pages: no election
    # commission section exists on the prefecture's official
    # site and no verifiable original could be identified.
    assert "確認できなかった" in search["review_note"]
    assert "存在しないという主張ではない" in search["review_note"]


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "kagawa_prefecture_finance_sources.json")
    assert catalog["scope"] == "cluster21-kagawa-deep-dive"
    assert len(catalog["records"]) == 12
    assert all(r["municipality_key"] == "kagawa-prefecture" for r in catalog["records"])
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
