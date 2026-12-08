"""Issue #1362 stage-1 coverage for Kagoshima Prefecture.

The prefecture had no earlier reviewed deep-dive package in
this repository (the Phase 9 plan-target records and the
prefecture-coverage entry exist separately and are untouched),
so this stage is a new registration standing on the
prefecture's own published documents alone: municipality
identity, the identity review of the top-level plan (the
Kagoshima Future Creation Vision, revised edition), the
FY2026 general-account initial budget, Governor Shiota
Koichi's current term, and the governor's manifesto source
search.

Determinations and their primary-source basis:

* Official code 460001, printed in the corporate number
  8000020460001 on the prefecture's official site footer and
  cross-checked at stage 0.
* Governor's current term 2024-07-28 to 2028-07-27 (second
  term). The election of 2024-07-07 was a term-expiry
  election; Shiota won with 337,357 votes against Yonemaru
  Makiko's 180,608 and Hinokuchi Rika's 53,317, and the
  three candidates' votes sum to the valid-vote total
  571,282 (3,567 invalid votes, 574,849 ballots cast, 16
  ballots otherwise accounted, 574,865 voters, turnout
  44.76 percent, 1,284,427 eligible voters), per the
  Ministry of Internal Affairs and Communications' election
  results record and the prefectural election commission's
  final tally. The expiry (2028-07-27) is printed directly
  in the prefectural election commission's official list of
  term-expiry dates; the start date (2024-07-28) is a
  construction under the proviso of Article 259 of the
  Public Offices Election Act from the first term's expiry
  (2024-07-27), printed in the prefectural gazette's
  election commission notice, and is recorded as a
  construction in the evidence packet.
* FY2026 initial budget: general account 920,724,000
  thousand yen and prefectural tax revenue 170,461,071
  thousand yen. Both exact thousand-yen values are printed
  in Article 1 and Table 1 of Bill No. 22; the fifteen
  revenue items sum to the printed total and the twelve
  prefectural-tax items sum to the printed tax figure. The
  first regular session of 2026 passed the bill on
  2026-03-25 with the wording 「原案可決」, per the
  assembly's official bill page. The budget is not a
  framework (skeleton) budget.
* Plan identity: the top-level plan is the Kagoshima
  Future Creation Vision (revised edition), formulated in
  March 2018 and revised in March 2022 for a period of
  roughly ten years, with three approaches and fifteen
  pillars. The Phase 9 target statements (304) are a
  separate, untouched layer.
* No official online publication of the 2024 gubernatorial
  election bulletin could be located in the prefectural
  election commission's 2024 election pages, the
  prefectural site, general web search, election
  information sites or the Wayback Machine's capture index;
  whether a paper bulletin was issued is not determined, so
  the manifesto source search is
  no_stable_primary_source_found with no nonexistence
  claim. The governor's manifesto text carried in the
  prefecture's official plan-overview document and the
  governor's office manifesto page are the stage-3
  candidates.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "kagoshima-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_kagoshima_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-460001"
    assert municipality["official_code"] == "460001"
    assert municipality["name_ja"] == "鹿児島県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.kagoshima.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "kagoshima_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_kagoshima_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-460001-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-460001-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-460001-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-460001"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "kagoshima-pref-budget-2026-bill",
            "kagoshima-pref-budget-2026",
            "kagoshima-pref-assembly-2026-bill-results",
        ]

    assert revenue["amount_yen"] == 920_724_000_000
    assert expenditure["amount_yen"] == 920_724_000_000
    assert tax["amount_yen"] == 170_461_071_000
    assert "議案第22号" in revenue["note"]
    assert "2026年3月25日" in revenue["note"]
    assert "原案可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "170,461,071千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_kagoshima_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-460001-fiscal-2026-total-revenue",
        "jp-local-460001-fiscal-2026-local-tax",
        "jp-local-460001-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_kagoshima_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase35-kagoshima-plan-review"
    assert review["official_code"] == "460001"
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
    assert "かごしま未来創造ビジョン" in identity["value"]
    assert "改訂版" in identity["value"]
    structure = next(
        record
        for record in review["records"]
        if record["evidence_role"] == "policy_structure"
    )
    assert "15の柱" in structure["statement"]


def test_kagoshima_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-460001-executive-2024-07-28"
    )
    assert term["person_name"] == "塩田 康一"
    assert term["office"] == "governor"
    assert term["term_start"] == "2024-07-28"
    assert term["term_end"] == "2028-07-27"
    assert term["election_date"] == "2024-07-07"
    assert term["status"] == "current"
    # Stage 3 (Issue #1362) adopted the manifesto text carried in
    # the prefecture's official plan-overview document and
    # connected it to the term.
    assert term["manifesto_source_ids"] == [
        "kagoshima-pref-governor-manifesto-2024-digest"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-kagoshima-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "337,357票" in election_claim["statement"]
    assert "571,282" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    # The start date is a construction under the Article 259
    # proviso, recorded as such; only the expiry is printed
    # directly.
    assert "構成値" in start_claim["statement"]
    assert "第259条" in start_claim["statement"]
    end_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_end"
    )
    assert "直接印字" in end_claim["statement"]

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
        if search["id"] == "manifesto-source-search-kagoshima-pref-2024"
    )
    assert search["executive_term_id"] == term["id"]
    # Stage 3 adopted the plan-overview document's carried
    # manifesto text as the promise source, so the search is
    # now source_registered; the bulletin itself remains
    # unlocated and no nonexistence claim is made.
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "kagoshima-pref-governor-manifesto-2024-digest"
    ]
    assert search["nonexistence_claim"] is False
