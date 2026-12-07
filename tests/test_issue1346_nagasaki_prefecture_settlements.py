"""Issue #1346 stage-1 settlement coverage for Nagasaki Prefecture.

The FY2022-FY2024 ordinary-account settlements (51 records:
17 metrics x 3 years) are cross-checked between the Ministry
of Internal Affairs and Communications' prefectural settlement
cards (Nagasaki sheet, "43 Nagasaki") and the prefecture's
fiscal situation collections as published on the ministry's
site. The second system's location was fixed at this stage as
the ministry-published collection; the limitation that both
systems rest on the same national settlement statistics is
recorded in every evidence packet.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nagasaki-prefecture"
MID = "jp-local-420000"

# Expected values in thousand yen (ratios, the index and the
# population as printed).
EXPECTED = {
    2022: {
        "total_revenue": 802_100_998,
        "total_expenditure": 786_301_848,
        "local_tax": 164_659_808,
        "formal_balance": 15_799_150,
        "carryover_resources": 14_496_325,
        "real_balance": 1_302_825,
        "real_balance_ratio": 0.3,
        "standard_fiscal_scale": 389_963_591,
        "fund_balance": 98_537_806,
        "debt_balance": 1_248_578_743,
        "current_balance_ratio": 94.3,
        "real_debt_service_ratio": 10.3,
        "future_burden_ratio": 178.7,
        "fiscal_strength_index": 0.33263,
        "population": 1_306_060,
    },
    2023: {
        "total_revenue": 747_602_171,
        "total_expenditure": 731_783_777,
        "local_tax": 162_149_462,
        "formal_balance": 15_818_394,
        "carryover_resources": 14_742_522,
        "real_balance": 1_075_872,
        "real_balance_ratio": 0.3,
        "standard_fiscal_scale": 390_235_323,
        "fund_balance": 100_462_383,
        "debt_balance": 1_233_325_678,
        "current_balance_ratio": 95.3,
        "real_debt_service_ratio": 10.6,
        "future_burden_ratio": 175.8,
        "fiscal_strength_index": 0.33179,
        "population": 1_289_994,
    },
    2024: {
        "total_revenue": 742_790_874,
        "total_expenditure": 725_525_376,
        "local_tax": 165_996_728,
        "formal_balance": 17_265_498,
        "carryover_resources": 16_128_397,
        "real_balance": 1_137_101,
        "real_balance_ratio": 0.3,
        "standard_fiscal_scale": 396_767_336,
        "fund_balance": 98_954_941,
        "debt_balance": 1_216_335_471,
        "current_balance_ratio": 96.7,
        "real_debt_service_ratio": 11.3,
        "future_burden_ratio": 172.5,
        "fiscal_strength_index": 0.34583,
        "population": 1_274_371,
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
            f"nagasaki-pref-mic-settlement-card-fy{fy}",
            f"nagasaki-pref-fiscal-situation-collection-fy{fy}",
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
    # allocation grant, the special local consumption tax
    # grant, the light oil tax grant and the special ward
    # adjustment grant are "-" in all three years. The
    # automobile acquisition tax grant is present in FY2022
    # and FY2023 and "-" in FY2024, so the purpose breakdown
    # holds 21 categories in FY2022/FY2023 and 20 in FY2024.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 20
    # Equity investments are non-zero in all three years, so
    # the nature breakdown holds 18 categories (the prior-year
    # advance and unemployment measures are "-" throughout).
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 18
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire" not in purpose_keys
        if fy == 2024:
            assert "automobile_acquisition_tax_grant" not in purpose_keys
        else:
            assert "automobile_acquisition_tax_grant" in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "equity_investments" in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "nagasaki_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"nagasaki-pref-mic-settlement-card-fy{fy}" in ids
        assert f"nagasaki-pref-fiscal-situation-collection-fy{fy}" in ids
