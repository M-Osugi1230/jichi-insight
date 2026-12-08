"""Issue #1376 stage-1 completion coverage for Naha City.

Naha City already has a Phase 15 reviewed package
(municipality, FY2026 initial budget total, FY2024
settlement, FY2022-FY2024 ordinary-account settlements, and
the 5th Comprehensive Plan identity review), so this stage
registers only the missing items: Mayor Chinen Satoru's
current term, the FY2026 city tax record, the executive
source registrations, and the mayoral manifesto source
search.

Determinations and their primary-source basis:

* Official code 472018, cross-checked at stage 0 against the
  corporate number 3000020472018 on the National Tax
  Agency's corporate-number site; it agrees with the
  repository's existing registration key jp-local-472018, so
  no correction issue arises.
* Mayor's current term 2026-11-16 to 2030-11-15 (second
  term). The election of 2026-10-25 was a term-expiry
  election. Chinen won with 63,306 votes against Kuteken
  Sachiko's 22,280, Yajima Kento's 1,419 and Yoshimine
  Ryo's 1,412 on the city election commission's record page
  and final tally, and the four candidates' votes sum to
  the 88,417 valid votes (turnout 35.81%, 89,455 voters of
  249,809 eligible). The commission's record page prints
  the first term's expiry directly (2026-11-15) and states
  the election was held on term expiry, so the start date
  follows Article 259's proviso as the day after that
  expiry; the current expiry (2030-11-15) is the four-year
  construction from the start (Local Autonomy Act, Article
  140). Both constructions are recorded in the evidence
  packet, and direct printing of the second term's expiry
  remains an open question.
* FY2026 city tax: 61,507,943 thousand yen (33.2% of
  revenue), printed in the finance division's revenue
  breakdown sheet; the own-source subtotal (79,781,099) and
  dependent-source subtotal (105,438,901) sum to the
  185,220,000 thousand yen general-account total already
  registered at Phase 15. The initial budget was Bill
  No. 22, passed on 2026-03-17 with the wording
  「原案可決（賛成多数）」 (registered note on the total
  record).
* Mayoral election bulletins are an optional-issuance type,
  so issuance itself was in question at stage 0; the city
  election commission's special page for this election does
  publish the bulletin (two pages), so the manifesto source
  search is source_registered and the bulletin is connected
  to the term. Pledge extraction is stage 3 work.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "naha-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_naha_city_fy2026_city_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-472018-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-472018"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["unit"] == "yen"
    assert tax["review_status"] == "reviewed"
    assert tax["amount_yen"] == 61_507_943_000
    assert tax["sources"] == ["naha-budget-2026", "naha-budget-2026-revenue-breakdown"]
    assert "61,507,943千円" in tax["note"]
    assert "検算済み" in tax["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["subject_id"] == "jp-local-472018-fiscal-2026-local-tax"
    )
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "naha_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_naha_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-472018-executive-2026-11-16"
    )
    assert term["person_name"] == "知念 覚"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2026-11-16"
    assert term["term_end"] == "2030-11-15"
    assert term["election_date"] == "2026-10-25"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "naha-city-mayor-election-2026-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-naha-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "63,306票" in election_claim["statement"]
    assert "88,417" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    # The first term's expiry is printed directly on the
    # commission's record page; the start is the Article 259
    # construction from it, and the expiry is the four-year
    # construction, both recorded as such.
    assert "構成" in start_claim["statement"]
    end_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_end"
    )
    assert "構成" in end_claim["statement"]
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
        if search["id"] == "manifesto-source-search-naha-city-2026"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "naha-city-mayor-election-2026-bulletin"
    ]
    assert search["nonexistence_claim"] is False
