"""Issue #1317 stage-1 extension: Tottori Prefecture settlements.

Fifty-one ordinary-account settlement records (17 metrics x
FY2022-FY2024), each cross-checked between the Ministry of
Internal Affairs and Communications' prefectural settlement
cards (Tottori sheet) and the prefecture's fiscal situation
collections as published on the ministry's site. Every metric
agreed across both systems for all three years; the
arithmetic checks (revenue minus expenditure equals the
formal balance, the formal balance minus carryover resources
equals the real balance, purpose and nature breakdowns
summing to total expenditure, fund components summing to the
fund balance, debt components summing to the debt balance)
all pass. For FY2023 the current balance ratio is the
headline 87.5 in both systems; the card's parenthetical
variant (87.9, excluding certain bonds) is not registered.
The population figures are the Basic Resident Register
populations as of 1 January of the following calendar year.
Both systems rest on the same national settlement statistics,
so the cross-check detects transcription and aggregation
errors but is not an independent verification of the
statistics themselves; this limitation is recorded in every
settlement evidence packet.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tottori-prefecture"

METRICS = {
    "total-revenue", "total-expenditure", "local-tax", "formal-balance",
    "carryover-resources", "real-balance", "real-balance-ratio",
    "standard-fiscal-scale", "fund-balance", "debt-balance",
    "current-balance-ratio", "real-debt-service-ratio",
    "future-burden-ratio", "fiscal-strength-index", "population",
    "expenditure-by-purpose", "expenditure-by-nature",
}

EXPECTED = {
    2022: {
        "total-revenue": 405_728_488_000,
        "total-expenditure": 383_422_974_000,
        "local-tax": 73_631_922_000,
        "formal-balance": 22_305_514_000,
        "real-balance": 14_223_252_000,
        "current-balance-ratio": 87.4,
        "fiscal-strength-index": 0.27043,
        "population": 546_558,
    },
    2023: {
        "total-revenue": 389_626_524_000,
        "total-expenditure": 370_967_375_000,
        "local-tax": 74_007_924_000,
        "formal-balance": 18_659_149_000,
        "real-balance": 9_404_147_000,
        "current-balance-ratio": 87.5,
        "fiscal-strength-index": 0.26812,
        "population": 540_207,
    },
    2024: {
        "total-revenue": 388_615_120_000,
        "total-expenditure": 375_323_514_000,
        "local-tax": 76_972_437_000,
        "formal-balance": 13_291_606_000,
        "real-balance": 6_480_452_000,
        "current-balance-ratio": 88.1,
        "fiscal-strength-index": 0.28178,
        "population": 534_003,
    },
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def records_by_year(records, year):
    return {
        record["id"].split(f"fiscal-{year}-ordinary-")[1]: record
        for record in records
        if record["fiscal_year"] == year
    }


def test_tottori_settlement_records_cover_51_metrics():
    records = load_json(PKG / "settlement_records.json")
    assert len(records) == 51
    for year in (2022, 2023, 2024):
        by_metric = records_by_year(records, year)
        assert set(by_metric) == METRICS
        for record in by_metric.values():
            assert record["municipality_id"] == "jp-local-310000"
            assert record["stage"] == "settlement"
            assert record["account_type"] == "ordinary"
            assert record["review_status"] == "reviewed"
            assert record["sources"] == [
                f"tottori-prefecture-mic-settlement-card-fy{year}",
                f"tottori-prefecture-fiscal-situation-collection-fy{year}",
            ]


def test_tottori_settlement_headline_values():
    records = load_json(PKG / "settlement_records.json")
    for year, expected in EXPECTED.items():
        by_metric = records_by_year(records, year)
        for slug, value in expected.items():
            record = by_metric[slug]
            if slug in ("current-balance-ratio", "fiscal-strength-index", "population"):
                assert record["value"] == value, (year, slug)
            else:
                assert record["amount_yen"] == value, (year, slug)


def test_tottori_settlement_arithmetic_checks():
    records = load_json(PKG / "settlement_records.json")
    for year in (2022, 2023, 2024):
        by_metric = records_by_year(records, year)
        assert (
            by_metric["total-revenue"]["amount_yen"]
            - by_metric["total-expenditure"]["amount_yen"]
            == by_metric["formal-balance"]["amount_yen"]
        )
        assert (
            by_metric["formal-balance"]["amount_yen"]
            - by_metric["carryover-resources"]["amount_yen"]
            == by_metric["real-balance"]["amount_yen"]
        )
        for slug in ("expenditure-by-purpose", "expenditure-by-nature"):
            top = by_metric[slug]["breakdown"]
            if slug == "expenditure-by-purpose":
                total = sum(item["amount_yen"] for item in top)
            else:
                total = sum(
                    item["amount_yen"]
                    for item in top
                    if item["parent_key"] is None
                )
            assert total == by_metric["total-expenditure"]["amount_yen"]
        fund = by_metric["fund-balance"]
        assert (
            sum(item["amount_yen"] for item in fund["breakdown"])
            == fund["amount_yen"]
        )
        debt = by_metric["debt-balance"]
        assert (
            sum(item["amount_yen"] for item in debt["breakdown"])
            == debt["amount_yen"]
        )


def test_tottori_settlement_packets_cover_records():
    records = load_json(PKG / "settlement_records.json")
    packets = load_json(PKG / "settlement_evidence_packets.json")
    assert len(packets) == 51
    assert {packet["subject_id"] for packet in packets} == {
        record["id"] for record in records
    }
    for packet in packets:
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]
        assert any(
            "独立検証にはならない" in question
            for question in packet["open_questions"]
        )
