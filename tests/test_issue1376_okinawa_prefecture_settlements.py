"""Issue #1376 stage-1 settlement coverage for Okinawa Prefecture.

The FY2022-FY2024 ordinary-account settlements (51 records:
17 metrics x 3 years) are cross-checked between the Ministry
of Internal Affairs and Communications' prefectural
settlement cards (Okinawa sheet, "48 Okinawa") and the
prefecture's fiscal situation collections as published on
the ministry's site. The second system's location was fixed
at this stage as the ministry-published collection; the
limitation that both systems rest on the same national
settlement statistics is recorded in every evidence packet.
Population is the Basic Resident Register population as of
1 January of the following year, as printed on the card.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "okinawa-prefecture"
MID = "jp-local-470007"

# Expected values in thousand yen (ratios, the index and the
# population as printed).
EXPECTED = {
    2022: {
        "total_revenue": 932_266_646,
        "total_expenditure": 912_192_057,
        "local_tax": 184_205_358,
        "formal_balance": 20_074_589,
        "carryover_resources": 14_457_085,
        "real_balance": 5_617_504,
        "real_balance_ratio": 1.4,
        "standard_fiscal_scale": 404_706_530,
        "fund_balance": 154_701_838,
        "debt_balance": 564_686_266,
        "current_balance_ratio": 94.8,
        "real_debt_service_ratio": 7.3,
        "future_burden_ratio": 25.9,
        "fiscal_strength_index": 0.35962,
        "population": 1_485_526,
    },
    2023: {
        "total_revenue": 862_154_876,
        "total_expenditure": 846_256_545,
        "local_tax": 186_467_987,
        "formal_balance": 15_898_331,
        "carryover_resources": 11_459_963,
        "real_balance": 4_438_368,
        "real_balance_ratio": 1.1,
        "standard_fiscal_scale": 407_514_427,
        "fund_balance": 160_575_286,
        "debt_balance": 532_505_864,
        "current_balance_ratio": 96.2,
        "real_debt_service_ratio": 7.4,
        "future_burden_ratio": 24.9,
        "fiscal_strength_index": 0.35934,
        "population": 1_485_669,
    },
    2024: {
        "total_revenue": 854_451_945,
        "total_expenditure": 839_088_656,
        "local_tax": 199_708_901,
        "formal_balance": 15_363_289,
        "carryover_resources": 11_267_149,
        "real_balance": 4_096_140,
        "real_balance_ratio": 1.0,
        "standard_fiscal_scale": 418_842_692,
        "fund_balance": 168_161_949,
        "debt_balance": 504_402_473,
        "current_balance_ratio": 96.1,
        "real_debt_service_ratio": 7.5,
        "future_burden_ratio": 24.2,
        "fiscal_strength_index": 0.38002,
        "population": 1_484_081,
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
            f"okinawa-pref-mic-settlement-card-fy{fy}",
            f"okinawa-pref-fiscal-situation-collection-fy{fy}",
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
    # service, miscellaneous expenses, the prior-year advance,
    # the separated income allocation grant, the special local
    # consumption tax grant, the light oil tax grant and the
    # special ward adjustment grant are "-" in all three
    # years. The automobile acquisition tax grant still has
    # residual values in FY2022 and FY2023 and turns "-" in
    # FY2024, and the special local consumption tax grant row
    # itself disappears from the FY2024 card, so the purpose
    # breakdown holds 20 categories in FY2022/FY2023 and 19
    # in FY2024.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    # Equity investments are "-" in all three years (as are
    # the prior-year advance and unemployment measures), so
    # the nature breakdown holds 17 categories throughout.
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 17
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire" not in purpose_keys
        if fy == 2024:
            assert "automobile_acquisition_tax_grant" not in purpose_keys
            assert "special_local_consumption_tax_grant" not in purpose_keys
        else:
            assert "automobile_acquisition_tax_grant" in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "equity_investments" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "okinawa_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"okinawa-pref-mic-settlement-card-fy{fy}" in ids
        assert f"okinawa-pref-fiscal-situation-collection-fy{fy}" in ids
