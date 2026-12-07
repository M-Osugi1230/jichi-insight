"""Issue #1346 stage-1 coverage for Nagasaki Prefecture.

The prefecture had no earlier reviewed deep-dive package in
this repository (the Phase 9 plan-target records and the
prefecture-coverage entry exist separately and are untouched),
so this stage is a new registration standing on the
prefecture's own published documents alone: municipality
identity, the identity review of the top-level plan (the
Nagasaki Prefecture Comprehensive Plan "Minna no Mirai-zu
2030", FY2026-FY2030), the FY2026 general-account initial
budget, Governor Hirata Ken's current term, and the
governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 420000, cross-checked at stage 0 against the
  corporate number 4000020420000 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2026-03-02 to 2030-03-01 (first
  term). The election of 2026-02-08 was a term-expiry
  election in which the incumbent lost; Hirata won with
  287,134 votes against Oishi Kengo's 280,346 and Tsutsui
  Ryosuke's 26,390 (ballot-paper names), and the three
  candidates' votes sum to the valid-vote total 593,870
  (10,646 invalid votes, 604,516 ballots cast, 14 ballots
  otherwise accounted, 604,530 voters, turnout 57.27
  percent, 1,055,583 eligible voters), per the prefectural
  election commission's final tally and final voter
  results. Both the start date (2026-03-02) and the expiry
  (2030-03-01) are printed directly on the prefecture's
  official election page, which states the next governor's
  term runs from 2 March 2026 to 1 March 2030.
* FY2026 initial budget: general account 708,963,230
  thousand yen and prefectural tax revenue 134,975,400
  thousand yen. Both exact thousand-yen values are printed
  in Article 1 of Bill No. 1; the fifteen revenue items sum
  to the printed total and the eleven prefectural-tax items
  sum to the printed tax figure, and the prefecture's
  official FY2026 initial budget overview prints the same
  total. The bill was submitted by Governor Hirata on
  2026-03-11 and passed on 2026-03-30 in the March 2026
  regular session with the wording 「原案可決」, per the
  assembly's official bill-result table. It is the
  framework (skeleton) budget of a governor who took office
  on 2026-03-02 after the February election.
* Plan identity: the top-level plan is the Nagasaki
  Prefecture Comprehensive Plan "Minna no Mirai-zu 2030"
  for FY2026-FY2030, which also serves as the third-phase
  regional revitalisation comprehensive strategy, with
  five pillars (children, livelihood, work, vibrancy,
  communities) and 45 measures. The Phase 9 target
  statements (673) are a separate, untouched layer.
* The 2026 governor election bulletin was published on the
  prefectural election commission's official page, but the
  official file now returns 404 and no capture of that URL
  exists in the Wayback Machine; the identical bulletin
  served from the Senkyo Dot Com CDN was verified
  byte-identical to the Wayback Machine's election-period
  capture of 2026-02-09, so the manifesto source search is
  source_registered; promise extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nagasaki-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_nagasaki_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-420000"
    assert municipality["official_code"] == "420000"
    assert municipality["name_ja"] == "長崎県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.nagasaki.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "nagasaki_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_nagasaki_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-420000-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-420000-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-420000-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-420000"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "nagasaki-pref-budget-2026-bill",
            "nagasaki-pref-budget-2026",
            "nagasaki-pref-assembly-2026-bill-results",
        ]

    assert revenue["amount_yen"] == 708_963_230_000
    assert expenditure["amount_yen"] == 708_963_230_000
    assert tax["amount_yen"] == 134_975_400_000
    assert "第1号議案" in revenue["note"]
    assert "2026年3月30日" in revenue["note"]
    assert "原案可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "134,975,400千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_nagasaki_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-420000-fiscal-2026-total-revenue",
        "jp-local-420000-fiscal-2026-local-tax",
        "jp-local-420000-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_nagasaki_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase34-nagasaki-plan-review"
    assert review["official_code"] == "420000"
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
    assert "みんなの未来図2030" in identity["value"]
    assert "2026年度〜2030年度" in identity["value"]


def test_nagasaki_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-420000-executive-2026-03-02"
    )
    assert term["person_name"] == "平田 研"
    assert term["office"] == "governor"
    assert term["term_start"] == "2026-03-02"
    assert term["term_end"] == "2030-03-01"
    assert term["election_date"] == "2026-02-08"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "nagasaki-pref-governor-election-2026-bulletin",
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-nagasaki-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "287,134票" in election_claim["statement"]
    assert "593,870" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    assert "直接印字" in start_claim["statement"]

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
        if search["id"] == "manifesto-source-search-nagasaki-pref-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "nagasaki-pref-governor-election-2026-bulletin",
    ]
    assert search["nonexistence_claim"] is False
