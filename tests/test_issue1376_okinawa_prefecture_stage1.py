"""Issue #1376 stage-1 coverage for Okinawa Prefecture.

The prefecture had no earlier reviewed stage-1 package in
this repository (the Phase 9/11 plan-indicator series and the
plan-based public prefecture page exist separately and are
untouched), so this stage is a new registration standing on
primary sources alone: municipality identity, the identity
review of the top-level plan (the New Okinawa 21st Century
Vision Basic Plan, the Okinawa Promotion Plan), the FY2026
general-account initial budget, Governor Koja Genta's current
term, and the governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 470007, cross-checked at stage 0 against the
  corporate number 1000020470007 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2026-09-30 to 2030-09-29 (first
  term). At the election of 2026-09-13 Koja defeated the
  incumbent Tamaki Denny with 423,124 votes against 276,060;
  the six candidates' votes (423,124 + 276,060 + 4,657 +
  3,542 + 2,467 + 2,270) sum to the 712,120 valid votes on
  the prefectural election commission's final tally
  (corrected edition of 2026-09-16), and the federation of
  prefectural election commissions prints the same vote
  count and the 61.57% turnout. The expiry (2030-09-29) is
  printed directly in the federation's governor list; the
  start date is constructed as the day after the
  predecessor's expiry (2026-09-29), consistent with the
  governor profile page updated 2026-09-30, and both facts
  are recorded in the evidence packet. The MIC's official
  governor-election results compilation had not published
  this election as of 2026-12-08, which is recorded as an
  open question. Only the current term is registered.
* FY2026 initial budget: general account 946,780,000
  thousand yen and prefectural tax revenue 178,192,000
  thousand yen (18.8% of revenue). The enacted figures are
  printed in Tables 1-2 of the prefectural gazette's
  "Fiscal Circumstances" booklet (extra No. 21 of
  2026-06-15); the sixteen revenue items of Table 2 sum to
  the printed total, and the prefecture's official budget
  overview prints the same total (946.8 billion yen). The
  budget was bill Ko No. 1 of the 1st regular session of
  2026 (10 February - 27 March 2026) and was passed on
  2026-03-27 with the minutes' wording
  「原案のとおり可決」 (the budget special committee also
  adopted an attached resolution on bill Ko No. 1
  unanimously). The tax figure is the first-category amount
  printed in the gazette; the per-item breakdown sits in
  the bill book and is not registered at this stage.
* Plan identity: the top-level plan is the New Okinawa 21st
  Century Vision Basic Plan (Okinawa Promotion Plan,
  FY2022-FY2031, under the Okinawa Promotion Special
  Measures Act). Its implementation plan is split into
  early/mid/late periods; the current mid-term plan
  (FY2025-FY2027) publishes 375 indicator series, already
  reviewed at target-statement level in Phase 9/11. The
  basic plan is under a mid-term review during FY2026, so
  stage 2 first fixes which edition to register.
* The 2026 gubernatorial election bulletin is officially
  published by the prefectural election commission (two
  pages, image PDF), so the manifesto source search is
  source_registered and the bulletin is connected to the
  term; pledge extraction is stage 3 work.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "okinawa-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_okinawa_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-470007"
    assert municipality["official_code"] == "470007"
    assert municipality["name_ja"] == "沖縄県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.okinawa.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "okinawa_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_okinawa_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-470007-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-470007-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-470007-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-470007"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "okinawa-pref-budget-2026-fiscal-report",
            "okinawa-pref-budget-2026",
            "okinawa-pref-assembly-2026-minutes",
        ]

    assert revenue["amount_yen"] == 946_780_000_000
    assert expenditure["amount_yen"] == 946_780_000_000
    assert tax["amount_yen"] == 178_192_000_000
    assert "甲第1号" in revenue["note"]
    assert "2026年3月27日" in revenue["note"]
    assert "原案のとおり可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "178,192,000千円" in tax["note"]
    assert "構成比18.8%" in tax["note"]


def test_okinawa_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-470007-fiscal-2026-total-revenue",
        "jp-local-470007-fiscal-2026-local-tax",
        "jp-local-470007-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_okinawa_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase36-okinawa-plan-review"
    assert review["official_code"] == "470007"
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
    assert "新・沖縄21世紀ビジョン基本計画" in identity["value"]
    assert "2022年度〜2031年度" in identity["value"]


def test_okinawa_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-470007-executive-2026-09-30"
    )
    assert term["person_name"] == "古謝 玄太"
    assert term["office"] == "governor"
    assert term["term_start"] == "2026-09-30"
    assert term["term_end"] == "2030-09-29"
    assert term["election_date"] == "2026-09-13"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "okinawa-pref-governor-election-2026-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-okinawa-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "423,124票" in election_claim["statement"]
    assert "712,120" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    # The start date is a construction from the predecessor's
    # expiry, recorded as such; the expiry is directly printed.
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
        if search["id"] == "manifesto-source-search-okinawa-pref-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "okinawa-pref-governor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False
