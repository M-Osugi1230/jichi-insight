"""Issue #1186: Tochigi cluster stage 1 (Tochigi Prefecture).

Registers the FY2026 general-account initial budget (total and
prefectural tax from Tochigi Prefectural Gazette No. 691, Public
Notice No. 156, which publishes the enacted budget; the fifteen
revenue items sum to the printed total 960,680,000 thousand yen,
and Bill No. 1 of the 412th regular session was passed on
2026-03-19 with the official outcome wording "可決" in the
assembly's bill-result list), the identity review of the
top-level plan (Shin Tochigi Mirai Souzou Plan, FY2026-FY2030),
and Governor Fukuda Tomikazu's current term (2024-12-09 to
2028-12-08; 413,985 votes in the 2024-11-17 election, the two
candidates summing to the valid-vote total 494,886).

The official election bulletin survives on the prefectural
election commission's special election site and is registered
with its SHA-256 digest; its candidate panels are image-only,
so promise registration is a later stage. The term end is
stated directly in the federation of prefectural election
commissions' governor list and cross-checked against Utsunomiya
City's official upcoming-elections table; the term start is a
construction from the previous term's expiry and stays an open
question. The FY2022-FY2024 settlements were registered
afterwards in the stage-1 extension (see
test_issue1186_tochigi_prefecture_stage1_settlements.py);
FY2025 settlements were still before the settlement special
committee and remain pending.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tochigi-prefecture"
MID = "jp-local-090000"
TERM_ID = "jp-local-090000-executive-2024-12-09"
BULLETIN = "tochigi-pref-governor-election-2024-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "090000"
    assert municipality["name_ja"] == "栃木県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-01"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 960_680_000_000
    assert by_metric["total_expenditure"]["amount_yen"] == 960_680_000_000
    assert by_metric["local_tax"]["amount_yen"] == 280_000_000_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The enacted budget is published in Prefectural Gazette
    # No. 691 (Public Notice No. 156); the official outcome
    # wording in the assembly's bill-result list is "可決",
    # not an assumed "原案可決".
    assert "公報第691号" in by_metric["total_revenue"]["note"]
    assert "「可決」" in by_metric["total_revenue"]["note"]
    # The tax figure is printed at thousand-yen precision in the
    # gazette's revenue table, whose fifteen items sum to the
    # printed total.
    assert "検算済み" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "090000"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "新とちぎ未来創造プラン" in joined
    assert "重点戦略5項目" in joined
    assert "人づくり戦略" in joined


def test_governor_term_registration() -> None:
    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "福田 富一"
    assert term["term_start"] == "2024-12-09"
    assert term["term_end"] == "2028-12-08"
    assert term["election_date"] == "2024-11-17"
    assert term["status"] == "current"
    # The 2024 bulletin survives on the election commission's
    # official special election site and is connected to this term.
    assert term["manifesto_source_ids"] == [BULLETIN]
    assert len(term["sources"]) == 4

    packets = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(c for c in packet["claims"] if c["field"] == "election_date")
    # The vote count is printed in the prefectural election
    # commission's official final vote-count report, and the
    # candidates sum to the valid-vote total.
    assert "413,985票" in election_claim["statement"]
    assert "494,886票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2028年12月8日" in term_end_claims[0]["statement"]
    # The start date is a construction from the previous term's
    # expiry; the open question records that no official document
    # printing the start day itself has been located.
    assert packet["open_questions"]


def test_manifesto_source_search_registration() -> None:
    searches = load_json(
        ROOT / "data" / "entities" / "executives" / "manifesto_source_searches.json"
    )
    search = next(
        s for s in searches if s["id"] == "manifesto-source-search-tochigi-pref-2024"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json(ROOT / "data" / "catalog" / "executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    assert "a9278043346394a8031e5fe5d241f87ee31a63ed2571c0e11ddcc35a9157e5a8" in record["notes"]


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "tochigi_prefecture_finance_sources.json")
    assert catalog["scope"] == "cluster25-tochigi-deep-dive"
    assert len(catalog["records"]) == 14
    assert all(r["municipality_key"] == "tochigi-prefecture" for r in catalog["records"])
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
