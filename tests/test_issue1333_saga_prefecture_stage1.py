"""Issue #1333 stage-1 coverage for Saga Prefecture.

The prefecture had no earlier reviewed deep-dive package in this
repository (the Phase 9 plan-target records exist separately and
are untouched), so this stage is a new registration standing on
primary sources alone: municipality identity, the identity review
of the top-level governing document (the Saga Prefecture Policy
Direction 2023, adopted August 2023, FY2023-FY2026), the FY2026
general-account initial budget, Governor Yamaguchi Yoshinori's
current term, and the governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 410000, cross-checked at stage 0 against the
  corporate number 1000020410004 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2023-01-11 to 2027-01-10 (third
  term). The election of 2022-12-18 was a term-expiry election;
  Yamaguchi won with 195,907 votes against Kamimura Yasutoshi's
  22,257 (ballot-paper names), and the two candidates' votes sum
  to the valid-vote total 218,164 (3,186 invalid votes, 221,350
  ballots cast, 221,351 voters including one ballot taken away,
  turnout 33.28 percent, 665,028 eligible voters), per the
  Ministry of Internal Affairs' official election result report
  based on the prefectural election commission's final tally,
  cross-checked against the federation of prefectural election
  commissions' governor list, which prints the same election
  date, the same vote count, the third inauguration and the
  term expiry 2027-01-10 directly. The start 2023-01-11 is
  constructed under the proviso of Article 259 of the Public
  Offices Election Act from the previous term's expiry
  (2023-01-10); no official document printing the start date
  directly was found, and the construction is recorded in the
  evidence packet and carried to #706.
* FY2026 initial budget: general account 547,066,000 thousand
  yen and prefectural tax revenue 100,106,000 thousand yen.
  Both exact thousand-yen values are printed in the prefectural
  assembly's bill-outline material; the fifteen revenue items
  sum to the printed total, and the prefecture's fiscal-
  situation publication of 2026-06-30 (prefectural gazette
  No. 14842) carries the same enacted figures. The bill is
  Bill Kou No. 1; the plenary of 2026-03-16 passed it as
  proposed (「原案可決」) with 35 votes for and 1 against in
  the assembly's per-member voting table (assembly of 37,
  chair excluded).
* Plan identity: the top-level governing document is the Saga
  Prefecture Policy Direction 2023 (FY2023-FY2026), which
  replaced the former comprehensive-plan format. The Phase 9
  target statements (435) are a separate, untouched layer.
* The 2022 governor election bulletin is no longer published
  on the prefectural election commission site (the candidate
  page now serves the 2026 election, which does post the
  bulletin PDF), and no Wayback Machine capture could be
  confirmed, so the manifesto source search is
  no_stable_primary_source_found; re-search continues under
  #706. The gubernatorial election for the next term (vote on
  2026-12-20) is in progress; only the current term is
  registered here.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "saga-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_saga_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-410000"
    assert municipality["official_code"] == "410000"
    assert municipality["name_ja"] == "佐賀県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.saga.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "saga_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_saga_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-410000-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-410000-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-410000-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-410000"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "saga-pref-budget-2026-bill-outline",
            "saga-pref-assembly-2026-vote-results",
            "saga-pref-fiscal-situation-2026",
        ]

    assert revenue["amount_yen"] == 547_066_000_000
    assert expenditure["amount_yen"] == 547_066_000_000
    assert tax["amount_yen"] == 100_106_000_000
    assert "甲第1号議案" in revenue["note"]
    assert "2026年3月16日" in revenue["note"]
    assert "原案可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "100,106,000千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_saga_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-410000-fiscal-2026-total-revenue",
        "jp-local-410000-fiscal-2026-local-tax",
        "jp-local-410000-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_saga_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase33-saga-plan-review"
    assert review["official_code"] == "410000"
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
    assert "佐賀県施策方針2023" in identity["value"]
    assert "2023年8月策定" in identity["value"]


def test_saga_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-410000-executive-2023-01-11"
    )
    assert term["person_name"] == "山口 祥義"
    assert term["office"] == "governor"
    assert term["term_start"] == "2023-01-11"
    assert term["term_end"] == "2027-01-10"
    assert term["election_date"] == "2022-12-18"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-jp-local-410000-executive-2023-01-11"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "195,907票" in election_claim["statement"]
    assert "218,164" in election_claim["review_note"]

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
        if search["id"] == "manifesto-source-search-saga-pref-2022"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
