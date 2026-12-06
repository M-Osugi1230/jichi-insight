"""Issue #1318 stage-1 settlement coverage for Shimane Prefecture.

The FY2022-FY2024 ordinary-account settlements (51 records:
17 metrics x 3 years) are cross-checked between the Ministry of
Internal Affairs and Communications' prefectural settlement cards
(Shimane sheet) and the prefecture's fiscal situation collections
as published on the ministry's site. The prefecture does not
publish its own collection workbook on its own site, so the
second system's location was fixed at this stage as the
ministry-published collection; the limitation that both systems
rest on the same national settlement statistics is recorded in
every evidence packet.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "shimane-prefecture"
MID = "jp-local-320005"

# Expected values in thousand yen (ratios, the index and the
# population as printed).
EXPECTED = {
    2022: {
        "total_revenue": 599_893_659,
        "total_expenditure": 563_955_467,
        "local_tax": 92_761_529,
        "formal_balance": 35_938_192,
        "carryover_resources": 15_202_763,
        "real_balance": 20_735_429,
        "real_balance_ratio": 7.5,
        "standard_fiscal_scale": 277_976_278,
        "fund_balance": 45_182_681,
        "debt_balance": 885_995_537,
        "current_balance_ratio": 90.1,
        "real_debt_service_ratio": 6.4,
        "future_burden_ratio": 165.1,
        "fiscal_strength_index": 0.25373,
        "population": 658_809,
    },
    2023: {
        "total_revenue": 561_454_234,
        "total_expenditure": 528_059_488,
        "local_tax": 95_698_824,
        "formal_balance": 33_394_746,
        "carryover_resources": 15_875_164,
        "real_balance": 17_519_582,
        "real_balance_ratio": 6.3,
        "standard_fiscal_scale": 276_422_240,
        "fund_balance": 52_691_446,
        "debt_balance": 870_481_785,
        "current_balance_ratio": 86.4,
        "real_debt_service_ratio": 6.5,
        "future_burden_ratio": 161.8,
        "fiscal_strength_index": 0.25491,
        "population": 650_624,
    },
    2024: {
        "total_revenue": 537_598_706,
        "total_expenditure": 509_639_149,
        "local_tax": 97_623_606,
        "formal_balance": 27_959_557,
        "carryover_resources": 13_945_154,
        "real_balance": 14_014_403,
        "real_balance_ratio": 5.0,
        "standard_fiscal_scale": 279_820_319,
        "fund_balance": 53_895_939,
        "debt_balance": 855_565_816,
        "current_balance_ratio": 89.2,
        "real_debt_service_ratio": 7.0,
        "future_burden_ratio": 157.9,
        "fiscal_strength_index": 0.27455,
        "population": 642_590,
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
            f"shimane-prefecture-mic-settlement-card-fy{fy}",
            f"shimane-prefecture-fiscal-situation-collection-fy{fy}",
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
    # acquisition tax grant is present only in FY2023 (22,529
    # thousand yen) and "-" in FY2022/FY2024, so the purpose
    # breakdown holds 20 categories in FY2022/FY2024 and 21 in
    # FY2023.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 20
    # 前年度繰上充用金 and 失業対策事業費 are "-" in all three
    # years, so the nature breakdown holds 18 categories.
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 18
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


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "shimane_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"shimane-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"shimane-prefecture-fiscal-situation-collection-fy{fy}" in ids
