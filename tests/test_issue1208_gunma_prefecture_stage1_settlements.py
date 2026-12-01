"""Issue #1208: Gunma cluster stage-1 extension (Gunma Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Gunma sheet) and
Gunma Prefecture's fiscal situation collections as published
on the ministry's site. All metrics agreed across both systems
for all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima, Ibaraki and Tochigi
precedents. FY2025 settlements are not registered: their
certification in the prefectural assembly is checked at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "gunma-prefecture"
MID = "jp-local-100005"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 992_572_541,
        "total_expenditure": 945_817_362,
        "local_tax": 313_467_169,
        "formal_balance": 46_755_179,
        "carryover_resources": 15_104_497,
        "real_balance": 31_650_682,
        "real_balance_ratio": 7.0,
        "standard_fiscal_scale": 452_996_546,
        "fund_balance": 90_593_288,
        "debt_balance": 1_290_443_745,
        "current_balance_ratio": 92.9,
        "real_debt_service_ratio": 9.4,
        "future_burden_ratio": 144.9,
        "fiscal_strength_index": 0.59896,
        "population": 1_943_667,
    },
    2023: {
        "total_revenue": 904_925_531,
        "total_expenditure": 886_922_117,
        "local_tax": 321_552_570,
        "formal_balance": 18_003_414,
        "carryover_resources": 7_746_701,
        "real_balance": 10_256_713,
        "real_balance_ratio": 2.2,
        "standard_fiscal_scale": 459_270_457,
        "fund_balance": 127_109_625,
        "debt_balance": 1_256_227_047,
        "current_balance_ratio": 90.7,
        "real_debt_service_ratio": 9.3,
        "future_burden_ratio": 133.6,
        "fiscal_strength_index": 0.59,
        "population": 1_930_976,
    },
    2024: {
        "total_revenue": 900_241_340,
        "total_expenditure": 881_483_396,
        "local_tax": 336_958_649,
        "formal_balance": 18_757_944,
        "carryover_resources": 10_805_563,
        "real_balance": 7_952_381,
        "real_balance_ratio": 1.7,
        "standard_fiscal_scale": 470_478_105,
        "fund_balance": 123_062_568,
        "debt_balance": 1_218_965_564,
        "current_balance_ratio": 91.9,
        "real_debt_service_ratio": 9.2,
        "future_burden_ratio": 130.0,
        "fiscal_strength_index": 0.61,
        "population": 1_919_232,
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
            f"gunma-prefecture-mic-settlement-card-fy{fy}",
            f"gunma-prefecture-fiscal-situation-collection-fy{fy}",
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
    # Categories printed as "-" on the card are excluded; the
    # automobile acquisition tax grant is "-" in FY2024 only.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    for fy in (2022, 2023, 2024):
        # 投資及び出資金 carries a value in all three years, so the
        # nature breakdown holds 18 categories (the Ibaraki shape).
        nature = records[(fy, "expenditure_by_nature")]["breakdown"]
        assert len(nature) == 18
        nature_keys = {b["key"] for b in nature}
        assert "equity_investments" in nature_keys
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_service" not in purpose_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "gunma_prefecture_finance_sources.json")
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"gunma-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"gunma-prefecture-fiscal-situation-collection-fy{fy}" in ids
