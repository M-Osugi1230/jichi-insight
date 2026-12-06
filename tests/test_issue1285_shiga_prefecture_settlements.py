"""Issue #1285: Shiga cluster settlements extension (Shiga Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Shiga sheet) and
Shiga Prefecture's fiscal situation collections as published on
the ministry's site. All metrics agreed across both systems for
all three years. Both systems rest on the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; that limitation is recorded in every
evidence packet, following the Gifu and Nagano precedents.
FY2025 settlements are not registered: their certification in
the prefectural assembly is checked at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "shiga-prefecture"
MID = "jp-local-250007"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 683_731_180,
        "total_expenditure": 678_985_794,
        "local_tax": 224_245_283,
        "formal_balance": 4_745_386,
        "carryover_resources": 3_695_786,
        "real_balance": 1_049_600,
        "real_balance_ratio": 0.3,
        "standard_fiscal_scale": 346_850_325,
        "fund_balance": 88_514_298,
        "debt_balance": 1_082_258_068,
        "current_balance_ratio": 90.3,
        "real_debt_service_ratio": 10.9,
        "future_burden_ratio": 185.8,
        "fiscal_strength_index": 0.53361,
        "population": 1_413_989,
    },
    2023: {
        "total_revenue": 620_385_624,
        "total_expenditure": 611_976_612,
        "local_tax": 226_462_804,
        "formal_balance": 8_409_012,
        "carryover_resources": 7_318_187,
        "real_balance": 1_090_825,
        "real_balance_ratio": 0.3,
        "standard_fiscal_scale": 352_918_448,
        "fund_balance": 92_388_084,
        "debt_balance": 1_065_931_172,
        "current_balance_ratio": 92.4,
        "real_debt_service_ratio": 11.3,
        "future_burden_ratio": 183.3,
        "fiscal_strength_index": 0.52627,
        "population": 1_410_534,
    },
    2024: {
        "total_revenue": 629_756_938,
        "total_expenditure": 621_956_154,
        "local_tax": 235_997_514,
        "formal_balance": 7_800_784,
        "carryover_resources": 6_698_804,
        "real_balance": 1_101_980,
        "real_balance_ratio": 0.3,
        "standard_fiscal_scale": 363_762_355,
        "fund_balance": 94_893_134,
        "debt_balance": 1_054_757_015,
        "current_balance_ratio": 91.9,
        "real_debt_service_ratio": 11.2,
        "future_burden_ratio": 178.5,
        "fiscal_strength_index": 0.54888,
        "population": 1_405_246,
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
            f"shiga-prefecture-mic-settlement-card-fy{fy}",
            f"shiga-prefecture-fiscal-situation-collection-fy{fy}",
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
    # automobile acquisition tax grant is "-" in FY2022 and
    # FY2024 but present in FY2023, so the purpose breakdown
    # holds 19 categories in FY2022/FY2024 and 20 in FY2023.
    # Fire service, miscellaneous payments, the prior-year
    # advance, the separated income allocation grant, the
    # special local consumption tax grant, the light oil tax
    # grant and the special ward adjustment grant are "-" in
    # all three years.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 19
    assert len(records[(2023, "expenditure_by_purpose")]["breakdown"]) == 20
    assert len(records[(2024, "expenditure_by_purpose")]["breakdown"]) == 19
    # 前年度繰上充用金 and 失業対策事業費 are "-" in all three
    # years, so the nature breakdown holds 18 categories.
    for fy in (2022, 2023, 2024):
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 18
        purpose_keys = {
            b["key"] for b in records[(fy, "expenditure_by_purpose")]["breakdown"]
        }
        assert "fire_services" not in purpose_keys
        if fy == 2023:
            assert "automobile_acquisition_tax_grant" in purpose_keys
        else:
            assert "automobile_acquisition_tax_grant" not in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "equity_investments" in nature_keys
        assert "previous_year_advance" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "shiga_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"shiga-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"shiga-prefecture-fiscal-situation-collection-fy{fy}" in ids
