"""Issue #1247: Fukui cluster stage-1 extension (Fukui Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Fukui sheet) and
Fukui Prefecture's fiscal situation collections as published
on the ministry's site. All metrics agreed across both systems
for all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima, Ibaraki, Tochigi,
Gunma and Toyama precedents. The population figures are the
Basic Resident Register population as of 1 January of the year
following each settlement year, as printed in both systems.
FY2025 settlements are not registered: their certification in
the prefectural assembly is checked at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "fukui-prefecture"
MID = "jp-local-180009"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 554_078_342,
        "total_expenditure": 535_947_139,
        "local_tax": 145_213_861,
        "formal_balance": 18_131_203,
        "carryover_resources": 8_972_504,
        "real_balance": 9_158_699,
        "real_balance_ratio": 3.5,
        "standard_fiscal_scale": 262_208_954,
        "fund_balance": 36_560_919,
        "debt_balance": 805_895_031,
        "current_balance_ratio": 94.9,
        "real_debt_service_ratio": 11.8,
        "future_burden_ratio": 149.1,
        "fiscal_strength_index": 0.40106,
        "population": 759_777,
    },
    2023: {
        "total_revenue": 539_080_066,
        "total_expenditure": 523_817_438,
        "local_tax": 146_531_016,
        "formal_balance": 15_262_628,
        "carryover_resources": 8_553_596,
        "real_balance": 6_709_032,
        "real_balance_ratio": 2.5,
        "standard_fiscal_scale": 264_055_575,
        "fund_balance": 47_234_047,
        "debt_balance": 814_905_833,
        "current_balance_ratio": 92.6,
        "real_debt_service_ratio": 11.7,
        "future_burden_ratio": 153.8,
        "fiscal_strength_index": 0.39806,
        "population": 752_390,
    },
    2024: {
        "total_revenue": 522_766_299,
        "total_expenditure": 511_183_883,
        "local_tax": 156_029_891,
        "formal_balance": 11_582_416,
        "carryover_resources": 7_115_770,
        "real_balance": 4_466_646,
        "real_balance_ratio": 1.7,
        "standard_fiscal_scale": 270_199_824,
        "fund_balance": 43_509_865,
        "debt_balance": 797_865_104,
        "current_balance_ratio": 96.0,
        "real_debt_service_ratio": 11.6,
        "future_burden_ratio": 146.6,
        "fiscal_strength_index": 0.42101,
        "population": 746_690,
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
            f"fukui-prefecture-mic-settlement-card-fy{fy}",
            f"fukui-prefecture-fiscal-situation-collection-fy{fy}",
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
    # Categories printed as "-" on the card are excluded. The
    # miscellaneous payments row is "-" in all three years, and
    # the automobile acquisition tax grant is "-" in FY2024 only.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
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
        assert "miscellaneous_payments" not in purpose_keys
    fy2023_keys = {
        b["key"] for b in records[(2023, "expenditure_by_purpose")]["breakdown"]
    }
    fy2024_keys = {
        b["key"] for b in records[(2024, "expenditure_by_purpose")]["breakdown"]
    }
    assert "automobile_acquisition_tax_grant" in fy2023_keys
    assert "automobile_acquisition_tax_grant" not in fy2024_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "fukui_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"fukui-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"fukui-prefecture-fiscal-situation-collection-fy{fy}" in ids
