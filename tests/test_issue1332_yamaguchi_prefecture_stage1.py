"""Issue #1332 stage-1 coverage for Yamaguchi Prefecture.

The prefecture had no earlier reviewed deep-dive package in this
repository (the Phase 9 plan-target records and the prefecture-
coverage entry exist separately and are untouched), so this stage
is a new registration standing on the prefecture's own published
documents alone: municipality identity, the identity review of
the top-level plan (the Yamaguchi Mirai Ishin Plan, FY2022-
FY2026), the FY2026 general-account initial budget, Governor
Muraoka Tsugumasa's current term, and the governor's manifesto
source search.

Determinations and their primary-source basis:

* Official code 350001, cross-checked at stage 0 against the
  corporate number 2000020350001 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2026-02-23 to 2030-02-22 (fourth
  term). The election of 2026-02-08 was a term-expiry election;
  Muraoka won with 414,839 votes against Arikon Machiko's
  156,398 and Okubo Masako's 28,997 (ballot-paper names), and
  the three candidates' votes sum to the valid-vote total
  600,234 (6,037 invalid votes, 606,271 ballots cast, 606,286
  voters, turnout 56.29 percent, 1,077,146 eligible voters),
  per the prefectural election commission's final tally and
  final voter results, cross-checked against the federation of
  prefectural election commissions' governor list. Both the
  start date (2026-02-23) and the expiry (2030-02-22) are
  printed directly in the prefectural election commission's
  list of term-expiry dates, which also resolves the stage-0
  discrepancy in secondary sources (an election article giving
  24 February 2026) against the official list.
* FY2026 initial budget: general account 786,294,830 thousand
  yen and prefectural tax revenue 198,827,267 thousand yen.
  Both exact thousand-yen values are printed in Article 1 and
  Table 1 of Bill No. 1; the fifteen revenue items sum to the
  printed total and the eleven prefectural-tax items sum to
  the printed tax figure, and the prefecture's official
  "Yamaguchi Prefecture Finances" (May 2026) booklet prints
  the same values. The bill was passed on 2026-03-19 in the
  March 2026 regular session with the wording 「可決」, per the
  assembly's official bill-result table (the faction-level
  vote table shows the Japanese Communist Party, the Social
  Democratic Party and Shimin Rengo against).
* Plan identity: the top-level plan is the Yamaguchi Mirai
  Ishin Plan, the comprehensive plan for FY2022-FY2026, with
  eight chapters and twenty Ishin projects under three reform
  pillars in Chapter 5. A successor plan (Yamaguchi Mirai
  Yakushin Plan, FY2026-FY2030) was published in draft on
  2025-11-25 and is to be adopted by March 2027. The Phase 9
  target statements (279) are a separate, untouched layer.
* The 2026 governor election bulletin was published on the
  prefectural election commission's special election site; the
  site has closed but both bulletin PDFs are still served and
  were verified byte-identical to the Wayback Machine's
  election-day captures, so the manifesto source search is
  source_registered; promise extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "yamaguchi-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_yamaguchi_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-350001"
    assert municipality["official_code"] == "350001"
    assert municipality["name_ja"] == "山口県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.yamaguchi.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "yamaguchi_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_yamaguchi_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-350001-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-350001-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-350001-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-350001"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "yamaguchi-pref-budget-2026-bill",
            "yamaguchi-pref-budget-2026-finance-booklet",
            "yamaguchi-pref-assembly-2026-bill-results",
            "yamaguchi-pref-assembly-2026-faction-votes",
        ]

    assert revenue["amount_yen"] == 786_294_830_000
    assert expenditure["amount_yen"] == 786_294_830_000
    assert tax["amount_yen"] == 198_827_267_000
    assert "議案第1号" in revenue["note"]
    assert "2026年3月19日" in revenue["note"]
    assert "可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "198,827,267千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_yamaguchi_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-350001-fiscal-2026-total-revenue",
        "jp-local-350001-fiscal-2026-local-tax",
        "jp-local-350001-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_yamaguchi_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase33-yamaguchi-plan-review"
    assert review["official_code"] == "350001"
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
    assert "やまぐち未来維新プラン" in identity["value"]
    assert "2022年度〜2026年度" in identity["value"]


def test_yamaguchi_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-350001-executive-2026-02-23"
    )
    assert term["person_name"] == "村岡 嗣政"
    assert term["office"] == "governor"
    assert term["term_start"] == "2026-02-23"
    assert term["term_end"] == "2030-02-22"
    assert term["election_date"] == "2026-02-08"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "yamaguchi-pref-governor-election-2026-bulletin-front",
        "yamaguchi-pref-governor-election-2026-bulletin-back",
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-yamaguchi-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "414,839票" in election_claim["statement"]
    assert "600,234" in election_claim["statement"]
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
        if search["id"] == "manifesto-source-search-yamaguchi-pref-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "yamaguchi-pref-governor-election-2026-bulletin-front",
        "yamaguchi-pref-governor-election-2026-bulletin-back",
    ]
    assert search["nonexistence_claim"] is False
