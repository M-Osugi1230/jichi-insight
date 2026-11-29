"""Issue #1150: Tokushima cluster stage 1 (Tokushima Prefecture).

Registers Tokushima Prefecture's FY2022-FY2024 ordinary-account
settlements (cross-checked between the MIC settlement cards and
the prefecture's fiscal situation collections published on the
MIC site, with all arithmetic identities verified), the FY2026
general-account initial budget (total and prefectural tax from
the Finance Division's budget overview, whose fifteen revenue
items sum to the printed total; the budget passed as proposed
in the February 2026 regular session, the amendment motion
having been rejected), the identity review of the top-level
plan (Tokushima New Future Creation Comprehensive Plan), and
Governor Gotoda Masazumi's current term (2023-05-18 to
2027-05-17; 130,993 votes in the 2023-04-09 election, the four
candidates summing to the valid-vote total 327,804).

The official election bulletin survives on the prefectural
election commission's current official results page and is
registered with its SHA-256 digest; its candidate panels are
image-only, so promise registration is stage 3. The term end is
stated directly in the federation of prefectural election
commissions' governor list; the term start is a construction
from the previous term's expiry and stays an open question.
The miscellaneous-expenditures row （諸支出金） of the purpose
breakdown, small in amount, was confirmed directly in the card
after the residual against the expenditure total identified it.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tokushima-prefecture"
MID = "jp-local-360007"
TERM_ID = "jp-local-360007-executive-2023-05-18"
BULLETIN = "tokushima-pref-governor-election-2023-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def settlement(fiscal_year: int) -> dict[str, dict]:
    records = load_json(PKG / "settlement_records.json")
    return {
        r["metric"]: r
        for r in records
        if r["municipality_id"] == MID and r["fiscal_year"] == fiscal_year
    }


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "360007"
    assert municipality["name_ja"] == "徳島県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-11-29"


def test_settlement_record_count_and_coverage() -> None:
    records = load_json(PKG / "settlement_records.json")
    assert len(records) == 51
    assert {r["fiscal_year"] for r in records} == {2022, 2023, 2024}
    assert all(r["municipality_id"] == MID for r in records)
    assert all(r["account_type"] == "ordinary" for r in records)
    assert all(r["review_status"] == "reviewed" for r in records)
    ids = [r["id"] for r in records]
    assert len(set(ids)) == 51


def test_settlement_headline_values() -> None:
    expected = {
        2022: (563_618_625_000, 535_631_500_000, 103_404_880_000),
        2023: (531_810_865_000, 500_502_981_000, 105_039_537_000),
        2024: (536_935_883_000, 510_835_261_000, 107_814_162_000),
    }
    for year, (revenue, expenditure, tax) in expected.items():
        by_metric = settlement(year)
        assert by_metric["total_revenue"]["amount_yen"] == revenue
        assert by_metric["total_expenditure"]["amount_yen"] == expenditure
        assert by_metric["local_tax"]["amount_yen"] == tax


def test_settlement_arithmetic_identity() -> None:
    for year in (2022, 2023, 2024):
        by_metric = settlement(year)
        revenue = by_metric["total_revenue"]["amount_yen"]
        expenditure = by_metric["total_expenditure"]["amount_yen"]
        assert revenue - expenditure == by_metric["formal_balance"]["amount_yen"]
        formal = by_metric["formal_balance"]["amount_yen"]
        carryover = by_metric["carryover_resources"]["amount_yen"]
        assert formal - carryover == by_metric["real_balance"]["amount_yen"]
        purpose = by_metric["expenditure_by_purpose"]["breakdown"]
        assert sum(b["amount_yen"] for b in purpose) == expenditure
        nature = by_metric["expenditure_by_nature"]["breakdown"]
        top_level = [b for b in nature if b["parent_key"] is None]
        assert sum(b["amount_yen"] for b in top_level) == expenditure
        fund = by_metric["fund_balance"]["breakdown"]
        assert sum(b["amount_yen"] for b in fund) == by_metric["fund_balance"]["amount_yen"]
        assert {b["key"] for b in fund} == {
            "fiscal_adjustment_fund",
            "debt_redemption_fund",
            "other_specific_purpose_funds",
        }
        debt = by_metric["debt_balance"]["breakdown"]
        assert sum(b["amount_yen"] for b in debt) == by_metric["debt_balance"]["amount_yen"]
        assert {b["key"] for b in debt} == {
            "bonds_excluding_temporary_fiscal",
            "temporary_fiscal_measures_bonds",
        }


def test_settlement_unpublished_categories_are_not_invented() -> None:
    for year in (2022, 2023, 2024):
        by_metric = settlement(year)
        purpose_keys = {b["key"] for b in by_metric["expenditure_by_purpose"]["breakdown"]}
        # Fire services are printed as "-" for this prefecture
        # (no prefectural fire service); never zero-filled.
        assert "fire" not in purpose_keys
        # The small miscellaneous-expenditures row is printed and
        # is registered with its actual value.
        misc = next(
            b for b in by_metric["expenditure_by_purpose"]["breakdown"]
            if b["key"] == "miscellaneous_expenditures"
        )
        assert misc["amount_yen"] == {2022: 5_372_000, 2023: 5_589_000, 2024: 5_199_000}[year]
        nature_keys = {b["key"] for b in by_metric["expenditure_by_nature"]["breakdown"]}
        if year in (2022, 2023):
            # Equity investments are "-" in those years.
            assert "equity_investments" not in nature_keys
        else:
            assert "equity_investments" in nature_keys


def test_settlement_evidence_packets_cover_every_record() -> None:
    records = load_json(PKG / "settlement_records.json")
    packets = load_json(PKG / "settlement_evidence_packets.json")
    assert len(packets) == 51
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}
    for packet in packets:
        assert packet["review_status"] == "reviewed"
        for claim in packet["claims"]:
            assert claim["decision"] == "accepted"
            assert len(claim["source_ids"]) == 2


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 535_758_000_000
    assert by_metric["total_expenditure"]["amount_yen"] == 535_758_000_000
    assert by_metric["local_tax"]["amount_yen"] == 88_500_000_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The budget passed as proposed; the amendment motion was
    # rejected, as reported in the assembly newsletter No. 129.
    assert "原案可決" in by_metric["total_revenue"]["note"]
    assert "修正動議は否決" in by_metric["total_revenue"]["note"]
    # The tax figure is printed at thousand-yen precision in the
    # revenue-by-item table, whose items sum to the total.
    assert "款別内訳表" in by_metric["local_tax"]["note"]
    assert "検算済み" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "360007"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    # Stage 2 (Issue #1158) added the implementation-layer and
    # progress-governance records.
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "徳島新未来創生総合計画" in joined
    assert "戦略17" in joined
    assert "KPI" in joined


def test_governor_term_registration() -> None:
    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "後藤田 正純"
    assert term["term_start"] == "2023-05-18"
    assert term["term_end"] == "2027-05-17"
    assert term["election_date"] == "2023-04-09"
    assert term["status"] == "current"
    # The 2023 bulletin survives on the election commission's
    # official results page and is connected to this term.
    assert term["manifesto_source_ids"] == [BULLETIN]
    assert len(term["sources"]) == 4

    packets = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(c for c in packet["claims"] if c["field"] == "election_date")
    # The vote count is printed in the prefectural election
    # commission's official vote-count report, and the candidates
    # sum to the valid-vote total.
    assert "130,993票" in election_claim["statement"]
    assert "327,804票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2027年5月17日" in term_end_claims[0]["statement"]
    # The start date is a construction from the previous term's
    # expiry; the open question records that no official document
    # printing the start day itself has been located.
    assert packet["open_questions"]


def test_manifesto_source_search_registration() -> None:
    searches = load_json(
        ROOT / "data" / "entities" / "executives" / "manifesto_source_searches.json"
    )
    search = next(
        s for s in searches if s["id"] == "manifesto-source-search-tokushima-pref-2023"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json(ROOT / "data" / "catalog" / "executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    assert "9a900d41e2106b74ede6d7f254ca8958f9813960708e573a67b3a633b1c93502" in record["notes"]


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "tokushima_prefecture_finance_sources.json")
    assert catalog["scope"] == "cluster23-tokushima-deep-dive"
    assert len(catalog["records"]) == 12
    assert all(r["municipality_key"] == "tokushima-prefecture" for r in catalog["records"])
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
