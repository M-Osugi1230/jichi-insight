"""Issue #1361 stage-1 coverage for Miyazaki Prefecture.

The prefecture had no earlier reviewed deep-dive package in
this repository (the Phase 9 plan-target records and the
prefecture-coverage entry exist separately and are untouched),
so this stage is a new registration standing on the
prefecture's own published documents alone: municipality
identity, the identity review of the top-level plan (the
Miyazaki Prefecture Comprehensive Plan 2023), the FY2026
general-account initial budget, Governor Kono Shunji's
current term, and the governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 450006, cross-checked at stage 0 against the
  corporate number 4000020450006 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2023-01-21 to 2027-01-20 (fourth
  term). The election of 2022-12-25 was a term-expiry
  election; Kono won with 258,646 votes against
  Higashikokubaru Hideo's 235,602 and Super Crazy-kun's
  7,679, and the three candidates' votes sum to the printed
  total of 501,927 votes on the prefectural election
  commission's final tally. The expiry (2027-01-20) is
  printed directly in the commission's official term-expiry
  list (as of 2026-01-01); the start date is a construction
  under Article 259 of the Public Offices Election Act (the
  day after the previous term's expiry in the term chain),
  recorded as such in the evidence packet. The next
  gubernatorial election is in progress (voting
  2026-12-27); only the current term is registered.
* FY2026 initial budget: general account 689,950,000
  thousand yen and prefectural tax revenue 111,610,000
  thousand yen. Both exact thousand-yen values are printed
  in Article 1 and Table 1 of Bill No. 1 (the budget
  outline); the fourteen revenue items sum to the printed
  total and the eleven prefectural-tax items sum to the
  printed tax figure, and the prefecture's official FY2026
  initial budget overview prints the same total. The bill
  was submitted by Governor Kono on 2026-02-20 and passed
  on 2026-03-19 in the February 2026 regular session with
  the wording 「原案可決」, per the assembly's official
  bill-result page and faction vote table (the vote date
  follows the session schedule). It is not a framework
  (skeleton) budget.
* Plan identity: the top-level plan is the Miyazaki
  Prefecture Comprehensive Plan 2023, composed of the
  Long-Term Vision (September 2022, looking to 2040) and
  the Action Plan for FY2023-FY2026 with five priority
  programmes, which also serves as the regional
  revitalisation comprehensive strategy. The Phase 9 target
  statements (543) are a separate, untouched layer.
* The 2022 governor election bulletin is issued by law, but
  no stable primary source (official copy, Wayback capture
  of the official URL, or a digest-verified copy) could be
  located, so the manifesto source search is
  no_stable_primary_source_found with no nonexistence
  claim; the search is re-checked at stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "miyazaki-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_miyazaki_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-450006"
    assert municipality["official_code"] == "450006"
    assert municipality["name_ja"] == "宮崎県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.miyazaki.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "miyazaki_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_miyazaki_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-450006-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-450006-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-450006-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-450006"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "miyazaki-pref-budget-2026-bill",
            "miyazaki-pref-budget-2026",
            "miyazaki-pref-assembly-2026-bill-results",
        ]

    assert revenue["amount_yen"] == 689_950_000_000
    assert expenditure["amount_yen"] == 689_950_000_000
    assert tax["amount_yen"] == 111_610_000_000
    assert "議案第1号" in revenue["note"]
    assert "2026年3月19日" in revenue["note"]
    assert "原案可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "111,610,000千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_miyazaki_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-450006-fiscal-2026-total-revenue",
        "jp-local-450006-fiscal-2026-local-tax",
        "jp-local-450006-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_miyazaki_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase35-miyazaki-plan-review"
    assert review["official_code"] == "450006"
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
    assert "宮崎県総合計画2023" in identity["value"]
    assert "2023年度〜2026年度" in identity["value"]


def test_miyazaki_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-450006-executive-2023-01-21"
    )
    assert term["person_name"] == "河野 俊嗣"
    assert term["office"] == "governor"
    assert term["term_start"] == "2023-01-21"
    assert term["term_end"] == "2027-01-20"
    assert term["election_date"] == "2022-12-25"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-miyazaki-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "258,646票" in election_claim["statement"]
    assert "501,927" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    # The start date is an Article 259 construction, recorded
    # as such; the expiry is the directly printed value.
    assert "構成" in start_claim["statement"]
    end_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_end"
    )
    assert "直接印字" in end_claim["statement"]
    assert packet["open_questions"]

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
        if search["id"] == "manifesto-source-search-miyazaki-pref-2022"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
