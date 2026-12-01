"""Issue #1209: Tokyo cluster stage-1 extension (Tokyo Metropolis).

Registers the FY2022-FY2024 ordinary-account settlements
(17 metrics x 3 years = 51 records). Every value is
cross-checked between the Ministry of Internal Affairs and
Communications' prefectural settlement cards (Tokyo sheet) and
Tokyo's fiscal situation collections as published on the
ministry's site, at thousand-yen precision, and additionally
against the Bureau of Finance's annual financial reports,
which publish the headline figures rounded to 億円. The two
ministry-statistics systems agree on every metric for all
three years. The annual financial reports agree on every
figure they print except the carryover resources and the real
balance, where Tokyo publishes its own values (the real
balance is presented as essentially balanced); the records
adopt the settlement statistics and the evidence packets
record the divergence. Both ministry systems rest on the same
national settlement statistics and the annual reports are
rounded summaries of the same statistics, so the cross-check
detects transcription and aggregation errors but is not an
independent verification of the statistics themselves; that
limitation is recorded in every evidence packet.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tokyo-prefecture"
MID = "jp-local-130001"

# thousand-yen values as printed in both ministry-statistics sources
EXPECTED = {
    2022: {
        "total_revenue": 9_755_045_494,
        "total_expenditure": 9_188_314_158,
        "local_tax": 6_186_895_771,
        "formal_balance": 566_731_336,
        "carryover_resources": 280_004_720,
        "real_balance": 286_726_616,
        "real_balance_ratio": 7.1,
        "standard_fiscal_scale": 4_028_123_502,
        "fund_balance": 2_361_531_791,
        "debt_balance": 3_817_840_341,
        "current_balance_ratio": 79.5,
        "real_debt_service_ratio": 1.2,
        "future_burden_ratio": 17.3,
        "fiscal_strength_index": 1.06397,
        "population": 13_841_665,
    },
    2023: {
        "total_revenue": 8_898_726_626,
        "total_expenditure": 8_353_285_707,
        "local_tax": 6_345_075_503,
        "formal_balance": 545_440_919,
        "carryover_resources": 259_781_199,
        "real_balance": 285_659_720,
        "real_balance_ratio": 6.7,
        "standard_fiscal_scale": 4_232_272_381,
        "fund_balance": 2_593_793_379,
        "debt_balance": 3_709_474_184,
        "current_balance_ratio": 81.3,
        "real_debt_service_ratio": 1.3,
        "future_burden_ratio": 9.7,
        "fiscal_strength_index": 1.10065,
        "population": 13_911_902,
    },
    2024: {
        "total_revenue": 9_533_664_698,
        "total_expenditure": 8_888_808_019,
        "local_tax": 6_884_829_311,
        "formal_balance": 644_856_679,
        "carryover_resources": 226_657_904,
        "real_balance": 418_198_775,
        "real_balance_ratio": 9.4,
        "standard_fiscal_scale": 4_461_185_035,
        "fund_balance": 2_528_117_913,
        "debt_balance": 3_467_550_417,
        "current_balance_ratio": 80.3,
        "real_debt_service_ratio": 1.2,
        "future_burden_ratio": 13.6,
        "fiscal_strength_index": 1.21132,
        "population": 14_002_534,
    },
}

# metrics the annual financial reports do not print
NO_REPORT_METRICS = {
    "real_balance_ratio",
    "standard_fiscal_scale",
    "fiscal_strength_index",
    "population",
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
        expected_sources = [
            f"tokyo-prefecture-mic-settlement-card-fy{fy}",
            f"tokyo-prefecture-fiscal-situation-collection-fy{fy}",
        ]
        if record["metric"] not in NO_REPORT_METRICS:
            expected_sources.append(
                f"tokyo-prefecture-annual-financial-report-fy{fy}"
            )
        assert record["sources"] == expected_sources
    packets = load_json(PKG / "settlement_evidence_packets.json")
    assert len(packets) == 51
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}
    for packet in packets:
        # The cross-check limitation is recorded in every packet.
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
    for fy in (2022, 2023, 2024):
        purpose = records[(fy, "expenditure_by_purpose")]["breakdown"]
        assert len(purpose) == 23
        purpose_keys = {b["key"] for b in purpose}
        # Tokyo performs fire services itself and pays the special-ward
        # fiscal adjustment grant, unlike other prefectures.
        assert "fire_service" in purpose_keys
        assert "special_ward_fiscal_adjustment_grant" in purpose_keys
        assert len(records[(fy, "expenditure_by_nature")]["breakdown"]) == 18
        # The debt-redemption fund is not carried in the ordinary-account
        # fund balances (it is offset against bond balances), so the fund
        # breakdown has two categories.
        fund_keys = {
            b["key"] for b in records[(fy, "fund_balance")]["breakdown"]
        }
        assert fund_keys == {
            "fiscal_adjustment_fund",
            "other_specific_purpose_funds",
        }
        # Tokyo has no temporary fiscal measures bonds outstanding: the
        # collections print the balance excluding them at the same amount
        # as the total balance.
        debt = {
            b["key"]: b["amount_yen"]
            for b in records[(fy, "debt_balance")]["breakdown"]
        }
        assert debt["temporary_fiscal_measures_bonds"] == 0
        assert debt["bonds_excluding_temporary_fiscal"] == records[
            (fy, "debt_balance")
        ]["amount_yen"]


def test_annual_report_divergence_is_recorded() -> None:
    packets = load_json(PKG / "settlement_evidence_packets.json")
    by_subject = {p["subject_id"]: p for p in packets}
    for fy in (2022, 2023, 2024):
        for metric in ("carryover_resources", "real_balance"):
            packet = by_subject[f"{MID}-fiscal-{fy}-ordinary-{metric.replace('_', '-')}"]
            assert any(
                "公表値の差異" in q for q in packet["open_questions"]
            ), (fy, metric)


def test_settlement_sources_in_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "tokyo_prefecture_finance_sources.json"
    )
    ids = {r["id"] for r in catalog["records"]}
    for fy in (2022, 2023, 2024):
        assert f"tokyo-prefecture-mic-settlement-card-fy{fy}" in ids
        assert f"tokyo-prefecture-fiscal-situation-collection-fy{fy}" in ids
        assert f"tokyo-prefecture-annual-financial-report-fy{fy}" in ids
