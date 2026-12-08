"""Issue #1362 stage-1 settlement coverage for Kagoshima Prefecture.

The FY2022-FY2024 ordinary-account settlements (51 records:
17 metrics x 3 years) are cross-checked between the Ministry
of Internal Affairs and Communications' prefectural settlement
cards (Kagoshima sheet, "47 Kagoshima") and the prefecture's
fiscal situation collections as published on the ministry's
site. The second system's location was fixed at this stage as
the ministry-published collection (the prefecture does not
republish its own collection on its own site); the limitation
that both systems rest on the same national settlement
statistics is recorded in every evidence packet.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "kagoshima-prefecture"
MID = "jp-local-460001"

# Expected values in thousand yen (ratios, the index and the
# population as printed).
EXPECTED = {
    2022: {
        "total_revenue": 975_815_228,
        "total_expenditure": 921_475_579,
        "local_tax": 204_328_293,
        "formal_balance": 54_339_649,
        "carryover_resources": 33_252_489,
        "real_balance": 21_087_160,
        "real_balance_ratio": 4.4,
        "standard_fiscal_scale": 484_250_625,
        "fund_balance": 100_241_416,
        "debt_balance": 1_555_293_035,
        "current_balance_ratio": 97.8,
        "real_debt_service_ratio": 11.4,
        "future_burden_ratio": 197.8,
        "fiscal_strength_index": 0.33868,
        "population": 1_591_699,
    },
    2023: {
        "total_revenue": 901_447_777,
        "total_expenditure": 856_075_115,
        "local_tax": 204_841_000,
        "formal_balance": 45_372_662,
        "carryover_resources": 28_978_216,
        "real_balance": 16_394_446,
        "real_balance_ratio": 3.4,
        "standard_fiscal_scale": 483_573_931,
        "fund_balance": 106_871_884,
        "debt_balance": 1_518_702_368,
        "current_balance_ratio": 96.7,
        "real_debt_service_ratio": 11.4,
        "future_burden_ratio": 196.2,
        "fiscal_strength_index": 0.34012,
        "population": 1_576_361,
    },
    2024: {
        "total_revenue": 895_408_514,
        "total_expenditure": 855_245_218,
        "local_tax": 213_042_789,
        "formal_balance": 40_163_296,
        "carryover_resources": 27_654_671,
        "real_balance": 12_508_625,
        "real_balance_ratio": 2.6,
        "standard_fiscal_scale": 489_321_864,
        "fund_balance": 127_066_077,
        "debt_balance": 1_488_986_625,
        "current_balance_ratio": 98.2,
        "real_debt_service_ratio": 11.1,
        "future_burden_ratio": 190.1,
        "fiscal_strength_index": 0.35726,
        "population": 1_558_920,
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
            f"kagoshima-pref-mic-settlement-card-fy{fy}",
            f"kagoshima-pref-fiscal-situation-collection-fy{fy}",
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
    # service, miscellaneous expenses, the separated income
    # allocation grant, the light oil tax grant and the
    # special ward adjustment grant are "-" in all three
    # years. The automobile acquisition tax grant is present
    # only in FY2023 (44,152 thousand yen) and "-" in FY2022
    # and FY2024, so the purpose breakdown holds 19
    # categories in FY2022/FY2024 and 20 in FY2023.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 19
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    # Equity investments are printed in FY2022 and FY2023 but
    # "-" in FY2024, so the nature breakdown holds 18
    # categories in FY2022/FY2023 and 17 in FY2024.
    assert len(records[(2022, "expenditure_by_nature")]["breakdown"]) == 18
    assert len(records[(2023, "expenditure_by_nature")]["breakdown"]) == 18
    assert len(records[(2024, "expenditure_by_nature")]["breakdown"]) == 17
    for fy in (2022, 2023, 2024):
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_service" not in purpose_keys
        if fy == 2023:
            assert "automobile_acquisition_tax_grant" in purpose_keys
        else:
            assert "automobile_acquisition_tax_grant" not in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        if fy == 2024:
            assert "equity_investments" not in nature_keys
        else:
            assert "equity_investments" in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "kagoshima_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"kagoshima-pref-mic-settlement-card-fy{fy}" in ids
        assert f"kagoshima-pref-fiscal-situation-collection-fy{fy}" in ids
