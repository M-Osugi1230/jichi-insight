"""Issue #1361 stage-1 settlement coverage for Miyazaki Prefecture.

The FY2022-FY2024 ordinary-account settlements (51 records:
17 metrics x 3 years) are cross-checked between the Ministry
of Internal Affairs and Communications' prefectural settlement
cards (Miyazaki sheet, "46 Miyazaki") and the prefecture's
fiscal situation collections as published on the ministry's
site. The second system's location was fixed at this stage as
the ministry-published collection; the limitation that both
systems rest on the same national settlement statistics is
recorded in every evidence packet.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "miyazaki-prefecture"
MID = "jp-local-450006"

# Expected values in thousand yen (ratios, the index and the
# population as printed).
EXPECTED = {
    2022: {
        "total_revenue": 722_275_169,
        "total_expenditure": 690_519_290,
        "local_tax": 143_712_411,
        "formal_balance": 31_755_879,
        "carryover_resources": 17_151_854,
        "real_balance": 14_604_025,
        "real_balance_ratio": 4.4,
        "standard_fiscal_scale": 332_292_602,
        "fund_balance": 135_574_550,
        "debt_balance": 838_426_432,
        "current_balance_ratio": 91,
        "real_debt_service_ratio": 11.4,
        "future_burden_ratio": 97.3,
        "fiscal_strength_index": 0.34084,
        "population": 1_068_838,
    },
    2023: {
        "total_revenue": 685_628_744,
        "total_expenditure": 656_385_854,
        "local_tax": 142_700_346,
        "formal_balance": 29_242_890,
        "carryover_resources": 15_645_638,
        "real_balance": 13_597_252,
        "real_balance_ratio": 4.1,
        "standard_fiscal_scale": 332_887_667,
        "fund_balance": 142_171_009,
        "debt_balance": 831_083_828,
        "current_balance_ratio": 89.6,
        "real_debt_service_ratio": 11.5,
        "future_burden_ratio": 97.7,
        "fiscal_strength_index": 0.3429,
        "population": 1_058_710,
    },
    2024: {
        "total_revenue": 691_666_354,
        "total_expenditure": 666_648_696,
        "local_tax": 144_730_737,
        "formal_balance": 25_017_658,
        "carryover_resources": 16_112_418,
        "real_balance": 8_905_240,
        "real_balance_ratio": 2.6,
        "standard_fiscal_scale": 338_128_930,
        "fund_balance": 138_925_635,
        "debt_balance": 838_417_104,
        "current_balance_ratio": 91.5,
        "real_debt_service_ratio": 11.6,
        "future_burden_ratio": 107.6,
        "fiscal_strength_index": 0.36028,
        "population": 1_048_347,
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
            f"miyazaki-pref-mic-settlement-card-fy{fy}",
            f"miyazaki-pref-fiscal-situation-collection-fy{fy}",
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
    # years. The automobile acquisition tax grant is "-" in
    # FY2022 and FY2024 and present in FY2023, so the purpose
    # breakdown holds 19 categories in FY2022/FY2024 and 20 in
    # FY2023.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 19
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
        if fy == 2023:
            assert "automobile_acquisition_tax_grant" in purpose_keys
        else:
            assert "automobile_acquisition_tax_grant" not in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "equity_investments" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "miyazaki_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"miyazaki-pref-mic-settlement-card-fy{fy}" in ids
        assert f"miyazaki-pref-fiscal-situation-collection-fy{fy}" in ids
