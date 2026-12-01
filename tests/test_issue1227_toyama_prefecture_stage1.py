"""Issue #1227: Toyama cluster stage 1 (Toyama Prefecture).

Registers the FY2026 general-account initial budget (total and
prefectural tax from Bill No. 1 of the Reiwa 8 February regular
session, submitted on 2026-02-24 and passed on 2026-03-23 with
the official outcome wording "原案可決" in the assembly's
bill-result list; the sixteen revenue items in Table 1 of the
bill sum to the printed total 633,815,375 thousand yen, and
the eleven prefectural-tax items sum to the printed tax figure
164,492,000 thousand yen), the identity review of the top-level
plan (Toyama Prefecture Comprehensive Plan, adopted December
2025 for FY2025-FY2029, with two policy pillars and twelve
policy fields), and Governor Nitta Hachiro's current term
(2024-11-09 to 2028-11-08; 369,908 votes in the 2024-10-27
election, the two candidates summing to the valid-vote total
455,023, with 13,076 invalid votes).

The vote count is taken from the Ministry of Internal Affairs
and Communications' official election result report, because
the prefectural election commission's own result page could
not be located on the current official site. The term end is
stated directly in the federation of prefectural election
commissions' governor list; the term start is a construction
from the previous term's expiry under the Article 259 proviso
and stays an open question. The 2024 election bulletin could
not be located on the current official site either, so the
manifesto source search stayed follow_up_required at stage 1
(no nonexistence claim); stage 3 later identified the
bulletin's official URL via the Wayback CDX index and
registered the promises. Settlement records are not
registered in this stage.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "toyama-prefecture"
MID = "jp-local-160008"
TERM_ID = "jp-local-160008-executive-2024-11-09"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    # The official code is cross-checked against the corporate
    # number 7000020160008 printed on the prefecture's site.
    assert municipality["official_code"] == "160008"
    assert municipality["name_ja"] == "富山県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-02"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 633_815_375_000
    assert by_metric["total_expenditure"]["amount_yen"] == 633_815_375_000
    assert by_metric["local_tax"]["amount_yen"] == 164_492_000_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The bill text is the primary source; the official outcome
    # wording in the assembly's bill-result list is "原案可決",
    # and the revenue items were summed against the printed
    # total.
    assert "「原案可決」" in by_metric["total_revenue"]["note"]
    assert "検算済み" in by_metric["total_revenue"]["note"]
    # The tax figure is printed at thousand-yen precision in the
    # bill's revenue table, whose eleven tax items sum to the
    # printed prefectural tax total.
    assert "検算済み" in by_metric["local_tax"]["note"]
    assert "40,531,000" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "160008"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "富山県総合計画" in joined
    assert "12の政策分野" in joined
    assert "政策評価" in joined


def test_governor_term_registration() -> None:
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "新田 八朗"
    assert term["term_start"] == "2024-11-09"
    assert term["term_end"] == "2028-11-08"
    assert term["election_date"] == "2024-10-27"
    assert term["status"] == "current"
    # The 2024 bulletin could not be located from the current
    # official site structure at stage 1; stage 3 identified the
    # official URL via the Wayback CDX index and connected it.
    assert term["manifesto_source_ids"] == [
        "toyama-pref-governor-election-2024-bulletin"
    ]
    assert len(term["sources"]) == 4

    packets = load_json(
        ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The vote count is printed in the MIC's official election
    # result report, and the candidates sum to the valid-vote
    # total.
    assert "369,908票" in election_claim["statement"]
    assert "455,023票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2028年11月8日" in term_end_claims[0]["statement"]
    # The start date is a construction from the previous term's
    # expiry; the open questions record that no official
    # document printing the start day itself has been located
    # and that the prefectural commission's own result page is
    # still unlocated.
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
        s for s in searches if s["id"] == "manifesto-source-search-toyama-pref-2024"
    )
    assert search["executive_term_id"] == TERM_ID
    # The bulletin was issued (prefectural gazette notice) but
    # its PDF could not be located from the current site
    # structure at stage 1, so the search stayed open; stage 3
    # identified the official URL via the Wayback CDX index and
    # registered the source (no nonexistence claim was made).
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "toyama-pref-governor-election-2024-bulletin"
    ]
    assert search["nonexistence_claim"] is False


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "toyama_prefecture_finance_sources.json"
    )
    assert catalog["scope"] == "cluster27-toyama-deep-dive"
    assert len(catalog["records"]) == 13
    assert all(
        r["municipality_key"] == "toyama-prefecture" for r in catalog["records"]
    )
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
