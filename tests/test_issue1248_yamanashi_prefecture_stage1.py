"""Issue #1248: Yamanashi cluster stage 1 (Yamanashi Prefecture).

Registers the FY2026 general-account initial budget (total and
prefectural tax from Bill No. 27 of the Reiwa 8 February regular
session, passed on 2026-03-23 with the official outcome wording
"可決" in the assembly's bill-result list; the fifteen revenue
items in Table 1 of the bill sum to the printed total
532,117,350 thousand yen, and the twelve prefectural-tax items
sum to the printed tax figure 109,463,459 thousand yen), the
identity review of the top-level plan (Yamanashi Prefecture
Comprehensive Plan, 2023 edition, adopted on 2023-10-13 for
FY2023-FY2026, with five strategies), and Governor Nagasaki
Kotaro's current term (2023-02-17 to 2027-02-16; 215,517 votes
in the 2023-01-22 election, the three candidates summing to
the valid-vote total 351,495, with 3,701 invalid votes).

The vote count is taken from the prefectural election
commission's official ballot-count table. The term end is
stated directly in the federation of prefectural election
commissions' governor list; the term start is a construction
from the previous term's expiry under the Article 259 proviso
and stays an open question. The 2023 election bulletin is
still published on the commission's official election page,
so the manifesto source search closed as source_registered
at this stage and the bulletin is connected to the term; the
bulletin's audio-reading data (submitted by Governor Nagasaki
only) is registered alongside. Yamanashi Prefecture had no
earlier reviewed package in this repository, so this package
is a new registration. Settlement records are not registered
in this stage.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "yamanashi-prefecture"
MID = "jp-local-190004"
TERM_ID = "jp-local-190004-executive-2023-02-17"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    # The official code is cross-checked against the corporate
    # number 8000020190004 printed in the prefecture's official
    # site footer.
    assert municipality["official_code"] == "190004"
    assert municipality["name_ja"] == "山梨県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-02"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 532_117_350_000
    assert by_metric["total_expenditure"]["amount_yen"] == 532_117_350_000
    assert by_metric["local_tax"]["amount_yen"] == 109_463_459_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The bill text is the primary source; the official outcome
    # wording in the assembly's bill-result list is "可決" (not
    # "原案可決"), and the revenue items were summed against
    # the printed total.
    assert "「可決」" in by_metric["total_revenue"]["note"]
    assert "検算済み" in by_metric["total_revenue"]["note"]
    # The tax figure is printed at thousand-yen precision in the
    # bill's revenue table, whose twelve tax items sum to the
    # printed prefectural tax total.
    assert "検算済み" in by_metric["local_tax"]["note"]
    assert "40,862,800" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "190004"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "山梨県総合計画" in joined
    assert "5つの戦略" in joined
    assert "人口減少危機突破" in joined


def test_governor_term_registration() -> None:
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "長崎 幸太郎"
    assert term["term_start"] == "2023-02-17"
    assert term["term_end"] == "2027-02-16"
    assert term["election_date"] == "2023-01-22"
    assert term["status"] == "current"
    # The 2023 bulletin is still published on the prefectural
    # election commission's official election page, so it is
    # connected to the term at this stage.
    assert term["manifesto_source_ids"] == [
        "yamanashi-pref-governor-election-2023-bulletin"
    ]
    assert len(term["sources"]) == 4

    packets = load_json(
        ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The vote count is printed in the prefectural election
    # commission's official ballot-count table, and the
    # candidates sum to the valid-vote total.
    assert "215,517票" in election_claim["statement"]
    assert "351,495票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2027年2月16日" in term_end_claims[0]["statement"]
    # The start date is a construction from the previous term's
    # expiry; the open questions record that no official
    # document printing the start day itself has been located.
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
        s for s in searches if s["id"] == "manifesto-source-search-yamanashi-pref-2023"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "yamanashi-pref-governor-election-2023-bulletin"
    ]
    assert search["nonexistence_claim"] is False


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "yamanashi_prefecture_finance_sources.json"
    )
    assert catalog["scope"] == "cluster28-yamanashi-deep-dive"
    assert len(catalog["records"]) == 14
    assert all(
        r["municipality_key"] == "yamanashi-prefecture" for r in catalog["records"]
    )
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
