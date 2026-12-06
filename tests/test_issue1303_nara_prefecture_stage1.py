"""Issue #1303 stage-1 coverage for Nara Prefecture.

The prefecture had no earlier reviewed deep-dive package in this
repository (the Phase 9 plan-target records and the prefecture-
coverage entry exist separately and are untouched), so this stage
is a new registration standing on the prefecture's own published
documents alone: municipality identity, the identity review of
the top-level policy framework (the Nara Prefecture Policy
Collection, FY2026 edition), the FY2026 general-account initial
budget, Governor Yamashita Makoto's current term, and the
governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 290009, cross-checked at stage 0 against the
  corporate number 1000020290009 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2023-05-03 to 2027-05-02 (first term).
  The election of 2023-04-09 was a term-expiry election in
  which the newcomer Yamashita Makoto defeated the incumbent
  Arai Shogo and four other candidates — a change of governor.
  The 266,404 votes are from the prefectural election
  commission's official final tally; the six candidates
  (Yamashita 266,404, Hiraki Sho 196,729, Arai Shogo 97,033,
  Oguchi Itsuzo 19,861, Nishiguchi Nobuko 13,034, Hatano
  Takashi 6,806) sum to the valid-vote total 599,867 (10,060
  invalid votes, 609,927 ballots cast, 609,947 voters,
  turnout 54.82 percent, 1,112,680 eligible voters). The term
  end (2027-05-02) is stated directly in the federation of
  prefectural election commissions' governor list. No
  prefectural document stating the start day directly was
  located, so the start is fixed by construction: the
  previous term expired on 2023-05-02, as stated in the Nara
  City election commission's official election record, and
  the proviso of Article 259 of the Public Offices Election
  Act starts the new term the following day; the evidence
  packet records the construction.
* FY2026 initial budget: general account 621,987,000 thousand
  yen and prefectural tax revenue 143,900,000 thousand yen.
  Both exact thousand-yen values are printed in the
  prefecture's official budget book for Bill No. 1 (submitted
  2026-02-24 by Governor Yamashita); the eleven
  prefectural-tax items sum to the printed tax figure. The
  bill was passed as proposed on 2026-03-25 — the assembly's
  official vote-result table prints the wording "原案可決".
  The governor's bill-explanation summary gives the tax only
  as a rounded figure, so it is not the source of the
  registered value.
* Plan identity: the top-level policy framework is the Nara
  Prefecture Policy Collection (Nara-ken Seisakushu),
  currently the FY2026 edition; the prefecture has no
  conventional comprehensive plan. The collection is
  organised under the governor's "three responsibilities"
  plus the supporting measures, with eighteen fields. The
  registration unit for stage 2 is decided at the start of
  stage 2.
* The 2023 governor election bulletin is not currently
  published on the prefectural election commission's site
  (a copy exists on a third-party site, but no surviving
  official original can be collated against it), so the
  manifesto source search is no_stable_primary_source_found;
  promise extraction is deferred until an official original
  is located.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nara-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_nara_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-290009"
    assert municipality["official_code"] == "290009"
    assert municipality["name_ja"] == "奈良県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.nara.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "nara_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_nara_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-290009-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-290009-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-290009-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-290009"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "nara-pref-budget-2026-book",
            "nara-pref-assembly-2026-results",
            "nara-pref-budget-2026-overview",
        ]

    assert revenue["amount_yen"] == 621_987_000_000
    assert expenditure["amount_yen"] == 621_987_000_000
    assert tax["amount_yen"] == 143_900_000_000
    assert "議第1号" in revenue["note"]
    assert "2026年3月25日" in revenue["note"]
    assert "原案可決" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "143,900,000千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_nara_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-290009-fiscal-2026-total-revenue",
        "jp-local-290009-fiscal-2026-local-tax",
        "jp-local-290009-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_nara_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase31-nara-plan-review"
    assert review["official_code"] == "290009"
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
    assert "奈良県政策集" in identity["value"]
    assert "令和8年度版" in identity["value"]
    structure = next(
        record
        for record in review["records"]
        if record["evidence_role"] == "policy_structure"
    )
    assert "3つの責任" in structure["value"]
    assert "18分野" in structure["value"]


def test_nara_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-290009-executive-2023-05-03"
    )
    assert term["person_name"] == "山下 真"
    assert term["office"] == "governor"
    assert term["term_start"] == "2023-05-03"
    assert term["term_end"] == "2027-05-02"
    assert term["election_date"] == "2023-04-09"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-nara-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "266,404票" in election_claim["statement"]
    assert "599,867" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    assert "第259条ただし書" in start_claim["statement"]
    assert "2023年5月2日" in start_claim["statement"]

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
        if search["id"] == "manifesto-source-search-nara-pref-2023"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
