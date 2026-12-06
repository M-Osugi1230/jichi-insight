"""Issue #1318 stage-1 coverage for Shimane Prefecture.

The prefecture had no earlier reviewed deep-dive package in this
repository (the Phase 9 plan-target records and the prefecture-
coverage entry exist separately and are untouched), so this stage
is a new registration standing on the prefecture's own published
documents alone: municipality identity, the identity review of
the top-level plan (the Second Shimane Sousei Plan, adopted
March 2025, FY2025-FY2029), the FY2026 general-account initial
budget, Governor Maruyama Tatsuya's current term, and the
governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 320005, cross-checked at stage 0 against the
  corporate number 1000020320005 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2023-04-30 to 2027-04-29 (second
  term). The election of 2023-04-09 was a term-expiry election;
  Maruyama won with 251,545 votes against Mukose Shin'ichi's
  29,964 and Moriya Masaaki's 10,083 (ballot-paper names), and
  the three candidates' votes sum to the valid-vote total
  291,592 (6,844 invalid votes, 298,436 ballots cast, 298,438
  voters, turnout 54.96 percent, 543,020 eligible voters), per
  the prefectural election commission's official final tally,
  cross-checked against the commission's election record, the
  winner notification (Election Commission Notification No.
  47, prefectural gazette extra No. 60) and the federation of
  prefectural election commissions' governor list. The expiry
  2027-04-29 is printed directly in the federation's list. The
  start 2023-04-30 is constructed under the proviso of Article
  259 of the Public Offices Election Act from the previous
  term's expiry (2023-04-29); the gazette extra No. 34
  (Notification No. 11) states the election was held on term
  expiry, and the construction is recorded in the evidence
  packet.
* FY2026 initial budget: general account 492,402,590 thousand
  yen and prefectural tax revenue 84,438,801 thousand yen.
  Both exact thousand-yen values are printed in the
  prefecture's official initial-budget breakdown table; the
  fifteen revenue items sum to the printed total, and the June
  supplementary budget's breakdown table carries the same
  initial tax figure unchanged. The bill is Bill No. 3; the
  plenary of 2026-03-12 passed it as proposed (「原案可決」)
  with 30 votes for and 3 against in the assembly's per-member
  voting table.
* Plan identity: the top-level plan is the Second Shimane
  Sousei Plan, adopted in March 2025 for FY2025-FY2029, with
  one future vision, three pillars and eight basic goals. The
  Phase 9 target statements (16) are a separate, untouched
  layer.
* The 2023 governor election bulletin is published on the
  prefecture's official site (issuance confirmed by the
  Election Commission notifications in the prefectural gazette
  extra No. 34), so the manifesto source search is
  source_registered; promise extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "shimane-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_shimane_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-320005"
    assert municipality["official_code"] == "320005"
    assert municipality["name_ja"] == "島根県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.shimane.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "shimane_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_shimane_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-320005-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-320005-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-320005-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-320005"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "shimane-pref-budget-2026-breakdown",
            "shimane-pref-assembly-2026-vote-results",
            "shimane-pref-assembly-2026-member-votes",
        ]

    assert revenue["amount_yen"] == 492_402_590_000
    assert expenditure["amount_yen"] == 492_402_590_000
    assert tax["amount_yen"] == 84_438_801_000
    assert "第3号議案" in revenue["note"]
    assert "2026年3月12日" in revenue["note"]
    assert "原案可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "84,438,801千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_shimane_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-320005-fiscal-2026-total-revenue",
        "jp-local-320005-fiscal-2026-local-tax",
        "jp-local-320005-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_shimane_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase32-shimane-plan-review"
    assert review["official_code"] == "320005"
    assert review["review_status"] == "reviewed"
    roles = {record["evidence_role"] for record in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    identity = next(
        record
        for record in review["records"]
        if record["evidence_role"] == "current_plan_identity"
    )
    assert "第2期島根創生計画" in identity["value"]
    assert "2025年3月策定" in identity["value"]


def test_shimane_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-320005-executive-2023-04-30"
    )
    assert term["person_name"] == "丸山 達也"
    assert term["office"] == "governor"
    assert term["term_start"] == "2023-04-30"
    assert term["term_end"] == "2027-04-29"
    assert term["election_date"] == "2023-04-09"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "shimane-pref-governor-election-2023-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-shimane-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "251,545票" in election_claim["statement"]
    assert "291,592" in election_claim["statement"]

    searches = load_json(
        ROOT
        / "data"
        / "entities"
        / "executives"
        / "manifesto_source_searches.json"
    )
    search = next(
        search
        for search in searches
        if search["id"] == "manifesto-source-search-shimane-pref-2023"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "shimane-pref-governor-election-2023-bulletin"
    ]
    assert search["nonexistence_claim"] is False
