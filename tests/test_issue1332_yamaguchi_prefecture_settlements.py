"""Issue #1332 stage-1 settlement coverage for Yamaguchi Prefecture.

The FY2022-FY2024 ordinary-account settlements (51 records:
17 metrics x 3 years) are cross-checked between the Ministry of
Internal Affairs and Communications' prefectural settlement cards
(Yamaguchi sheet, "36 Yamaguchi") and the prefecture's fiscal
situation collections as published on the ministry's site. The
prefecture does not publish its own collection workbook on its
own site, so the second system's location was fixed at this stage
as the ministry-published collection; the limitation that both
systems rest on the same national settlement statistics is
recorded in every evidence packet.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "yamaguchi-prefecture"
MID = "jp-local-350001"

# Expected values in thousand yen (ratios, the index and the
# population as printed).
EXPECTED = {
    2022: {
        "total_revenue": 776_771_731,
        "total_expenditure": 747_765_426,
        "local_tax": 202_726_538,
        "formal_balance": 29_006_305,
        "carryover_resources": 8_268_598,
        "real_balance": 20_737_707,
        "real_balance_ratio": 5.5,
        "standard_fiscal_scale": 376_358_415,
        "fund_balance": 69_956_104,
        "debt_balance": 1_156_766_323,
        "current_balance_ratio": 87.9,
        "real_debt_service_ratio": 8.5,
        "future_burden_ratio": 175.5,
        "fiscal_strength_index": 0.42898,
        "population": 1_326_218,
    },
    2023: {
        "total_revenue": 712_962_097,
        "total_expenditure": 678_580_641,
        "local_tax": 198_016_830,
        "formal_balance": 34_381_456,
        "carryover_resources": 10_641_461,
        "real_balance": 23_739_995,
        "real_balance_ratio": 6.3,
        "standard_fiscal_scale": 377_054_808,
        "fund_balance": 74_082_008,
        "debt_balance": 1_117_090_166,
        "current_balance_ratio": 89.1,
        "real_debt_service_ratio": 8.8,
        "future_burden_ratio": 170.6,
        "fiscal_strength_index": 0.4307,
        "population": 1_310_109,
    },
    2024: {
        "total_revenue": 726_907_529,
        "total_expenditure": 702_970_202,
        "local_tax": 207_078_633,
        "formal_balance": 23_937_327,
        "carryover_resources": 11_098_461,
        "real_balance": 12_838_866,
        "real_balance_ratio": 3.4,
        "standard_fiscal_scale": 381_900_448,
        "fund_balance": 91_210_479,
        "debt_balance": 1_082_377_694,
        "current_balance_ratio": 89.3,
        "real_debt_service_ratio": 9.2,
        "future_burden_ratio": 160.8,
        "fiscal_strength_index": 0.45134,
        "population": 1_292_956,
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
            f"yamaguchi-pref-mic-settlement-card-fy{fy}",
            f"yamaguchi-pref-fiscal-situation-collection-fy{fy}",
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
    # Categories printed as "-" on the card are excluded. Fire
    # service, the prior-year advance, the separated income
    # allocation grant, the special local consumption tax grant,
    # the light oil tax grant and the special ward adjustment
    # grant are "-" in all three years. The automobile
    # acquisition tax grant is present only in FY2023 and "-"
    # in FY2022/FY2024, so the purpose breakdown holds 20
    # categories in FY2022/FY2024 and 21 in FY2023.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 20
    # 出資, the prior-year advance and unemployment measures are
    # "-" in all three years, so the nature breakdown holds 17
    # categories.
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 17
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire" not in purpose_keys
        if fy == 2023:
            assert "automobile_acquisition_tax_grant" in purpose_keys
        else:
            assert "automobile_acquisition_tax_grant" not in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "prior_year_advance" not in nature_keys
        assert "unemployment_measures" not in nature_keys
        assert "equity_investments" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "yamaguchi_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"yamaguchi-pref-mic-settlement-card-fy{fy}" in ids
        assert f"yamaguchi-pref-fiscal-situation-collection-fy{fy}" in ids
