"""Issue #1347 stage-1 coverage for Oita Prefecture.

The prefecture had no earlier reviewed package in this
repository (the Phase 9 plan-target records exist separately and
are untouched), so this stage is a new registration standing on
primary sources alone: municipality identity, the identity
review of the current long-term plan (the Oita Prefecture
Long-Term Comprehensive Plan "Anshin / Genki / Mirai Sozo Vision
2024", adopted September 2024, FY2024-FY2033), the FY2026
general-account initial budget, Governor Sato Kiichiro's current
term, and the governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 440001, cross-checked at stage 0 against the
  corporate number 1000020440001 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2023-04-28 to 2027-04-27 (first
  term). In the election of 2023-04-09 Sato Kiichiro won with
  271,400 votes against Adachi Kiyoshi's 202,623, and the two
  candidates' votes sum to the valid-vote total 474,023 (4,908
  invalid votes, 478,931 ballots cast, 478,940 voters including
  nine ballots taken away or otherwise unaccounted, turnout
  51.45 percent, 930,813 eligible voters), per the prefectural
  election commission's official tally (arithmetic verified).
  The start 2023-04-28 is the inauguration day, confirmed in
  the prefecture's official public-relations feature (first day
  at the office / inauguration ceremony). The expiry
  2027-04-27 is printed directly in two places: the federation
  of prefectural election commissions' governor list and the
  prefectural election commission's term-expiry list — the
  direct-print cross-check that stage 0 had left open is
  complete.
* FY2026 initial budget: general account 730,058,000 thousand
  yen and prefectural tax revenue 148,800,000 thousand yen,
  both printed in the official initial-budget description; the
  fifteen revenue items sum to the printed total (verified).
  The bill is Bill No. 1 of the February 2026 regular session;
  the assembly passed it on 2026-03-26 (「可決」) with 39 votes
  for and 2 against in the assembly's voting table.
* Plan identity: the current long-term plan is the "Anshin /
  Genki / Mirai Sozo Vision 2024" (FY2024-FY2033), adopted in
  September 2024 ahead of the previous plan's scheduled end.
  It carries 19 policies under three pillars (Anshin 7, Genki
  7, Mirai Sozo 5). The Phase 9 target indicators (159) are a
  separate, untouched layer.
* The 2023 gubernatorial election bulletin survives on the
  prefectural election commission's official site, so the
  manifesto source search is source_registered; transcribing
  the candidate column's promises is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "oita-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_oita_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-440001"
    assert municipality["official_code"] == "440001"
    assert municipality["name_ja"] == "大分県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.oita.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "oita_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_oita_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-440001-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-440001-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-440001-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-440001"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "oita-pref-budget-2026-description",
            "oita-pref-assembly-2026-bill-list",
            "oita-pref-assembly-2026-vote-results",
        ]

    assert revenue["amount_yen"] == 730_058_000_000
    assert expenditure["amount_yen"] == 730_058_000_000
    assert tax["amount_yen"] == 148_800_000_000
    assert "第1号議案" in revenue["note"]
    assert "2026年3月26日" in revenue["note"]
    assert "可決" in revenue["note"]
    assert "賛成39・反対2" in revenue["note"]
    assert "検算" in revenue["note"]
    assert "148,800,000千円" not in tax["note"]  # tax note cites the bill only
    assert "第1号議案" in tax["note"]


def test_oita_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-440001-fiscal-2026-total-revenue",
        "jp-local-440001-fiscal-2026-local-tax",
        "jp-local-440001-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_oita_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase34-oita-plan-review"
    assert review["official_code"] == "440001"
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
    assert "大分県長期総合計画" in identity["value"]
    assert "2024年9月策定" in identity["value"]


def test_oita_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-440001-executive-2023-04-28"
    )
    assert term["person_name"] == "佐藤 樹一郎"
    assert term["office"] == "governor"
    assert term["term_start"] == "2023-04-28"
    assert term["term_end"] == "2027-04-27"
    assert term["election_date"] == "2023-04-09"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "oita-pref-governor-election-2023-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-jp-local-440001-executive-2023-04-28"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "271,400票" in election_claim["statement"]
    assert "474,023" in election_claim["review_note"]
    term_end_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_end"
    )
    assert "2027年4月27日" in term_end_claim["statement"]
    assert "直接印字" in term_end_claim["review_note"]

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
        if search["id"] == "manifesto-source-search-oita-pref-2023"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "oita-pref-governor-election-2023-bulletin"
    ]
    assert search["nonexistence_claim"] is False
