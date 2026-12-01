"""Issue #1188: Ibaraki cluster stage-1 extension (Ibaraki Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Ibaraki sheet) and
Ibaraki Prefecture's fiscal situation collections as published
on the ministry's site. All metrics agreed across both systems
for all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima precedent.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "ibaraki-prefecture"
MID = "jp-local-080004"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 1_340_774_026,
        "total_expenditure": 1_309_533_583,
        "local_tax": 475_095_282,
        "formal_balance": 31_240_443,
        "carryover_resources": 11_243_750,
        "real_balance": 19_996_693,
        "real_balance_ratio": 3.0,
        "standard_fiscal_scale": 658_567_038,
        "fund_balance": 227_806_778,
        "debt_balance": 2_134_155_931,
        "current_balance_ratio": 91.9,
        "real_debt_service_ratio": 9.3,
        "future_burden_ratio": 170.0,
        "fiscal_strength_index": 0.62125,
        "population": 2_879_808,
    },
    2023: {
        "total_revenue": 1_259_006_243,
        "total_expenditure": 1_220_658_113,
        "local_tax": 480_320_332,
        "formal_balance": 38_348_130,
        "carryover_resources": 16_877_735,
        "real_balance": 21_470_395,
        "real_balance_ratio": 3.2,
        "standard_fiscal_scale": 670_201_892,
        "fund_balance": 228_075_264,
        "debt_balance": 2_076_686_257,
        "current_balance_ratio": 93.3,
        "real_debt_service_ratio": 9.3,
        "future_burden_ratio": 166.0,
        "fiscal_strength_index": 0.61671,
        "population": 2_865_690,
    },
    2024: {
        "total_revenue": 1_257_450_634,
        "total_expenditure": 1_228_516_378,
        "local_tax": 493_258_909,
        "formal_balance": 28_934_256,
        "carryover_resources": 13_372_709,
        "real_balance": 15_561_547,
        "real_balance_ratio": 2.3,
        "standard_fiscal_scale": 685_897_219,
        "fund_balance": 232_513_124,
        "debt_balance": 2_023_985_694,
        "current_balance_ratio": 95.1,
        "real_debt_service_ratio": 9.6,
        "future_burden_ratio": 157.9,
        "fiscal_strength_index": 0.63608,
        "population": 2_848_597,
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
            f"ibaraki-prefecture-mic-settlement-card-fy{fy}",
            f"ibaraki-prefecture-fiscal-situation-collection-fy{fy}",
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
    # Categories printed as "-" on the card are excluded.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 18
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_service" not in purpose_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "ibaraki_prefecture_finance_sources.json")
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"ibaraki-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"ibaraki-prefecture-fiscal-situation-collection-fy{fy}" in ids
