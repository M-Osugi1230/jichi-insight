"""Issue #1347 stage-1 settlement coverage for Oita Prefecture.

FY2022-FY2024 ordinary-account settlement records (51 records),
cross-checked between two series: the Ministry of Internal
Affairs' prefectural settlement cards (Oita Prefecture sheet)
and the prefecture's fiscal-situation collections published on
the prefecture's own official site. All overlapping indicators
matched across the three years, and the internal arithmetic
(formal balance = revenue - expenditure; real balance = formal
balance - carryover resources; purpose and nature breakdowns
summing to total expenditure; fund and debt breakdowns summing
to their totals) was verified. Two extraction gaps were closed
from the collection side: the FY2023 card extraction missed the
assembly expenditure row (1,091,980 thousand yen, present in
the collection) and the mandatory-expenses total (restored as
the sum of personnel, assistance and debt service, matching
the collection's printed total). Both series derive from the
same national settlement statistics, so the cross-check detects
transcription and aggregation errors but is not an independent
verification of the statistics themselves; this limitation is
recorded in every evidence packet.

Population convention (verified against the Shimane
registration): the population printed in the FYyyyy settlement
card is the Basic Resident Register population as of January 1
of year yyyy+1.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "oita-prefecture"

# Thousand-yen values as printed in the MIC settlement cards.
EXPECTED = {
    2022: {
        "total_revenue": 736_303_105,
        "total_expenditure": 699_396_596,
        "local_tax": 155_940_250,
        "formal_balance": 36_906_509,
        "carryover_resources": 27_979_626,
        "real_balance": 8_926_883,
        "real_balance_ratio": 2.7,
        "standard_fiscal_scale": 333_039_115,
        "fund_balance": 81_174_592,
        "debt_balance": 1_066_752_993,
        "current_balance_ratio": 92.1,
        "real_debt_service_ratio": 9.1,
        "future_burden_ratio": 163.8,
        "fiscal_strength_index": 0.37136,
        "population": 1_123_525,
    },
    2023: {
        "total_revenue": 710_291_970,
        "total_expenditure": 676_738_407,
        "local_tax": 154_042_990,
        "formal_balance": 33_553_563,
        "carryover_resources": 25_397_199,
        "real_balance": 8_156_364,
        "real_balance_ratio": 2.4,
        "standard_fiscal_scale": 334_661_515,
        "fund_balance": 84_038_129,
        "debt_balance": 1_059_728_527,
        "current_balance_ratio": 92.6,
        "real_debt_service_ratio": 9.8,
        "future_burden_ratio": 164.6,
        "fiscal_strength_index": 0.37095,
        "population": 1_112_827,
    },
    2024: {
        "total_revenue": 695_462_878,
        "total_expenditure": 659_810_364,
        "local_tax": 162_660_009,
        "formal_balance": 35_652_514,
        "carryover_resources": 26_512_862,
        "real_balance": 9_139_652,
        "real_balance_ratio": 2.7,
        "standard_fiscal_scale": 341_106_417,
        "fund_balance": 83_893_701,
        "debt_balance": 1_051_734_633,
        "current_balance_ratio": 92.3,
        "real_debt_service_ratio": 10.5,
        "future_burden_ratio": 161.9,
        "fiscal_strength_index": 0.39115,
        "population": 1_102_102,
    },
}

BREAKDOWN_COUNTS = {
    2022: {"expenditure_by_purpose": 20, "expenditure_by_nature": 18},
    2023: {"expenditure_by_purpose": 20, "expenditure_by_nature": 17},
    2024: {"expenditure_by_purpose": 19, "expenditure_by_nature": 18},
}

YEN_METRICS = {
    "total_revenue",
    "total_expenditure",
    "local_tax",
    "formal_balance",
    "carryover_resources",
    "real_balance",
    "standard_fiscal_scale",
    "fund_balance",
    "debt_balance",
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def records_by_year():
    records = load_json(PKG / "settlement_records.json")
    by_year = {}
    for record in records:
        by_year.setdefault(record["fiscal_year"], {})[record["metric"]] = record
    return by_year


def test_oita_settlement_record_set_is_complete():
    records = load_json(PKG / "settlement_records.json")
    assert len(records) == 51
    by_year = records_by_year()
    assert set(by_year) == {2022, 2023, 2024}
    for year_records in by_year.values():
        assert len(year_records) == 17
        for record in year_records.values():
            assert record["municipality_id"] == "jp-local-440001"
            assert record["account_type"] == "ordinary"
            assert record["stage"] == "settlement"
            assert record["review_status"] == "reviewed"
            assert record["sources"] == [
                f"oita-prefecture-mic-settlement-card-fy{record['fiscal_year']}",
                f"oita-prefecture-fiscal-situation-collection-fy{record['fiscal_year']}",
            ]


def test_oita_settlement_values_match_expected():
    by_year = records_by_year()
    for fiscal_year, expected in EXPECTED.items():
        for metric, value in expected.items():
            record = by_year[fiscal_year][metric]
            if metric in YEN_METRICS:
                assert record["unit"] == "yen"
                assert record["amount_yen"] == value * 1000, (fiscal_year, metric)
            else:
                assert record["value"] == value, (fiscal_year, metric)


def test_oita_settlement_arithmetic_is_consistent():
    by_year = records_by_year()
    for fiscal_year, year_records in by_year.items():
        revenue = year_records["total_revenue"]["amount_yen"]
        expenditure = year_records["total_expenditure"]["amount_yen"]
        assert (
            revenue - expenditure
            == year_records["formal_balance"]["amount_yen"]
        )
        assert (
            year_records["formal_balance"]["amount_yen"]
            - year_records["carryover_resources"]["amount_yen"]
            == year_records["real_balance"]["amount_yen"]
        )
        for metric, expected_count in BREAKDOWN_COUNTS[fiscal_year].items():
            breakdown = year_records[metric]["breakdown"]
            assert len(breakdown) == expected_count, (fiscal_year, metric)
        purpose = year_records["expenditure_by_purpose"]["breakdown"]
        assert sum(item["amount_yen"] for item in purpose) == expenditure
        nature = year_records["expenditure_by_nature"]["breakdown"]
        top_level = [
            item for item in nature if item["parent_key"] is None
        ]
        assert sum(item["amount_yen"] for item in top_level) == expenditure
        fund = year_records["fund_balance"]["breakdown"]
        assert (
            sum(item["amount_yen"] for item in fund)
            == year_records["fund_balance"]["amount_yen"]
        )
        debt = year_records["debt_balance"]["breakdown"]
        assert (
            sum(item["amount_yen"] for item in debt)
            == year_records["debt_balance"]["amount_yen"]
        )


def test_oita_settlement_evidence_packets_cover_records():
    packets = load_json(PKG / "settlement_evidence_packets.json")
    records = load_json(PKG / "settlement_records.json")
    assert {packet["subject_id"] for packet in packets} == {
        record["id"] for record in records
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert any(
            "独立検証にはならない" in question
            for question in packet["open_questions"]
        )
