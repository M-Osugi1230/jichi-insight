"""Issue #1248: Yamanashi cluster stage-1 extension (Yamanashi Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Yamanashi sheet) and
Yamanashi Prefecture's fiscal situation collections as published
on the ministry's site. All metrics agreed across both systems
for all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima, Ibaraki, Tochigi, Gunma
and Toyama precedents. FY2025 settlements are not registered:
their certification in the prefectural assembly is checked at
stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "yamanashi-prefecture"
MID = "jp-local-190004"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 613_385_091,
        "total_expenditure": 583_045_839,
        "local_tax": 131_445_735,
        "formal_balance": 30_339_252,
        "carryover_resources": 20_214_058,
        "real_balance": 10_125_194,
        "real_balance_ratio": 3.8,
        "standard_fiscal_scale": 268_591_078,
        "fund_balance": 92_715_389,
        "debt_balance": 917_326_324,
        "current_balance_ratio": 89.4,
        "real_debt_service_ratio": 11.5,
        "future_burden_ratio": 180.1,
        "fiscal_strength_index": 0.37341,
        "population": 816_340,
    },
    2023: {
        "total_revenue": 573_586_922,
        "total_expenditure": 544_039_848,
        "local_tax": 133_339_660,
        "formal_balance": 29_547_074,
        "carryover_resources": 23_552_725,
        "real_balance": 5_994_349,
        "real_balance_ratio": 2.2,
        "standard_fiscal_scale": 270_856_606,
        "fund_balance": 96_308_546,
        "debt_balance": 897_246_144,
        "current_balance_ratio": 88.7,
        "real_debt_service_ratio": 11.2,
        "future_burden_ratio": 173.4,
        "fiscal_strength_index": 0.37673,
        "population": 812_615,
    },
    2024: {
        "total_revenue": 568_965_159,
        "total_expenditure": 545_069_002,
        "local_tax": 136_557_059,
        "formal_balance": 23_896_157,
        "carryover_resources": 18_572_376,
        "real_balance": 5_323_781,
        "real_balance_ratio": 1.9,
        "standard_fiscal_scale": 274_969_974,
        "fund_balance": 100_686_080,
        "debt_balance": 884_792_819,
        "current_balance_ratio": 89.7,
        "real_debt_service_ratio": 10.7,
        "future_burden_ratio": 164.9,
        "fiscal_strength_index": 0.40292,
        "population": 806_369,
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
            f"yamanashi-prefecture-mic-settlement-card-fy{fy}",
            f"yamanashi-prefecture-fiscal-situation-collection-fy{fy}",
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
    # Categories printed as "-" on the card are excluded:
    # miscellaneous payments is "-" from FY2023 and the automobile
    # acquisition tax grant is "-" in FY2024.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    # 投資及び出資金 is "-" in FY2022 only, so the nature breakdown
    # holds 17 categories in FY2022 and 18 afterwards.
    assert len(records[(2022, "expenditure_by_nature")]["breakdown"]) == 17
    assert len(records[(2023, "expenditure_by_nature")]["breakdown"]) == 18
    assert len(records[(2024, "expenditure_by_nature")]["breakdown"]) == 18
    for fy in (2022, 2023, 2024):
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        if fy == 2022:
            assert "equity_investments" not in nature_keys
        else:
            assert "equity_investments" in nature_keys
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_service" not in purpose_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "yamanashi_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"yamanashi-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"yamanashi-prefecture-fiscal-situation-collection-fy{fy}" in ids
