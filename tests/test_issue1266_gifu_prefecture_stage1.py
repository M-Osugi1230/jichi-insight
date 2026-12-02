"""Issue #1266 stage-1 coverage for Gifu Prefecture.

The prefecture had no earlier reviewed deep-dive package in this
repository (the Phase 9 plan-target records and the prefecture-
coverage entry exist separately and are untouched), so this stage is
a new registration standing on the prefecture's own published
documents alone: municipality identity, the identity review of the
top-level plan ("Seiryu-no-Kuni Gifu" Creation Strategy,
FY2023-FY2027), the FY2026 general-account initial budget, Governor
Ezaki Yoshihide's current term, and the governor's manifesto source
search.

Determinations and their primary-source basis:

* Official code 210005, cross-checked at stage 0 against the
  corporate number 4000020210005 on the National Tax Agency's
  corporate-number site.
* Governor's current term 2025-02-06 to 2029-02-05 (first term).
  The election of 2025-01-26 was a term-expiry election: Governor
  Furuta Hajime (five terms, twenty years) retired at the expiry
  of his term, and Ezaki Yoshihide won his first election. Under
  the proviso of Article 259 of the Public Offices Election Act,
  the term runs from the day after the previous term's expiry
  (2025-02-05), and the governor's official profile states the
  inauguration date directly as 6 February 2025; the prefectural
  election commission's term-expiry list states the expiry
  directly as 2029-02-05, which is consistent with that start,
  and the federation of prefectural election commissions'
  governor list agrees. The 436,418 votes are from the
  prefectural election commission's official ballot results
  (final) and agree with the Ministry of Internal Affairs and
  Communications' election result report; the two candidates
  (Ezaki 436,418, Wada Reiko 135,224) sum to the valid-vote
  total 571,642 (8,290 invalid votes, 579,933 voters, turnout
  36.21 percent, 1,601,505 eligible voters).
* FY2026 initial budget: general account 956,880,000 thousand yen
  and prefectural tax revenue 279,800,000 thousand yen. Both
  exact thousand-yen values are printed in Bill No. 1, "FY2026
  Gifu Prefecture General Account Budget", in the prefecture's
  official bill set for the first regular session of 2026
  (submitted 2026-02-26 by Governor Ezaki): Article 1 fixes the
  total at 956,880,000 thousand yen, the first revenue table
  prints prefectural tax at 279,800,000 thousand yen, the twelve
  tax items sum to the prefectural tax figure, and the sixteen
  revenue items sum to the printed total. The budget outline
  (February 2026) gives only rounded hundred-million-yen figures
  and shows prefectural tax only inside a combined "tax
  revenues, etc." figure of 457.6 billion yen, so it is not the
  source of the registered values. In the assembly's official
  bill-result list, Bill No. 1 is published as "賛多" (passed by
  a majority, with a vote breakdown); the session overview
  states that the remaining 53 governor-submitted bills were
  passed as proposed on the final day, 2026-03-25. This is the
  first initial budget compiled by Governor Ezaki; it is not a
  predecessor-compiled budget.
* Plan identity: the top-level plan is the "Seiryu-no-Kuni Gifu"
  Creation Strategy (FY2023-FY2027), the prefectural
  comprehensive strategy adopted in March 2023, in two volumes
  (main volume and policy volume). The current target version is
  the policy volume as revised in March 2026. The main volume
  sets three policy pillars, each with three directions (nine
  in total). How Governor Ezaki's post-change policy framework
  is positioned inside the March 2026 revised policy volume is
  confirmed at the outset of stage 2.
* The 2025 governor election bulletin is published on the
  prefectural election commission's result page as the "record
  of the election bulletin", so the manifesto source search is
  source_registered; promise extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "gifu-prefecture"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def fiscal_by_id(record_id):
    return next(
        record
        for record in load_json(PKG / "fiscal_records.json")
        if record["id"] == record_id
    )


def test_gifu_prefecture_municipality_is_registered():
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == "jp-local-210005"
    assert municipality["official_code"] == "210005"
    assert municipality["name_ja"] == "岐阜県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["official_url"] == "https://www.pref.gifu.lg.jp/"
    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "gifu_prefecture_finance_sources.json"
        )["records"]
    }
    assert set(municipality["sources"]) <= catalog_ids


def test_gifu_fy2026_initial_budget_records():
    revenue = fiscal_by_id("jp-local-210005-fiscal-2026-total-revenue")
    tax = fiscal_by_id("jp-local-210005-fiscal-2026-local-tax")
    expenditure = fiscal_by_id("jp-local-210005-fiscal-2026-total-expenditure")

    for record in (revenue, tax, expenditure):
        assert record["municipality_id"] == "jp-local-210005"
        assert record["fiscal_year"] == 2026
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["unit"] == "yen"
        assert record["review_status"] == "reviewed"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
        assert record["sources"] == [
            "gifu-pref-budget-2026-bill",
            "gifu-pref-assembly-2026-bill-results",
            "gifu-pref-budget-2026-overview",
        ]

    assert revenue["amount_yen"] == 956_880_000_000
    assert expenditure["amount_yen"] == 956_880_000_000
    assert tax["amount_yen"] == 279_800_000_000
    assert "議第1号" in revenue["note"]
    assert "賛多" in revenue["note"]
    assert "検算済み" in revenue["note"]
    assert "279,800,000千円" in tax["note"]
    assert "検算済み" in tax["note"]


def test_gifu_initial_budget_evidence_packets_cover_records():
    packets = load_json(PKG / "evidence_packets.json")
    subjects = {packet["subject_id"] for packet in packets}
    assert subjects == {
        "jp-local-210005-fiscal-2026-total-revenue",
        "jp-local-210005-fiscal-2026-local-tax",
        "jp-local-210005-fiscal-2026-total-expenditure",
    }
    for packet in packets:
        assert packet["subject_type"] == "fiscal_record"
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_gifu_plan_review_fixes_current_identity():
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase29-gifu-plan-review"
    assert review["official_code"] == "210005"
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
    assert "清流の国ぎふ" in identity["value"]
    assert "2023〜2027" in identity["value"]


def test_gifu_governor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-210005-executive-2025-02-06"
    )
    assert term["person_name"] == "江崎 禎英"
    assert term["office"] == "governor"
    assert term["term_start"] == "2025-02-06"
    assert term["term_end"] == "2029-02-05"
    assert term["election_date"] == "2025-01-26"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "gifu-pref-governor-election-2025-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-gifu-pref-current-governor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "436,418票" in election_claim["statement"]
    assert "571,642" in election_claim["statement"]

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
        if search["id"] == "manifesto-source-search-gifu-pref-2025"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "gifu-pref-governor-election-2025-bulletin"
    ]
    assert search["nonexistence_claim"] is False
