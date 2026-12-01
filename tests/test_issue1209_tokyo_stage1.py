"""Issue #1209: Tokyo cluster stage 1 (Tokyo Metropolis).

Registers the FY2026 general-account initial budget (total and
metropolitan tax from the Bureau of Finance's enacted-budget
outline, the Reiwa 8 Budget Outline published in April 2026;
the fourteen revenue items sum to the printed total
9,653,000,000 thousand yen, and Bill No. 1 of the Reiwa 8
first regular session of the Tokyo Metropolitan Assembly
passed on 2026-03-27 with the official outcome wording
"原案可決" in the assembly's bill-result list), the identity
review of the top-level plan (2050 Tokyo Strategy, adopted
2025-03-28), and Governor Koike Yuriko's current term
(2024-07-31 to 2028-07-30; 2,918,015 votes in the 2024-07-07
election).

The official election bulletin survives on the metropolitan
election commission's site as four PDFs (14 pages in total)
and is registered with their SHA-256 digests; Koike's panel
is on page 3 of the first file, and the candidate panels are
image-only, so promise registration is a later stage. The
term end is stated directly in the federation of prefectural
election commissions' governor list and cross-checked
against the metropolitan commission's own term-expiry list;
the term start is a construction from the previous term's
expiry (2024-07-30, the expiry date the commission itself
published as the reason for the 2024 election) and stays an
open question. The municipality code 130001 is cross-checked
against the corporate number 8000020130001, which embeds it.
The FY2022-FY2024 settlements were registered by the stage-1
extension and are covered by the settlements test.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tokyo-prefecture"
MID = "jp-local-130001"
TERM_ID = "jp-local-130001-executive-2024-07-31"
BULLETIN = "tokyo-governor-election-2024-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "130001"
    assert municipality["name_ja"] == "東京都"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-02"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 9_653_000_000_000
    assert by_metric["total_expenditure"]["amount_yen"] == 9_653_000_000_000
    assert by_metric["local_tax"]["amount_yen"] == 7_385_632_321_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The figures are the enacted budget's printed values in
    # the Bureau of Finance's budget outline; the official
    # outcome wording in the assembly's bill-result list is
    # "原案可決", not an assumed wording, and the proposal-stage
    # round numbers are not used.
    assert "予算概要" in by_metric["total_revenue"]["note"]
    assert "「原案可決」" in by_metric["total_revenue"]["note"]
    # The tax figure is printed at thousand-yen precision in
    # the outline's revenue table, whose fourteen items sum to
    # the printed total.
    assert "検算済み" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "130001"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    # Stage 1 fixed the plan's identity and the structure of its
    # published policy-target list; stage 2 (Issue #1209) added the
    # implementation-layer and progress-governance records when it
    # registered the individual targets.
    assert roles == {"current_plan_identity", "policy_structure",
                     "implementation_layer", "progress_governance"}
    joined = " ".join(r["statement"] for r in review["records"])
    assert "2050東京戦略" in joined
    assert "政策目標304件" in joined or "304件の政策目標" in joined


def test_governor_term_registration() -> None:
    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "小池 百合子"
    assert term["term_start"] == "2024-07-31"
    assert term["term_end"] == "2028-07-30"
    assert term["election_date"] == "2024-07-07"
    assert term["status"] == "current"
    # The 2024 bulletin survives on the election commission's
    # official site and is connected to this term.
    assert term["manifesto_source_ids"] == [BULLETIN]
    assert len(term["sources"]) == 4

    packets = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(c for c in packet["claims"] if c["field"] == "election_date")
    # The vote count is printed in the metropolitan election
    # commission's official results page. The printed candidate
    # votes sum to 6,823,241.929 against the official valid-vote
    # total 6,823,242, so no checksum match is claimed.
    assert "2,918,015票" in election_claim["statement"]
    assert "0.071" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2028年7月30日" in term_end_claims[0]["statement"]
    # The start date is a construction from the previous term's
    # expiry; the open question records that no official document
    # printing the start day itself has been located.
    assert packet["open_questions"]


def test_manifesto_source_search_registration() -> None:
    searches = load_json(
        ROOT / "data" / "entities" / "executives" / "manifesto_source_searches.json"
    )
    search = next(
        s for s in searches if s["id"] == "manifesto-source-search-tokyo-governor-2024"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json(ROOT / "data" / "catalog" / "executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    assert "66aacc91e58864c40cef20bc532a39314b409091dbfae899763bb0eaa8532262" in record["notes"]


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "tokyo_prefecture_finance_sources.json")
    assert catalog["scope"] == "cluster26-tokyo-deep-dive"
    assert len(catalog["records"]) == 15
    assert all(r["municipality_key"] == "tokyo-prefecture" for r in catalog["records"])
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
