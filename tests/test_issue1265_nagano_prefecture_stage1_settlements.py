"""Issue #1265: Nagano cluster stage-1 extension (Nagano Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Nagano sheet) and
Nagano Prefecture's fiscal situation collections as published
on the ministry's site. All metrics agreed across both systems
for all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima, Ibaraki, Tochigi,
Gunma, Toyama, Fukui and Yamanashi precedents. The population
figures are the Basic Resident Register population as of
1 January of the year following each settlement year, as
printed in both systems. FY2025 settlements are not registered:
their certification in the prefectural assembly is checked
at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nagano-prefecture"
MID = "jp-local-200000"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 1_180_398_469,
        "total_expenditure": 1_156_362_770,
        "local_tax": 318_859_362,
        "formal_balance": 24_035_699,
        "carryover_resources": 14_038_469,
        "real_balance": 9_997_230,
        "real_balance_ratio": 1.9,
        "standard_fiscal_scale": 516_202_363,
        "fund_balance": 125_079_606,
        "debt_balance": 1_620_267_865,
        "current_balance_ratio": 92.4,
        "real_debt_service_ratio": 9.7,
        "future_burden_ratio": 159.2,
        "fiscal_strength_index": 0.50303,
        "population": 2_043_798,
    },
    2023: {
        "total_revenue": 1_098_347_683,
        "total_expenditure": 1_079_564_340,
        "local_tax": 321_564_070,
        "formal_balance": 18_783_343,
        "carryover_resources": 10_404_222,
        "real_balance": 8_379_121,
        "real_balance_ratio": 1.6,
        "standard_fiscal_scale": 523_193_843,
        "fund_balance": 143_933_451,
        "debt_balance": 1_602_729_663,
        "current_balance_ratio": 90.5,
        "real_debt_service_ratio": 9.4,
        "future_burden_ratio": 152.0,
        "fiscal_strength_index": 0.50417,
        "population": 2_028_135,
    },
    2024: {
        "total_revenue": 1_047_872_878,
        "total_expenditure": 1_027_999_156,
        "local_tax": 323_846_510,
        "formal_balance": 19_873_722,
        "carryover_resources": 13_007_730,
        "real_balance": 6_865_992,
        "real_balance_ratio": 1.3,
        "standard_fiscal_scale": 534_358_773,
        "fund_balance": 146_559_310,
        "debt_balance": 1_581_871_395,
        "current_balance_ratio": 92.6,
        "real_debt_service_ratio": 9.2,
        "future_burden_ratio": 147.1,
        "fiscal_strength_index": 0.52667,
        "population": 2_012_399,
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
            f"nagano-prefecture-mic-settlement-card-fy{fy}",
            f"nagano-prefecture-fiscal-situation-collection-fy{fy}",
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
    # automobile acquisition tax grant is "-" in FY2022 only;
    # fire services, the previous-year advance, the separate
    # taxation income grant, the special local consumption tax
    # grant, the light-oil tax grant and the special-ward
    # adjustment grant are "-" in all three years.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 21
    for fy in (2022, 2023, 2024):
        # 投資及び出資金, 前年度繰上充用金 and 失業対策事業費 are
        # "-" in all three years, so the nature breakdown holds
        # 17 categories.
        nature = records[(fy, "expenditure_by_nature")]["breakdown"]
        assert len(nature) == 17
        nature_keys = {b["key"] for b in nature}
        assert "equity_investments" not in nature_keys
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "miscellaneous_payments" in purpose_keys
        assert "fire_services" not in purpose_keys
    fy2022_keys = {
        b["key"] for b in records[(2022, "expenditure_by_purpose")]["breakdown"]
    }
    fy2023_keys = {
        b["key"] for b in records[(2023, "expenditure_by_purpose")]["breakdown"]
    }
    assert "automobile_acquisition_tax_grant" not in fy2022_keys
    assert "automobile_acquisition_tax_grant" in fy2023_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "nagano_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"nagano-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"nagano-prefecture-fiscal-situation-collection-fy{fy}" in ids
