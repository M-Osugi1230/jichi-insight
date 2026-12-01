"""Issue #1186: Tochigi cluster stage-1 extension (Tochigi Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Tochigi sheet) and
Tochigi Prefecture's fiscal situation collections as published
on the ministry's site. All metrics agreed across both systems
for all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima and Ibaraki precedents.
FY2025 settlements are not registered: they were still before
the settlement special committee, and their registration is
pending the committee's conclusion.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tochigi-prefecture"
MID = "jp-local-090000"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 1_010_319_939,
        "total_expenditure": 979_908_390,
        "local_tax": 317_897_923,
        "formal_balance": 30_411_549,
        "carryover_resources": 9_387_176,
        "real_balance": 21_024_373,
        "real_balance_ratio": 4.7,
        "standard_fiscal_scale": 451_844_183,
        "fund_balance": 106_635_364,
        "debt_balance": 1_153_053_819,
        "current_balance_ratio": 93.3,
        "real_debt_service_ratio": 9.5,
        "future_burden_ratio": 103.7,
        "fiscal_strength_index": 0.61003,
        "population": 1_929_434,
    },
    2023: {
        "total_revenue": 931_727_812,
        "total_expenditure": 912_533_087,
        "local_tax": 318_940_283,
        "formal_balance": 19_194_725,
        "carryover_resources": 9_143_354,
        "real_balance": 10_051_371,
        "real_balance_ratio": 2.2,
        "standard_fiscal_scale": 457_322_530,
        "fund_balance": 120_357_793,
        "debt_balance": 1_136_577_637,
        "current_balance_ratio": 92.6,
        "real_debt_service_ratio": 9.4,
        "future_burden_ratio": 102.8,
        "fiscal_strength_index": 0.60422,
        "population": 1_916_787,
    },
    2024: {
        "total_revenue": 921_925_761,
        "total_expenditure": 901_765_533,
        "local_tax": 332_792_386,
        "formal_balance": 20_160_228,
        "carryover_resources": 8_163_105,
        "real_balance": 11_997_123,
        "real_balance_ratio": 2.6,
        "standard_fiscal_scale": 465_236_085,
        "fund_balance": 114_068_361,
        "debt_balance": 1_111_409_527,
        "current_balance_ratio": 92.8,
        "real_debt_service_ratio": 9.4,
        "future_burden_ratio": 102.9,
        "fiscal_strength_index": 0.61911,
        "population": 1_904_173,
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
            f"tochigi-prefecture-mic-settlement-card-fy{fy}",
            f"tochigi-prefecture-fiscal-situation-collection-fy{fy}",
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
        # 投資及び出資金 is "-" in all three years, so the nature
        # breakdown holds 17 categories (Ibaraki holds 18).
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 17
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_service" not in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "equity_investments" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "tochigi_prefecture_finance_sources.json")
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"tochigi-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"tochigi-prefecture-fiscal-situation-collection-fy{fy}" in ids
