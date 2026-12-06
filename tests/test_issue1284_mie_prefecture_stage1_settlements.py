"""Issue #1284: Mie cluster stage-1 extension (Mie Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Mie sheet) and
Mie Prefecture's fiscal situation collections as published on
the ministry's site. All metrics agreed across both systems for
all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Tokushima, Ibaraki, Tochigi,
Gunma, Toyama, Gifu and Nagano precedents. FY2025 settlements are
not registered: their certification in the prefectural assembly
is checked at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "mie-prefecture"
MID = "jp-local-240001"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 867_829_220,
        "total_expenditure": 829_846_648,
        "local_tax": 298_854_033,
        "formal_balance": 37_982_572,
        "carryover_resources": 19_206_098,
        "real_balance": 18_776_474,
        "real_balance_ratio": 4.2,
        "standard_fiscal_scale": 445_218_907,
        "fund_balance": 95_352_551,
        "debt_balance": 1_458_417_672,
        "current_balance_ratio": 94.3,
        "real_debt_service_ratio": 12.1,
        "future_burden_ratio": 169.4,
        "fiscal_strength_index": 0.56594,
        "population": 1_784_968,
    },
    2023: {
        "total_revenue": 807_571_927,
        "total_expenditure": 764_500_853,
        "local_tax": 303_126_320,
        "formal_balance": 43_071_074,
        "carryover_resources": 31_892_317,
        "real_balance": 11_178_757,
        "real_balance_ratio": 2.5,
        "standard_fiscal_scale": 450_753_939,
        "fund_balance": 107_532_002,
        "debt_balance": 1_443_003_790,
        "current_balance_ratio": 93.4,
        "real_debt_service_ratio": 11.6,
        "future_burden_ratio": 164.5,
        "fiscal_strength_index": 0.55804,
        "population": 1_772_427,
    },
    2024: {
        "total_revenue": 811_549_999,
        "total_expenditure": 774_973_766,
        "local_tax": 315_473_889,
        "formal_balance": 36_576_233,
        "carryover_resources": 26_698_829,
        "real_balance": 9_877_404,
        "real_balance_ratio": 2.2,
        "standard_fiscal_scale": 458_694_146,
        "fund_balance": 118_416_029,
        "debt_balance": 1_429_523_407,
        "current_balance_ratio": 93.8,
        "real_debt_service_ratio": 11.3,
        "future_burden_ratio": 164.4,
        "fiscal_strength_index": 0.57393,
        "population": 1_757_527,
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
            f"mie-prefecture-mic-settlement-card-fy{fy}",
            f"mie-prefecture-fiscal-situation-collection-fy{fy}",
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
    # miscellaneous payments line holds a value only in FY2022
    # and the automobile acquisition tax grant only in FY2022
    # and FY2023, so the purpose breakdown holds 21 categories
    # in FY2022, 20 in FY2023 and 19 in FY2024. Fire service,
    # the prior-year advance, the separated income allocation
    # grant, the special local consumption tax grant, the light
    # oil tax grant and the special ward adjustment grant are
    # "-" in all three years.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 21
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    # 前年度繰上充用金 and 失業対策事業費 are "-" in all three
    # years, so the nature breakdown holds 18 categories.
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 18
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_service" not in purpose_keys
        if fy == 2022:
            assert "miscellaneous_payments" in purpose_keys
            assert "automobile_acquisition_tax_grant" in purpose_keys
        elif fy == 2023:
            assert "miscellaneous_payments" not in purpose_keys
            assert "automobile_acquisition_tax_grant" in purpose_keys
        else:
            assert "miscellaneous_payments" not in purpose_keys
            assert "automobile_acquisition_tax_grant" not in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "equity_investments" in nature_keys
        assert "prior_year_advance" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "mie_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"mie-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"mie-prefecture-fiscal-situation-collection-fy{fy}" in ids
