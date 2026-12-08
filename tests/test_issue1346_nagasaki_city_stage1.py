"""Issue #1346 stage-1 completion coverage for Nagasaki City.

Nagasaki City already has a Phase 15 reviewed package
(municipality, FY2026 initial budget total, FY2024 settlement,
FY2022-FY2024 ordinary-account settlements, and the
comprehensive plan review), so this stage registers only the
missing items: Mayor Suzuki Shiro's current term, the FY2026
city tax record, the executive source registrations, and the
mayoral manifesto source search.

Determinations and their primary-source basis:

* Official code: the city's correct code is 422011
  (corporate number 6000020422011). The repository originally
  registered it under the key jp-local-422010, following the
  Tottori City precedent of keeping the existing key; the
  dedicated correction under Issue #706 has since re-keyed
  the registration to jp-local-422011 (2026-12-09).
* Mayor's current term 2023-04-26 to 2027-04-25 (first
  term). The election of 2023-04-23 was a term-expiry
  election; Suzuki won with 65,520 votes against Akagi
  Yukihito's 54,995, Hara Takuya's 24,428 and Yoshitomi
  Hirohisa's 8,878, and the four candidates' votes sum to
  the valid-vote total 153,821 on the city election
  commission's official results page (4,473 invalid votes,
  158,298 voters, turnout 47.18 percent, 335,540 eligible
  voters; the page prints no breakdown of the four-ballot
  difference between the valid-plus-invalid sum and the
  voter count, so the printed figures are recorded as
  printed). Both the start date and the expiry are printed
  directly in the prefecture's official roster of municipal
  mayors, which resolves the stage-0 open question: the
  term is fixed by direct print, not by the chain
  construction from the previous term's expiry.
* FY2026 city tax: 60,345,727 thousand yen, printed in the
  overview of the Finance Division's FY2026 initial budget
  documents; its printed revenue total (227,560,000
  thousand yen) agrees with the general-account total
  already registered at Phase 15, and the budget (Bill No.
  13) was passed as proposed on 2026-03-12.
* No bulletin for the 2023 mayoral election could be
  located in the city election commission's pages, the
  city's ordinances, the city site, general web search or
  election-information sites. Nagasaki City is a core city
  (not a designated city), so a mayoral bulletin would
  require a city ordinance; neither such an ordinance nor
  an issuance record could be confirmed, so whether a
  mayoral bulletin was issued at all is unconfirmed, the
  manifesto source search is no_stable_primary_source_found
  with no nonexistence claim, and the issuance question is
  re-checked at stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nagasaki-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_nagasaki_city_fy2026_city_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-422011-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-422011"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["unit"] == "yen"
    assert tax["review_status"] == "reviewed"
    assert tax["amount_yen"] == 60_345_727_000
    assert tax["sources"] == ["nagasaki-budget-2026", "nagasaki-budget-2026-book"]
    assert "60,345,727千円" in tax["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["subject_id"] == "jp-local-422011-fiscal-2026-local-tax"
    )
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "nagasaki_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_nagasaki_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-422011-executive-2023-04-26"
    )
    assert term["person_name"] == "鈴木 史朗"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2023-04-26"
    assert term["term_end"] == "2027-04-25"
    assert term["election_date"] == "2023-04-23"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-nagasaki-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "65,520票" in election_claim["statement"]
    assert "153,821" in election_claim["statement"]
    start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    # Both term dates are fixed by direct print in the
    # prefecture's official roster of municipal mayors, not
    # by the chain construction recorded at stage 0.
    assert "直接印字" in start_claim["statement"]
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
        if search["id"] == "manifesto-source-search-nagasaki-city-2023"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
