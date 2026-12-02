"""Issue #1266: Gifu cluster stage-1 extension (Gifu Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Gifu sheet) and
Gifu Prefecture's fiscal situation collections as published on
the ministry's site. All metrics agreed across both systems for
all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima, Ibaraki, Tochigi,
Gunma, Toyama and Yamanashi precedents. FY2025 settlements are
not registered: their certification in the prefectural assembly
is checked at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "gifu-prefecture"
MID = "jp-local-210005"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 981_072_160,
        "total_expenditure": 961_418_272,
        "local_tax": 302_944_618,
        "formal_balance": 19_653_888,
        "carryover_resources": 9_949_810,
        "real_balance": 9_704_078,
        "real_balance_ratio": 2.0,
        "standard_fiscal_scale": 484_482_950,
        "fund_balance": 102_223_735,
        "debt_balance": 1_747_831_790,
        "current_balance_ratio": 92.4,
        "real_debt_service_ratio": 7.2,
        "future_burden_ratio": 222.9,
        "fiscal_strength_index": 0.52697,
        "population": 1_996_682,
    },
    2023: {
        "total_revenue": 876_508_334,
        "total_expenditure": 859_178_419,
        "local_tax": 306_379_147,
        "formal_balance": 17_329_915,
        "carryover_resources": 10_040_234,
        "real_balance": 7_289_681,
        "real_balance_ratio": 1.5,
        "standard_fiscal_scale": 490_011_911,
        "fund_balance": 109_598_169,
        "debt_balance": 1_747_602_283,
        "current_balance_ratio": 92.1,
        "real_debt_service_ratio": 8.3,
        "future_burden_ratio": 223.7,
        "fiscal_strength_index": 0.52105,
        "population": 1_982_294,
    },
    2024: {
        "total_revenue": 897_648_092,
        "total_expenditure": 881_494_964,
        "local_tax": 316_024_616,
        "formal_balance": 16_153_128,
        "carryover_resources": 9_447_290,
        "real_balance": 6_705_838,
        "real_balance_ratio": 1.3,
        "standard_fiscal_scale": 499_987_218,
        "fund_balance": 104_932_751,
        "debt_balance": 1_729_795_693,
        "current_balance_ratio": 93.8,
        "real_debt_service_ratio": 9.2,
        "future_burden_ratio": 224.9,
        "fiscal_strength_index": 0.53775,
        "population": 1_967_862,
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
            f"gifu-prefecture-mic-settlement-card-fy{fy}",
            f"gifu-prefecture-fiscal-situation-collection-fy{fy}",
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
    # Categories printed as "-" on the card are excluded: the
    # automobile acquisition tax grant is "-" in FY2022 only, so
    # the purpose breakdown holds 19 categories in FY2022 and 20
    # afterwards. Fire service, miscellaneous payments, the
    # prior-year advance, the separated income allocation grant,
    # the light oil tax grant and the special ward adjustment
    # grant are "-" in all three years.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 19
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 20
    # 前年度繰上充用金 and 失業対策事業費 are "-" in all three
    # years, so the nature breakdown holds 18 categories.
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 18
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_service" not in purpose_keys
        if fy == 2022:
            assert "automobile_acquisition_tax_grant" not in purpose_keys
        else:
            assert "automobile_acquisition_tax_grant" in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "equity_investments" in nature_keys
        assert "prior_year_advance" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "gifu_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"gifu-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"gifu-prefecture-fiscal-situation-collection-fy{fy}" in ids
