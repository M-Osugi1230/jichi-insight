"""Issue #1228: Ishikawa cluster stage 1 (Ishikawa Prefecture).

Registers the FY2026 general-account initial budget (total and
prefectural tax from Bill No. 5 of the Reiwa 8 January regular
session, submitted on 2026-01-26 by the previous governor, Hase
Hiroshi, and passed on 2026-02-13 as decision No. 10 with the
official outcome wording "原案可決" in the assembly's
bill-result list; the fifteen revenue items in Table 1 of the
bill sum to the printed total 888,910,000 thousand yen, and the
eleven prefectural-tax items sum to the printed tax figure
178,600,000 thousand yen), the identity review of the top-level
plan (Ishikawa Prefecture Growth Strategy, FY2023-FY2032, eight
strategies and fourteen major goals with KPIs), and Governor
Yamano Yukiyoshi's current term (2026-03-27 to 2030-03-26).

The budget was drafted, proposed and passed before the change
of governor, which the fiscal records and evidence packets
state explicitly. The governor's term start is printed
directly in his official profile; the term end is stated in the
prefectural election commission's term-expiry list. The
2026-03-08 election's candidate votes (Yamano 245,674) are
corroborated by the federation of prefectural election
commissions' governor list and the Kanazawa City district
count was verified on the city commission's official page, but
the prefectural commission's prefecture-wide final tally table
has not been obtained, so the candidate sum is not yet checked
against an official valid-vote total (open question). The
official election bulletin survives on the commission's
candidate-information page and is registered with its SHA-256
digest; its candidate panels are image-only, so promise
registration is stage 3. The FY2022-FY2024 settlements were
registered by the stage-1 extension and are covered by the
settlements test.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "ishikawa-prefecture"
MID = "jp-local-170003"
TERM_ID = "jp-local-170003-executive-2026-03-27"
BULLETIN = "ishikawa-pref-governor-election-2026-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "170003"
    assert municipality["name_ja"] == "石川県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-02"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 888_910_000_000
    assert by_metric["total_expenditure"]["amount_yen"] == 888_910_000_000
    assert by_metric["local_tax"]["amount_yen"] == 178_600_000_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The bill text is the primary source; the official outcome
    # wording in the assembly's bill-result list is "原案可決",
    # the bill is No. 5 (decision No. 10, 2026-02-13), and the
    # revenue items were summed against the printed total.
    assert "「原案可決」" in by_metric["total_revenue"]["note"]
    assert "議案第5号" in by_metric["total_revenue"]["note"]
    assert "検算済み" in by_metric["total_revenue"]["note"]
    # The budget predates the change of governor; the record
    # states that the previous governor proposed it.
    assert "馳浩" in by_metric["total_revenue"]["note"]
    # The tax figure is printed at thousand-yen precision in the
    # bill's revenue table, whose eleven tax items sum to the
    # printed prefectural tax total; the "effective prefectural
    # tax" concept is explicitly kept apart.
    assert "検算済み" in by_metric["local_tax"]["note"]
    assert "55,850,000" in by_metric["local_tax"]["note"]
    assert "実質県税" in by_metric["local_tax"]["note"]
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_plan_review_records() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["official_code"] == "170003"
    assert review["review_status"] == "reviewed"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "石川県成長戦略" in joined
    assert "幸福度日本一に向けた石川の未来の創造" in joined
    assert "8つの戦略" in joined


def test_governor_term_registration() -> None:
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "山野 之義"
    assert term["term_start"] == "2026-03-27"
    assert term["term_end"] == "2030-03-26"
    assert term["election_date"] == "2026-03-08"
    assert term["status"] == "current"
    # The 2026 bulletin survives on the election commission's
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
    # The vote count is corroborated by the federation list, but
    # the prefectural final tally table is still outstanding, so
    # the claim itself records that the check is incomplete.
    assert "245,674票" in election_claim["statement"]
    assert "検算は未了" in election_claim["statement"]
    start_claim = next(
        c for c in packet["claims"] if c["field"] == "term_start"
    )
    # Unlike most clusters, the start date is printed directly
    # in the governor's official profile.
    assert "令和8年3月27日 石川県知事に就任" in start_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2030年3月26日" in term_end_claims[0]["statement"]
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
        s for s in searches if s["id"] == "manifesto-source-search-ishikawa-pref-2026"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json(ROOT / "data" / "catalog" / "executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    assert (
        "d8a5da64f10e96c8b425eddf7d259a7d35dc2b9d355a93b1f5046dcae4a65f43"
        in record["notes"]
    )


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "ishikawa_prefecture_finance_sources.json"
    )
    assert catalog["scope"] == "cluster27-ishikawa-deep-dive"
    assert len(catalog["records"]) == 15
    assert all(
        r["municipality_key"] == "ishikawa-prefecture" for r in catalog["records"]
    )
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
