"""Issue #1228: Ishikawa cluster stage-1 extension (Ishikawa
Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is
cross-checked between two systems: the Ministry of Internal
Affairs and Communications' prefectural settlement cards
(Ishikawa sheet) and Ishikawa Prefecture's fiscal situation
collections as published on the ministry's site. All metrics
and all breakdown categories agreed across both systems for
all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects
transcription and aggregation errors but is not an
independent verification of the statistics themselves; that
limitation is recorded in every evidence packet, following
the Gunma and Tokyo precedents. FY2024 expenditure includes
disaster recovery works of 131,799,351 thousand yen (13.0%
of expenditure by purpose), against 12,217,482 thousand yen
in FY2023. FY2025 settlements are not registered: their
certification in the prefectural assembly is checked at
stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "ishikawa-prefecture"
MID = "jp-local-170003"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 649_453_271,
        "total_expenditure": 623_877_954,
        "local_tax": 185_190_790,
        "formal_balance": 25_575_317,
        "carryover_resources": 23_709_957,
        "real_balance": 1_865_360,
        "real_balance_ratio": 0.6,
        "standard_fiscal_scale": 312_075_840,
        "fund_balance": 135_186_519,
        "debt_balance": 1_178_336_278,
        "current_balance_ratio": 92.3,
        "real_debt_service_ratio": 12.5,
        "future_burden_ratio": 198.2,
        "fiscal_strength_index": 0.48495,
        "population": 1_117_303,
    },
    2023: {
        "total_revenue": 693_732_898,
        "total_expenditure": 652_501_500,
        "local_tax": 185_696_404,
        "formal_balance": 41_231_398,
        "carryover_resources": 38_495_748,
        "real_balance": 2_735_650,
        "real_balance_ratio": 0.9,
        "standard_fiscal_scale": 316_093_206,
        "fund_balance": 143_259_534,
        "debt_balance": 1_167_336_779,
        "current_balance_ratio": 92.3,
        "real_debt_service_ratio": 12.3,
        "future_burden_ratio": 192,
        "fiscal_strength_index": 0.47817,
        "population": 1_109_226,
    },
    2024: {
        "total_revenue": 1_045_970_686,
        "total_expenditure": 1_012_339_392,
        "local_tax": 197_893_547,
        "formal_balance": 33_631_294,
        "carryover_resources": 31_392_924,
        "real_balance": 2_238_370,
        "real_balance_ratio": 0.7,
        "standard_fiscal_scale": 320_385_935,
        "fund_balance": 267_675_274,
        "debt_balance": 1_236_515_928,
        "current_balance_ratio": 92.2,
        "real_debt_service_ratio": 12.3,
        "future_burden_ratio": 182,
        "fiscal_strength_index": 0.49769,
        "population": 1_098_121,
    },
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def by_year_metric(records):
    return {(r["fiscal_year"], r["metric"]): r for r in records}


def test_settlement_record_set() -> None:
    records = load_json(PKG / "settlement_records.json")
    assert len(records) == 51
    assert {r["fiscal_year"] for r in records} == {2022, 2023, 2024}
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "settlement"
        assert record["account_type"] == "ordinary"
        assert record["review_status"] == "reviewed"
        fy = record["fiscal_year"]
        assert record["sources"] == [
            f"ishikawa-prefecture-mic-settlement-card-fy{fy}",
            f"ishikawa-prefecture-fiscal-situation-collection-fy{fy}",
        ]
    packets = load_json(PKG / "settlement_evidence_packets.json")
    assert len(packets) == 51
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}
    for packet in packets:
        # The two-system limitation is recorded in every packet.
        assert any("独立検証にはならない" in q for q in packet["open_questions"])


def test_settlement_headline_values() -> None:
    records = by_year_metric(load_json(PKG / "settlement_records.json"))
    for fy, metrics in EXPECTED.items():
        for metric, expected in metrics.items():
            record = records[(fy, metric)]
            if record["unit"] == "yen":
                assert record["amount_yen"] == expected * 1000, (fy, metric)
            else:
                assert record["value"] == expected, (fy, metric)


def test_settlement_arithmetic() -> None:
    records = by_year_metric(load_json(PKG / "settlement_records.json"))
    for fy in (2022, 2023, 2024):
        revenue = records[(fy, "total_revenue")]["amount_yen"]
        expenditure = records[(fy, "total_expenditure")]["amount_yen"]
        formal = records[(fy, "formal_balance")]["amount_yen"]
        carryover = records[(fy, "carryover_resources")]["amount_yen"]
        real = records[(fy, "real_balance")]["amount_yen"]
        assert revenue - expenditure == formal
        assert formal - carryover == real
        purpose = records[(fy, "expenditure_by_purpose")]
        assert sum(b["amount_yen"] for b in purpose["breakdown"]) == expenditure
        nature = records[(fy, "expenditure_by_nature")]
        tops = {
            b["key"]: b["amount_yen"]
            for b in nature["breakdown"]
            if b["parent_key"] is None
        }
        assert sum(tops.values()) == expenditure
        fund = records[(fy, "fund_balance")]
        assert sum(b["amount_yen"] for b in fund["breakdown"]) == fund["amount_yen"]
        debt = records[(fy, "debt_balance")]
        assert sum(b["amount_yen"] for b in debt["breakdown"]) == debt["amount_yen"]


def test_settlement_breakdown_category_counts() -> None:
    records = by_year_metric(load_json(PKG / "settlement_records.json"))
    # Categories printed as "-" on the card are excluded; the
    # automobile acquisition tax grant carries a residual value
    # in FY2023 only.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 19
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    # Equity investments are "-" in FY2022 only, so the nature
    # breakdown holds 17 categories that year and 18 otherwise.
    assert len(records[(2022, "expenditure_by_nature")]["breakdown"]) == 17
    assert len(records[(2023, "expenditure_by_nature")]["breakdown"]) == 18
    assert len(records[(2024, "expenditure_by_nature")]["breakdown"]) == 18
    for fy in (2022, 2023, 2024):
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        # Ishikawa does not run fire services itself.
        assert "fire_service" not in purpose_keys
        fund_keys = {
            b["key"] for b in records[(fy, "fund_balance")]["breakdown"]
        }
        assert fund_keys == {
            "fiscal_adjustment_fund",
            "debt_redemption_fund",
            "other_specific_purpose_funds",
        }
        debt = {
            b["key"]: b["amount_yen"]
            for b in records[(fy, "debt_balance")]["breakdown"]
        }
        assert debt["temporary_fiscal_measures_bonds"] > 0
        assert (
            debt["bonds_excluding_temporary_fiscal"]
            + debt["temporary_fiscal_measures_bonds"]
            == records[(fy, "debt_balance")]["amount_yen"]
        )


def test_fy2024_disaster_recovery_weight() -> None:
    records = by_year_metric(load_json(PKG / "settlement_records.json"))
    purpose = {
        b["key"]: b["amount_yen"]
        for b in records[(2024, "expenditure_by_purpose")]["breakdown"]
    }
    assert purpose["disaster_recovery"] == 131_799_351_000


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "ishikawa_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    assert "ishikawa-prefecture-fiscal-situation-collection-index" in ids
    for fy in (2022, 2023, 2024):
        assert f"ishikawa-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"ishikawa-prefecture-fiscal-situation-collection-fy{fy}" in ids
