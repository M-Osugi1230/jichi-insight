"""Issue #1285 stage-1 coverage for Shiga Prefecture.

The prefecture had no earlier reviewed deep-dive package in this
repository (the Phase 9 plan-target records and the prefecture-
coverage entry exist separately and are untouched), so this stage is
a new registration standing on the prefecture's own published
documents alone: municipality identity, the identity review of the
top-level plan (Shiga Prefecture Basic Concept "Changing Shiga,
Continuing Happiness", FY2019-FY2030, with its second-period
implementation plan FY2023-FY2026), the FY2026 general-account
initial budget, Governor Mikazuki Taizo's current term, and the
governor's manifesto source search.

Determinations and their primary-source basis:

* Official code 250007, cross-checked at stage 0 against the
  corporate number 7000020250007 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2026-07-20 to 2030-07-19 (fourth term).
  The election of 2026-07-05 was a term-expiry election: the
  incumbent Mikazuki Taizo won his fourth term. The governor's
  official profile states the term directly ("term: from
  20 July, for four years"); the previous term expired on
  2026-07-19 as stated in the election commission's schedule
  release, consistent with the proviso of Article 259 of the
  Public Offices Election Act, and the federation of prefectural
  election commissions' governor list states the expiry directly
  as 2030-07-19. The 297,036 votes are from the prefectural
  election commission's official final tally; the four candidates
  (Mikazuki 297,036, Osumi Motoshi 96,918, Tsubota Ikuo 39,044,
  Sakamoto Masaaki 16,245) sum to the valid-vote total 449,243
  (6,151 invalid votes, 455,412 voters, turnout 40.41 percent,
  1,127,000 eligible voters).
* FY2026 initial budget: general account 682,340,000 thousand yen
  and prefectural tax revenue 197,700,000 thousand yen. Both exact
  thousand-yen values are printed in the summary table of the
  budget detail statement in the prefecture's official budget
  explanation volume for the February 2026 regular session
  (submitted 2026-02-16 by Governor Mikazuki); the sixteen revenue
  items sum to the printed total. The budget outline gives only
  rounded hundred-million-yen figures, so it is not the source of
  the registered values. The bill is Bill No. 2; the prefectural
  gazette (2026-03-19, extra edition No. 3) publishes that it was
  resolved on 2026-03-19 and sent to the governor, and the Budget
  Special Committee recorded on 2026-03-17 that Bill No. 2 should
  be passed as proposed by a majority. The plenary's standalone
  resolution wording is not printed in the gazette, so none is
  asserted.
* Plan identity: the top-level plan is the Shiga Prefecture Basic
  Concept "Changing Shiga, Continuing Happiness" (FY2019-FY2030),
  adopted in March 2019. Its implementation plans run in
  four-year periods; the current one is the second-period
  implementation plan (FY2023-FY2026, adopted March 2023,
  partially revised July 2024). The third-period implementation
  plan (FY2027-FY2030) is still being drafted, so the
  registration target is the current second period only.
* The 2026 governor election bulletin is published on the
  prefectural election commission's candidate-information page,
  so the manifesto source search is source_registered; promise
  extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "shiga-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_shiga_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-250007"
    assert municipality["official_code"] == "250007"
    assert municipality["name_ja"] == "滋賀県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    # The settlements extension (PR #1289) added FY2022-FY2024.
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.shiga.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "shiga_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_shiga_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-250007-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-250007-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-250007-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-250007"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "shiga-pref-budget-2026-statement",
            "shiga-pref-assembly-2026-results",
            "shiga-pref-budget-2026-overview",
        ]

    assert revenue["amount_yen"] == 682_340_000_000
    assert expenditure["amount_yen"] == 682_340_000_000
    assert tax["amount_yen"] == 197_700_000_000
    assert "議第2号" in revenue["note"]
    assert "2026年3月19日" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "197,700,000千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_shiga_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-250007-fiscal-2026-total-revenue",
        "jp-local-250007-fiscal-2026-local-tax",
        "jp-local-250007-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_shiga_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase30-shiga-plan-review"
    assert review["official_code"] == "250007"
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
    assert "変わる滋賀 続く幸せ" in identity["value"]
    assert "2019〜2030" in identity["value"]


def test_shiga_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-250007-executive-2026-07-20"
    )
    assert term["person_name"] == "三日月 大造"
    assert term["office"] == "governor"
    assert term["term_start"] == "2026-07-20"
    assert term["term_end"] == "2030-07-19"
    assert term["election_date"] == "2026-07-05"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "shiga-pref-governor-election-2026-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-shiga-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "297,036票" in election_claim["statement"]
    assert "449,243" in election_claim["statement"]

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
        if search["id"] == "manifesto-source-search-shiga-pref-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "shiga-pref-governor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False
