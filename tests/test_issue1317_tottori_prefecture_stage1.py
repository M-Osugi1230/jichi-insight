"""Issue #1317 stage-1 coverage for Tottori Prefecture.

The prefecture had no earlier reviewed deep-dive package in
this repository (the Phase 9 plan-target records and the
prefecture-coverage entry exist separately and are untouched),
so this stage is a new registration standing on the
prefecture's own published documents alone: municipality
identity, the identity review of the top-level plan framework
(the Future Vision as the upper document and the Kagayaku
Tottori Sozo Comprehensive Strategy, FY2024-FY2027, as the
registration source), the FY2026 general-account initial
budget, Governor Hirai Shinji's current term, and the
governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 310000, cross-checked at stage 0 against the
  corporate number 7000020310000 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2023-04-13 to 2027-04-12 (fifth
  term). Both dates are printed directly in the prefectural
  election commission's term-expiry list (start R5.4.13,
  expiry R9.4.12), and the expiry agrees with the federation
  of prefectural election commissions' governor list. The
  200,442 votes are from the election commission's official
  election record; the two candidates (Hirai 200,442,
  Fukuzumi Hideyuki 17,822) sum to the valid-vote total
  218,264 (2,897 invalid votes, 221,164 voters, turnout
  48.85 percent, 452,764 eligible voters).
* FY2026 initial budget: general account 396,087,279
  thousand yen and prefectural tax revenue 62,281,800
  thousand yen. Both exact thousand-yen values are printed
  in the revenue table of the prefecture's official budget
  outline and analysis; the sixteen revenue items sum to the
  printed total. The document is a proposal-stage document,
  but Bill No. 1 was passed unamended on 2026-03-25 by a
  standing vote of 33 to 1 with the printed decision
  「可決」 in the assembly's official vote results, so the
  proposal values are the enacted values.
* Plan identity: the prefecture has no conventional
  comprehensive plan since the 7th plan. The basic framework
  is the Tottori Prefecture Future Vision (2008, revised
  2020); measures and KPIs are carried by the local
  comprehensive strategy, currently the Kagayaku Tottori
  Sozo Comprehensive Strategy (FY2024-FY2027). The Phase 9
  target statements (91) are a separate, untouched layer.
* The 2023 governor election bulletin is still published on
  the election commission's official election record page, so
  the manifesto source search is source_registered; this
  supersedes the Phase 10 nationwide search record. Promise
  extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tottori-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_tottori_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-310000"
    assert municipality["official_code"] == "310000"
    assert municipality["name_ja"] == "鳥取県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.tottori.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "tottori_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_tottori_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-310000-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-310000-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-310000-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-310000"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "tottori-pref-budget-2026-analysis",
            "tottori-pref-assembly-2026-vote-results",
        ]

    assert revenue["amount_yen"] == 396_087_279_000
    assert expenditure["amount_yen"] == 396_087_279_000
    assert tax["amount_yen"] == 62_281_800_000
    assert "議案第1号" in revenue["note"]
    assert "2026年3月25日" in revenue["note"]
    assert "可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "62,281,800千円" in tax["note"]


def test_tottori_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-310000-fiscal-2026-total-revenue",
        "jp-local-310000-fiscal-2026-local-tax",
        "jp-local-310000-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_tottori_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase32-tottori-plan-review"
    assert review["official_code"] == "310000"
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
    assert "輝く鳥取創造総合戦略" in identity["value"]
    assert "将来ビジョン" in identity["value"]


def test_tottori_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-310000-executive-2023-04-13"
    )
    assert term["person_name"] == "平井 伸治"
    assert term["office"] == "governor"
    assert term["term_start"] == "2023-04-13"
    assert term["term_end"] == "2027-04-12"
    assert term["election_date"] == "2023-04-09"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "tottori-pref-governor-election-2023-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-tottori-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "200,442票" in election_claim["statement"]
    assert "218,264" in election_claim["statement"]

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
        if search["id"] == "manifesto-source-search-tottori-pref-2023"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "tottori-pref-governor-election-2023-bulletin"
    ]
    assert search["nonexistence_claim"] is False
