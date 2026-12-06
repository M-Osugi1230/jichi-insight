"""Issue #1284: Mie cluster stage 1 (Mie Prefecture).

Registers the FY2026 general-account initial budget (total
and prefectural tax), the identity review of the top-level
plan (the long-term vision "Kyojin-na Umashikuni Vision
Mie" plus the mid-term strategic plan "Mie Genki Plan",
FY2022-FY2026), and Governor Ichimi Katsuyuki's current
term (2025-09-13 to 2029-09-12; 366,887 votes in the
2025-09-07 election).

The exact thousand-yen budget values come from the
prefecture's official FY2026 initial-budget outline
(document No. 4): its revenue table prints fifteen items
that sum to the printed total 892,859,132 thousand yen.
Bill No. 5 of the 2026 regular session passed on 2026-03-23
with the official outcome wording "可決" (44 for, 1 against)
in the assembly's results table; the wording is transcribed
as printed. The election was a term-expiry election, so
under the proviso of Article 259 of the Public Offices
Election Act the term runs from the day after the previous
term's expiry (2025-09-12); the expiry 2029-09-12 is stated
directly in the federation of prefectural election
commissions' governor list, and no prefectural document
printing the start date to the day was located. The three
candidates in the Ministry of Internal Affairs and
Communications' result report sum to the valid-vote total
559,820. The 2025 election bulletin is published as an
official PDF on the commission's candidate page and was
located at stage 1, so the manifesto source search is
source_registered; promise extraction is stage 3.
Settlement records are registered as the stage-1 extension
under a separate PR.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "mie-prefecture"
MID = "jp-local-240001"
TERM_ID = "jp-local-240001-executive-2025-09-13"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    # The official code was cross-checked at stage 0 against
    # the corporate number 5000020240001 printed on the
    # prefecture's official site.
    assert municipality["official_code"] == "240001"
    assert municipality["name_ja"] == "三重県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-06"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 892_859_132_000
    assert by_metric["total_expenditure"]["amount_yen"] == 892_859_132_000
    assert by_metric["local_tax"]["amount_yen"] == 315_255_000_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The assembly's results table prints the outcome wording
    # "可決" for Bill No. 5 (not "原案可決"), and the revenue
    # items of the official outline sum to the printed total.
    assert "「可決」" in by_metric["total_revenue"]["note"]
    assert "検算済み" in by_metric["total_revenue"]["note"]
    assert "議案第5号" in by_metric["total_revenue"]["note"]
    assert "315,255,000千円" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "240001"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "強じんな美し国ビジョンみえ" in joined
    assert "みえ元気プラン" in joined
    assert "56の施策" in joined


def test_governor_term_registration() -> None:
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "一見 勝之"
    # Term-expiry election: the start is a construction from
    # the previous term's expiry under the Article 259
    # proviso; the end is printed in the federation list.
    assert term["term_start"] == "2025-09-13"
    assert term["term_end"] == "2029-09-12"
    assert term["election_date"] == "2025-09-07"
    assert term["status"] == "current"
    # The 2025 bulletin is published as an official PDF on
    # the commission's candidate page and was located at
    # stage 1.
    assert term["manifesto_source_ids"] == [
        "mie-pref-governor-election-2025-bulletin"
    ]
    assert len(term["sources"]) == 6

    packets = load_json(
        ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The vote count is printed in the MIC result report, and
    # the candidates sum to the valid-vote total.
    assert "366,887票" in election_claim["statement"]
    assert "559,820票" in election_claim["statement"]
    start_claim = next(c for c in packet["claims"] if c["field"] == "term_start")
    assert "第259条ただし書" in start_claim["statement"]
    assert "2025年9月12日" in start_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2029年9月12日" in term_end_claims[0]["statement"]
    # The day-level start date remains an open question: no
    # prefectural document printing it was located.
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
        s for s in searches if s["id"] == "manifesto-source-search-mie-pref-2025"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "mie-pref-governor-election-2025-bulletin"
    ]
    assert search["nonexistence_claim"] is False


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "mie_prefecture_finance_sources.json"
    )
    assert catalog["scope"] == "cluster30-mie-deep-dive"
    assert len(catalog["records"]) == 12
    assert all(
        r["municipality_key"] == "mie-prefecture" for r in catalog["records"]
    )
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
