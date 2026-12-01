"""Issue #1227: Toyama cluster stage-1 extension (Toyama Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Toyama sheet) and
Toyama Prefecture's fiscal situation collections as published
on the ministry's site. All metrics agreed across both systems
for all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima, Ibaraki, Tochigi and
Gunma precedents. FY2025 settlements are not registered: their
certification in the prefectural assembly is checked at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "toyama-prefecture"
MID = "jp-local-160008"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 643_086_782,
        "total_expenditure": 614_212_503,
        "local_tax": 170_733_362,
        "formal_balance": 28_874_279,
        "carryover_resources": 27_708_584,
        "real_balance": 1_165_695,
        "real_balance_ratio": 0.4,
        "standard_fiscal_scale": 307_388_299,
        "fund_balance": 60_666_530,
        "debt_balance": 1_139_487_713,
        "current_balance_ratio": 93.8,
        "real_debt_service_ratio": 13.8,
        "future_burden_ratio": 223.7,
        "fiscal_strength_index": 0.45346,
        "population": 1_037_319,
    },
    2023: {
        "total_revenue": 617_351_150,
        "total_expenditure": 588_990_295,
        "local_tax": 171_242_294,
        "formal_balance": 28_360_855,
        "carryover_resources": 26_983_587,
        "real_balance": 1_377_268,
        "real_balance_ratio": 0.4,
        "standard_fiscal_scale": 309_874_046,
        "fund_balance": 61_415_984,
        "debt_balance": 1_100_305_939,
        "current_balance_ratio": 93.2,
        "real_debt_service_ratio": 13.8,
        "future_burden_ratio": 217.7,
        "fiscal_strength_index": 0.44924,
        "population": 1_028_440,
    },
    2024: {
        "total_revenue": 618_553_650,
        "total_expenditure": 589_846_555,
        "local_tax": 178_329_686,
        "formal_balance": 28_707_095,
        "carryover_resources": 27_155_440,
        "real_balance": 1_551_655,
        "real_balance_ratio": 0.5,
        "standard_fiscal_scale": 314_589_744,
        "fund_balance": 63_471_192,
        "debt_balance": 1_068_247_985,
        "current_balance_ratio": 93.5,
        "real_debt_service_ratio": 13.9,
        "future_burden_ratio": 203.0,
        "fiscal_strength_index": 0.46593,
        "population": 1_019_004,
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
            f"toyama-prefecture-mic-settlement-card-fy{fy}",
            f"toyama-prefecture-fiscal-situation-collection-fy{fy}",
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
    # automobile acquisition tax grant is "-" in FY2024 only.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 20
    for fy in (2022, 2023, 2024):
        # 投資及び出資金 carries a value in all three years, so the
        # nature breakdown holds 18 categories (the Ibaraki shape).
        nature = records[(fy, "expenditure_by_nature")]["breakdown"]
        assert len(nature) == 18
        nature_keys = {b["key"] for b in nature}
        assert "equity_investments" in nature_keys
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_service" not in purpose_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "toyama_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"toyama-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"toyama-prefecture-fiscal-situation-collection-fy{fy}" in ids
