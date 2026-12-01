"""Issue #1208: Gunma cluster stage 1 (Gunma Prefecture).

Registers the FY2026 general-account initial budget (total and
prefectural tax from Bill No. 1 of the Reiwa 8 first (latter)
regular session, submitted on 2026-02-16 and passed on
2026-03-18 with the official outcome wording "可決" in the
assembly's bill-result list, which also publishes the
member-level votes: 44 voting, 42 for, 2 against; the fifteen
revenue items in Table 1 of the bill sum to the printed total
848,600,000 thousand yen, and the eleven prefectural-tax items
sum to the printed tax figure 280,000,000 thousand yen), the
identity review of the top-level plan (Shin Gunma
Comprehensive Plan: Vision 2021-2040 and Basic Plan
FY2021-FY2030 with seven policy pillars), and Governor
Yamamoto Ichita's current term (2023-07-28 to 2027-07-27;
363,559 votes in the 2023-07-23 election, the three candidates
summing to the valid-vote total 459,291, with 9,809 invalid
votes).

The official election bulletin survives on the prefectural
election commission's candidate-information page and is
registered with its SHA-256 digest; its candidate panels are
image-only, so promise registration is a later stage. The
term end is stated directly in the federation of prefectural
election commissions' governor list; the term start is a
construction from the previous term's expiry under the
Article 259 proviso and stays an open question. Settlement
records are not registered in this stage: FY2025 settlements
are checked at stage 4, and the FY2022-FY2024 cross-check is a
separate step whose two comparison systems both rest on the
same national settlement statistics.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "gunma-prefecture"
MID = "jp-local-100005"
TERM_ID = "jp-local-100005-executive-2023-07-28"
BULLETIN = "gunma-pref-governor-election-2023-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "100005"
    assert municipality["name_ja"] == "群馬県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-02"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 848_600_000_000
    assert by_metric["total_expenditure"]["amount_yen"] == 848_600_000_000
    assert by_metric["local_tax"]["amount_yen"] == 280_000_000_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The bill text is the primary source; the official outcome
    # wording in the assembly's bill-result list is "可決", not
    # an assumed "原案可決", and the revenue items were summed
    # against the printed total.
    assert "「可決」" in by_metric["total_revenue"]["note"]
    assert "検算済み" in by_metric["total_revenue"]["note"]
    # The tax figure is printed at thousand-yen precision in the
    # bill's revenue table, whose eleven tax items sum to the
    # printed prefectural tax total.
    assert "検算済み" in by_metric["local_tax"]["note"]
    assert "74,302,717" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "100005"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "新・群馬県総合計画" in joined
    assert "7つの政策の柱" in joined
    assert "教育イノベーションの推進と「始動人」の活躍" in joined


def test_governor_term_registration() -> None:
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "山本 一太"
    assert term["term_start"] == "2023-07-28"
    assert term["term_end"] == "2027-07-27"
    assert term["election_date"] == "2023-07-23"
    assert term["status"] == "current"
    # The 2023 bulletin survives on the election commission's
    # official candidate-information page and is connected to
    # this term.
    assert term["manifesto_source_ids"] == [BULLETIN]
    assert len(term["sources"]) == 5

    packets = load_json(
        ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
    )
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The vote count is printed in the prefectural election
    # commission's official final ballot report, and the
    # candidates sum to the valid-vote total.
    assert "363,559票" in election_claim["statement"]
    assert "459,291票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2027年7月27日" in term_end_claims[0]["statement"]
    # The start date is a construction from the previous term's
    # expiry; the open question records that no official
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
        s for s in searches if s["id"] == "manifesto-source-search-gunma-pref-2023"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json(ROOT / "data" / "catalog" / "executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    assert (
        "b1b6aebd96f429dbb49f2dd872a73643d10015f083d69ea35fe52a501aa82b36"
        in record["notes"]
    )


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "gunma_prefecture_finance_sources.json"
    )
    assert catalog["scope"] == "cluster26-gunma-deep-dive"
    assert len(catalog["records"]) == 13
    assert all(
        r["municipality_key"] == "gunma-prefecture" for r in catalog["records"]
    )
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
