"""Issue #1247: Fukui cluster stage 1 (Fukui Prefecture).

Registers the FY2026 general-account initial budget (total
and prefectural tax), the identity review of the top-level
plan (Fukui Prefecture Long-Term Vision: future vision toward
2040 adopted in July 2020, execution and regional plans
revised in March 2025 for FY2025-FY2029), and Governor Ishida
Takato's current term (2026-01-25 to 2030-01-24; 134,620
votes in the 2026-01-25 election).

The budget outline of 2026-02-19 prints only rounded
hundred-million-yen figures, so the exact thousand-yen values
are taken from the "pre-supplement amount" column of the
detailed summary in Bill No. 56 of the June 2026
supplementary-budget bill set: the fifteen revenue items sum
to the printed total 501,168,107 thousand yen, and
505,636,191 minus the first supplement's 4,468,084 gives the
same figure. Bill No. 1 of the 441st regular session passed
on 2026-03-18 with the official outcome wording "原案可決".
The budget is Governor Ishida's first, not a
predecessor-compiled one.

The election was a vacancy election after Governor Sugimoto
Tatsuji resigned on 2025-12-04. Under the main text of
Article 259 of the Public Offices Election Act the term runs
from the election day, so the start is 2026-01-25; the
prefectural election commission's term-expiry list states
the expiry 2030-01-24 directly, which is consistent only
with that start. The winner notice and inauguration on
2026-01-28 are separate events (some secondary sources give
2026-01-28 as the start date; the construction follows this
repository's Shizuoka and Hyogo vacancy-election
registrations). The three candidates in the commission's
ballot-count report sum to the valid-vote total 280,645.
The 2026 election bulletin is published per candidate on the
commission's special site and was located at stage 1, so the
manifesto source search is source_registered; promise
extraction is stage 3. Settlement records are not registered
in this stage.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "fukui-prefecture"
MID = "jp-local-180009"
TERM_ID = "jp-local-180009-executive-2026-01-25"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    # The official code was cross-checked at stage 0 against
    # the corporate number 4000020180009 on the National Tax
    # Agency's corporate-number site.
    assert municipality["official_code"] == "180009"
    assert municipality["name_ja"] == "福井県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-02"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 501_168_107_000
    assert by_metric["total_expenditure"]["amount_yen"] == 501_168_107_000
    assert by_metric["local_tax"]["amount_yen"] == 138_696_326_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The exact values come from the pre-supplement column of
    # the supplementary bill's detailed summary (the outline
    # prints only rounded figures); the outcome wording in the
    # assembly's bill-result list is "原案可決".
    assert "「原案可決」" in by_metric["total_revenue"]["note"]
    assert "検算済み" in by_metric["total_revenue"]["note"]
    assert "第56号議案" in by_metric["total_revenue"]["note"]
    assert "138,696,326千円" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "180009"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "福井県長期ビジョン" in joined
    assert "政策18" in joined
    assert "チャレンジ" in joined


def test_governor_term_registration() -> None:
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "石田 嵩人"
    # Vacancy election: the term runs from the election day
    # under Article 259 (main text), not from the 2026-01-28
    # winner notice / inauguration.
    assert term["term_start"] == "2026-01-25"
    assert term["term_end"] == "2030-01-24"
    assert term["election_date"] == "2026-01-25"
    assert term["status"] == "current"
    # The 2026 bulletin is published per candidate on the
    # commission's special site and was located at stage 1.
    assert term["manifesto_source_ids"] == [
        "fukui-pref-governor-election-2026-bulletin"
    ]
    assert len(term["sources"]) == 6

    packets = load_json(
        ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The vote count is printed in the prefectural election
    # commission's ballot-count report, and the candidates sum
    # to the valid-vote total.
    assert "134,620票" in election_claim["statement"]
    assert "280,645票" in election_claim["statement"]
    start_claim = next(c for c in packet["claims"] if c["field"] == "term_start")
    assert "第259条本文" in start_claim["statement"]
    assert "2026年1月28日" in start_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2030年1月24日" in term_end_claims[0]["statement"]
    # The uncorroborated electorate figure and the profile's
    # month-only inauguration statement stay open questions.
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
        s for s in searches if s["id"] == "manifesto-source-search-fukui-pref-2026"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "fukui-pref-governor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "fukui_prefecture_finance_sources.json"
    )
    assert catalog["scope"] == "cluster28-fukui-deep-dive"
    assert len(catalog["records"]) == 13
    assert all(
        r["municipality_key"] == "fukui-prefecture" for r in catalog["records"]
    )
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
