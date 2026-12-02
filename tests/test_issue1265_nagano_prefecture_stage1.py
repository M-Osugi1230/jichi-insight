"""Issue #1265: Nagano cluster stage 1 (Nagano Prefecture).

Registers the FY2026 general-account initial budget (total
and prefectural tax), the identity review of the top-level
plan (Shiawase Shinshu Sozo Plan 3.0, the prefecture's
comprehensive five-year plan for FY2023-FY2027), and
Governor Abe Shuichi's current term (2026-09-01 to
2030-08-31; 573,742 votes in the 2026-08-09 election).

The exact thousand-yen budget values are printed in the
prefecture's official budget outline of 5 February 2026;
the sixteen revenue items sum to the printed total
1,065,851,898 thousand yen. Bill No. 1 of the February 2026
regular session passed on 2026-03-12 with the official
outcome wording "可決" in the assembly's bill list (the
assembly does not print "原案可決" for this session), and
the enacted values are cross-confirmed by the
pre-supplement amount column of the June 2026
supplementary-budget outline. The budget was compiled by
Governor Abe in his fourth term, before the August 2026
election.

The election was a term-expiry election. The term start
(2026-09-01) is printed directly in the prefecture's
official list of past governors (the fourth term is shown
as ending 2026-08-31 and the fifth as starting
2026-09-01), and the expiry (2030-08-31) is stated
directly in the prefectural election commission's
term-expiry list and in the federation of prefectural
election commissions' governor list. The two candidates
in the commission's ballot-count report sum to the
valid-vote total 666,108. The 2026 election bulletin is
published as a single two-page PDF on the commission's
special election site and was located at stage 1, so the
manifesto source search is source_registered; promise
extraction is stage 3 (the PDF is an image PDF with no
text layer). Settlement records are not registered in
this stage.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nagano-prefecture"
MID = "jp-local-200000"
TERM_ID = "jp-local-200000-executive-2026-09-01"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    # The official code was cross-checked against the
    # corporate number 1000020200000 printed on the
    # prefecture's official site and against the MIC's
    # official code list.
    assert municipality["official_code"] == "200000"
    assert municipality["name_ja"] == "長野県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-02"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 1_065_851_898_000
    assert by_metric["total_expenditure"]["amount_yen"] == 1_065_851_898_000
    assert by_metric["local_tax"]["amount_yen"] == 267_255_646_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The assembly's official outcome wording for Bill
    # No. 1 is "可決" (not "原案可決"), and the revenue
    # items were summed against the printed total.
    assert "「可決」" in by_metric["total_revenue"]["note"]
    assert "検算した" in by_metric["total_revenue"]["note"]
    assert "267,255,646千円" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "200000"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "しあわせ信州創造プラン3.0" in joined
    assert "5つの政策の柱" in joined
    assert "新時代創造プロジェクト" in joined


def test_governor_term_registration() -> None:
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "阿部 守一"
    # Both endpoints are printed directly in official
    # prefectural documents (past-governors list for the
    # start, term-expiry list for the end); neither is a
    # construction.
    assert term["term_start"] == "2026-09-01"
    assert term["term_end"] == "2030-08-31"
    assert term["election_date"] == "2026-08-09"
    assert term["status"] == "current"
    # The 2026 bulletin is published as a PDF on the
    # commission's special site and was located at stage 1.
    assert term["manifesto_source_ids"] == [
        "nagano-pref-governor-election-2026-bulletin"
    ]
    assert len(term["sources"]) == 7

    packets = load_json(
        ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The vote count is printed in the prefectural election
    # commission's ballot-count report, and the candidates
    # sum to the valid-vote total.
    assert "573,742票" in election_claim["statement"]
    assert "666,108票" in election_claim["statement"]
    start_claim = next(c for c in packet["claims"] if c["field"] == "term_start")
    assert "2026年9月1日" in start_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2030年8月31日" in term_end_claims[0]["statement"]
    # The winner notice (prefectural gazette) has not been
    # retrieved at this stage and stays an open question.
    assert packet["open_questions"]


def test_manifesto_source_search_registration() -> None:
    searches = load_json(
        ROOT
        / "data"
        / "entities"
        / "executives"
        / "manifesto_source_searches.json"
    )
    search = next(
        s for s in searches if s["id"] == "manifesto-source-search-nagano-pref-2026"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "nagano-pref-governor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "nagano_prefecture_finance_sources.json"
    )
    assert catalog["scope"] == "cluster29-nagano-deep-dive"
    assert len(catalog["records"]) == 12
    assert all(
        r["municipality_key"] == "nagano-prefecture" for r in catalog["records"]
    )
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
