"""Issue #1303: Nara cluster settlements extension (Nara Prefecture).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is cross-checked
between two systems: the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Nara sheet) and
Nara Prefecture's fiscal situation collections as published on
the prefecture's official site. All metrics agreed across both
systems for all three years. Both systems rest on the same
national settlement statistics, so the cross-check detects
transcription and aggregation errors but is not an independent
verification of the statistics themselves; that limitation is
recorded in every evidence packet, following the Gifu, Nagano
and Shiga precedents.
Certification note: the FY2023 prefectural settlement was NOT
certified by the prefectural assembly (stage-0 inventory, from
the assembly newsletter). The registered figures are the
settlement-statistics values; the FY2023 records must never be
described as certified, and the non-certification is recorded in
the FY2023 total-revenue evidence packet. FY2025 settlements are
not registered: their certification is checked at stage 4.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nara-prefecture"
MID = "jp-local-290009"

# thousand-yen values as printed in both primary sources
EXPECTED = {
    2022: {
        "total_revenue": 603_570_473,
        "total_expenditure": 594_644_618,
        "local_tax": 166_178_656,
        "formal_balance": 8_925_855,
        "carryover_resources": 6_120_011,
        "real_balance": 2_805_844,
        "real_balance_ratio": 0.8,
        "standard_fiscal_scale": 336_500_795,
        "fund_balance": 188_313_884,
        "debt_balance": 975_030_903,
        "current_balance_ratio": 89.5,
        "real_debt_service_ratio": 9.5,
        "future_burden_ratio": 112.7,
        "fiscal_strength_index": 0.40953,
        "population": 1_325_385,
    },
    2023: {
        "total_revenue": 546_695_998,
        "total_expenditure": 536_284_251,
        "local_tax": 168_224_334,
        "formal_balance": 10_411_747,
        "carryover_resources": 5_540_354,
        "real_balance": 4_871_393,
        "real_balance_ratio": 1.4,
        "standard_fiscal_scale": 339_864_651,
        "fund_balance": 187_961_238,
        "debt_balance": 935_501_384,
        "current_balance_ratio": 88.6,
        "real_debt_service_ratio": 9.3,
        "future_burden_ratio": 106.1,
        "fiscal_strength_index": 0.4015,
        "population": 1_315_207,
    },
    2024: {
        "total_revenue": 575_287_133,
        "total_expenditure": 567_338_923,
        "local_tax": 177_559_443,
        "formal_balance": 7_948_210,
        "carryover_resources": 4_929_671,
        "real_balance": 3_018_539,
        "real_balance_ratio": 0.9,
        "standard_fiscal_scale": 347_203_691,
        "fund_balance": 185_826_454,
        "debt_balance": 900_214_304,
        "current_balance_ratio": 89.1,
        "real_debt_service_ratio": 8.8,
        "future_burden_ratio": 102.0,
        "fiscal_strength_index": 0.41554,
        "population": 1_303_867,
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
            f"nara-prefecture-mic-settlement-card-fy{fy}",
            f"nara-prefecture-fiscal-situation-collection-fy{fy}",
        ]
    packets = load_json(PKG / "settlement_evidence_packets.json")
    assert len(packets) == 51
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}
    for packet in packets:
        # The two-system limitation is recorded in every packet.
        assert any("独立検証にはならない" in q for q in packet["open_questions"])


def test_fy2023_non_certification_is_recorded_not_hidden() -> None:
    packets = load_json(PKG / "settlement_evidence_packets.json")
    packet = next(
        p
        for p in packets
        if p["subject_id"] == "jp-local-290009-fiscal-2023-ordinary-total-revenue"
    )
    assert any("不認定" in q for q in packet["open_questions"])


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
    # automobile acquisition tax grant is present in FY2022 and
    # FY2023 but "-" in FY2024, so the purpose breakdown holds
    # 20 categories in FY2022/FY2023 and 19 in FY2024. Fire
    # service, miscellaneous payments, the prior-year advance,
    # the separated income allocation grant, the light oil tax
    # grant and the special ward adjustment grant are "-" in
    # all three years.
    assert len(records[(2022, "expenditure_by_purpose")]["breakdown"]) == 20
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
        if fy == 2024:
            assert "automobile_acquisition_tax_grant" not in purpose_keys
        else:
            assert "automobile_acquisition_tax_grant" in purpose_keys
        nature_keys = {
            b["key"] for b in records[(fy, "expenditure_by_nature")]["breakdown"]
        }
        assert "equity_investments" in nature_keys
        assert "_prev_adv" not in nature_keys


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "nara_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"nara-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"nara-prefecture-fiscal-situation-collection-fy{fy}" in ids
