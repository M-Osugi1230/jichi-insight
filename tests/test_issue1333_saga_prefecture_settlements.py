"""Issue #1333 stage-1 settlement coverage for Saga Prefecture.

FY2022-FY2024 ordinary-account settlement records (51 records),
cross-checked between two series: the Ministry of Internal
Affairs' prefectural settlement cards (Saga Prefecture sheet)
and the prefecture's fiscal-situation collections published on
the MIC site. All 17 indicators matched across the three years,
and the internal arithmetic (formal balance = revenue -
expenditure; real balance = formal balance - carryover
resources; purpose and nature breakdowns summing to total
expenditure; fund and debt breakdowns summing to their totals)
was verified. Both series derive from the same national
settlement statistics, so the cross-check detects transcription
and aggregation errors but is not an independent verification of
the statistics themselves; this limitation is recorded in every
evidence packet.

Population convention (verified against the Shimane
registration): the population printed in the FYyyyy settlement
card is the Basic Resident Register population as of January 1
of year yyyy+1.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "saga-prefecture"

# Thousand-yen values as printed in the MIC settlement cards.
EXPECTED = {
    2022: {
        "total_revenue": 613_699_133,
        "total_expenditure": 595_781_190,
        "local_tax": 118_994_050,
        "formal_balance": 17_917_943,
        "carryover_resources": 6_837_437,
        "real_balance": 11_080_506,
        "real_balance_ratio": 4.2,
        "standard_fiscal_scale": 266_020_003,
        "fund_balance": 72_733_802,
        "debt_balance": 760_417_763,
        "current_balance_ratio": 93.5,
        "real_debt_service_ratio": 8.9,
        "future_burden_ratio": 133.3,
        "fiscal_strength_index": 0.34091,
        "population": 806_877,
    },
    2023: {
        "total_revenue": 555_571_022,
        "total_expenditure": 539_531_062,
        "local_tax": 119_740_424,
        "formal_balance": 16_039_960,
        "carryover_resources": 6_400_755,
        "real_balance": 9_639_205,
        "real_balance_ratio": 3.6,
        "standard_fiscal_scale": 267_714_418,
        "fund_balance": 75_455_768,
        "debt_balance": 750_843_598,
        "current_balance_ratio": 93.9,
        "real_debt_service_ratio": 9.7,
        "future_burden_ratio": 135.3,
        "fiscal_strength_index": 0.34120,
        "population": 801_051,
    },
    2024: {
        "total_revenue": 540_929_298,
        "total_expenditure": 528_311_388,
        "local_tax": 125_820_794,
        "formal_balance": 12_617_910,
        "carryover_resources": 6_510_115,
        "real_balance": 6_107_795,
        "real_balance_ratio": 2.2,
        "standard_fiscal_scale": 274_027_726,
        "fund_balance": 64_053_631,
        "debt_balance": 737_606_809,
        "current_balance_ratio": 96.0,
        "real_debt_service_ratio": 10.6,
        "future_burden_ratio": 137.2,
        "fiscal_strength_index": 0.36078,
        "population": 794_252,
    },
}

BREAKDOWN_COUNTS = {
    2022: {"expenditure_by_purpose": 20, "expenditure_by_nature": 17},
    2023: {"expenditure_by_purpose": 20, "expenditure_by_nature": 18},
    2024: {"expenditure_by_purpose": 19, "expenditure_by_nature": 17},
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


def test_saga_settlement_record_set_is_complete():
    records = load_json(PKG / "settlement_records.json")
    assert len(records) == 51
    by_year = records_by_year()
    assert set(by_year) == {2022, 2023, 2024}
    for year_records in by_year.values():
        assert len(year_records) == 17
        for record in year_records.values():
            assert record["municipality_id"] == "jp-local-410000"
            assert record["account_type"] == "ordinary"
            assert record["stage"] == "settlement"
            assert record["review_status"] == "reviewed"
            assert record["sources"] == [
                f"saga-prefecture-mic-settlement-card-fy{record['fiscal_year']}",
                f"saga-prefecture-fiscal-situation-collection-fy{record['fiscal_year']}",
            ]


def test_saga_settlement_values_match_expected():
    by_year = records_by_year()
    for fiscal_year, expected in EXPECTED.items():
        for metric, value in expected.items():
            record = by_year[fiscal_year][metric]
            if metric in YEN_METRICS:
                assert record["unit"] == "yen"
                assert record["amount_yen"] == value * 1000, (fiscal_year, metric)
            else:
                assert record["value"] == value, (fiscal_year, metric)


def test_saga_settlement_arithmetic_is_consistent():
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


def test_saga_settlement_evidence_packets_cover_records():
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
