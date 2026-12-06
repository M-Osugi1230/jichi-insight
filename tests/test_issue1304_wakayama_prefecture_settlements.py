"""Issue #1304: Wakayama cluster settlements extension (Wakayama Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Wakayama sheet)
and Wakayama Prefecture's fiscal situation collections as
published on the ministry's site. All metrics agreed across
both systems for all three years. Both systems rest on the same
national settlement statistics, so the cross-check detects
transcription and aggregation errors but is not an independent
verification of the statistics themselves; that limitation is
recorded in every evidence packet, following the Shiga, Gifu
and Nagano precedents. The population values are the Basic
Resident Register populations as of 1 January of the following
calendar year, matching the collections' summary-table headings
(and the prefecture's own published FY2024 collection). FY2025
settlements are not registered: their certification in the
prefectural assembly is checked at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "wakayama-prefecture"
MID = "jp-local-300004"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 662_895_167,
        "total_expenditure": 637_231_552,
        "local_tax": 124_817_570,
        "formal_balance": 25_663_615,
        "carryover_resources": 7_538_207,
        "real_balance": 18_125_408,
        "real_balance_ratio": 5.9,
        "standard_fiscal_scale": 305_574_736,
        "fund_balance": 71_325_299,
        "debt_balance": 1_067_379_932,
        "current_balance_ratio": 93,
        "real_debt_service_ratio": 8.4,
        "future_burden_ratio": 200.1,
        "fiscal_strength_index": 0.31774,
        "population": 924_469,
    },
    2023: {
        "total_revenue": 636_274_296,
        "total_expenditure": 608_065_885,
        "local_tax": 122_077_427,
        "formal_balance": 28_208_411,
        "carryover_resources": 9_691_625,
        "real_balance": 18_516_786,
        "real_balance_ratio": 6.0,
        "standard_fiscal_scale": 306_373_803,
        "fund_balance": 81_509_951,
        "debt_balance": 1_066_647_806,
        "current_balance_ratio": 93,
        "real_debt_service_ratio": 9.5,
        "future_burden_ratio": 202,
        "fiscal_strength_index": 0.31491,
        "population": 913_297,
    },
    2024: {
        "total_revenue": 662_035_723,
        "total_expenditure": 644_047_629,
        "local_tax": 126_575_322,
        "formal_balance": 17_988_094,
        "carryover_resources": 8_274_209,
        "real_balance": 9_713_885,
        "real_balance_ratio": 3.1,
        "standard_fiscal_scale": 310_205_791,
        "fund_balance": 82_457_827,
        "debt_balance": 1_061_915_409,
        "current_balance_ratio": 94.4,
        "real_debt_service_ratio": 10.8,
        "future_burden_ratio": 200.3,
        "fiscal_strength_index": 0.32913,
        "population": 901_193,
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
            f"wakayama-prefecture-mic-settlement-card-fy{fy}",
            f"wakayama-prefecture-fiscal-situation-collection-fy{fy}",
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
    # service, miscellaneous payments, the prior-year advance,
    # the separated income allocation grant, the special local
    # consumption tax grant, the light oil tax grant and the
    # special ward adjustment grant are "-" in all three years.
    # The automobile acquisition tax grant is present in FY2022
    # (11,752 thousand yen) and FY2023 but "-" in FY2024, so the
    # purpose breakdown holds 20 categories in FY2022/FY2023 and
    # 19 in FY2024.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    # 投資及び出資金, 前年度繰上充用金 and 失業対策事業費 are "-"
    # in all three years, so the nature breakdown holds 17
    # categories.
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 17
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
        assert "equity_investments" not in nature_keys
        assert "prior_year_advance" not in nature_keys
        assert "unemployment_measures" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "wakayama_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"wakayama-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"wakayama-prefecture-fiscal-situation-collection-fy{fy}" in ids
