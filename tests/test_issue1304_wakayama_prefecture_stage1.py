"""Issue #1304 stage-1 coverage for Wakayama Prefecture.

The prefecture had no earlier reviewed deep-dive package in this
repository (the Phase 9 plan-target records and the prefecture-
coverage entry exist separately and are untouched), so this stage
is a new registration standing on the prefecture's own published
documents alone: municipality identity, the identity review of
the top-level plan (the Wakayama Prefecture Comprehensive Plan,
adopted December 2025, with its long-term vision to 2040 and the
first-period implementation plan FY2026-FY2030), the FY2026
general-account initial budget, Governor Miyazaki Izumi's
current term, and the governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 300004, cross-checked at stage 0 against the
  corporate number 4000020300004 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2025-06-01 to 2029-05-31 (first term).
  The election of 2025-06-01 was a vacancy election following
  the death in office of Governor Kishimoto Shuhei on
  2025-04-15, so the term runs from the election day itself
  under the main text of Article 259 of the Public Offices
  Election Act; the winner notification and inauguration of
  2025-06-03 (Election Commission Notification No. 63) are
  procedural dates. The expiry 2029-05-31 is printed directly
  in the prefectural election commission's term-expiry list
  (as of 1 May 2026) and agrees with the federation of
  prefectural election commissions' governor list. The 250,454
  votes are from the prefectural election commission's
  official final tally; the two candidates (Miyazaki 250,454,
  Matsuzaka Michiko 47,215, ballot-paper name) sum to the
  valid-vote total 297,669 (4,890 invalid votes, 302,562
  voters, turnout 39.86 percent, 759,006 eligible voters),
  cross-checked against the commission's election record and
  the MIC results report.
* FY2026 initial budget: general account 649,850,951 thousand
  yen and prefectural tax revenue 100,626,400 thousand yen.
  Both exact thousand-yen values are printed in Article 1 and
  Table 1 of the enacted budget volume published with the
  prefectural gazette extra edition of 2026-04-03
  (Notification No. 300); the fifteen revenue items sum to
  the printed total and the ten tax items sum to the printed
  tax figure. The bill is Bill No. 1; the Budget Special
  Committee (2026-03-16) decided unanimously that it should
  be passed as proposed, and the plenary of 2026-03-17 passed
  it as proposed by a standing majority
  (「原案のとおり可決」, assembly minutes No. 9).
* Plan identity: the top-level plan is the Wakayama
  Prefecture Comprehensive Plan, adopted in December 2025,
  with a long-term vision to 2040 and implementation plans in
  five-year periods; the current one is the first period
  (FY2026-FY2030). The Phase 9 target statements (35) were
  registered under the name "Wakayama Prefecture New
  Comprehensive Plan" and are a separate, untouched layer.
* The 2025 governor election bulletin was issued but is no
  longer published on the prefecture's site; it was located
  as the Wayback Machine's capture of the official URL, so
  the manifesto source search is source_registered; promise
  extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "wakayama-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_wakayama_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-300004"
    assert municipality["official_code"] == "300004"
    assert municipality["name_ja"] == "和歌山県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.wakayama.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "wakayama_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_wakayama_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-300004-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-300004-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-300004-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-300004"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "wakayama-pref-budget-2026-enacted",
            "wakayama-pref-gazette-2026-04-03",
            "wakayama-pref-assembly-2026-minutes-no9",
        ]

    assert revenue["amount_yen"] == 649_850_951_000
    assert expenditure["amount_yen"] == 649_850_951_000
    assert tax["amount_yen"] == 100_626_400_000
    assert "議案第1号" in revenue["note"]
    assert "2026年3月17日" in revenue["note"]
    assert "原案のとおり可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "100,626,400千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_wakayama_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-300004-fiscal-2026-total-revenue",
        "jp-local-300004-fiscal-2026-local-tax",
        "jp-local-300004-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_wakayama_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase31-wakayama-plan-review"
    assert review["official_code"] == "300004"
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
    assert "和歌山県総合計画" in identity["value"]
    assert "2025年12月策定" in identity["value"]


def test_wakayama_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-300004-executive-2025-06-01"
    )
    assert term["person_name"] == "宮﨑 泉"
    assert term["office"] == "governor"
    assert term["term_start"] == "2025-06-01"
    assert term["term_end"] == "2029-05-31"
    assert term["election_date"] == "2025-06-01"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "wakayama-pref-governor-election-2025-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-wakayama-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "250,454票" in election_claim["statement"]
    assert "297,669" in election_claim["statement"]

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
        if search["id"] == "manifesto-source-search-wakayama-pref-2025"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "wakayama-pref-governor-election-2025-bulletin"
    ]
    assert search["nonexistence_claim"] is False
