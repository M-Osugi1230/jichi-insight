"""Issue #1285 stage-1 completion coverage for Otsu City.

Otsu City already has a Phase 15 reviewed package (municipality,
FY2026 initial budget total, FY2024 settlement, FY2022-FY2024
ordinary-account settlements, and the comprehensive plan review),
so this stage registers only the five missing items: Mayor Sato
Kenji's current term, the FY2026 city tax record, the executive
source registrations, and the mayoral manifesto source search.

Determinations and their primary-source basis:

* Official code 252018, already registered and cross-checked at
  stage 0 against the corporate number 9000020252018.
* Mayor's current term 2024-01-25 to 2028-01-24 (second term).
  Both dates are stated directly in the city's official
  newsletter "Koho Otsu" (15 February 2024 issue): "the term is
  four years from 25 January 2024 to 24 January 2028". The
  election of 2024-01-21 was a term-expiry election in which the
  incumbent Sato Kenji won re-election with 54,970 votes against
  Narita Masataka's 47,122 (sum 102,092, consistent with the
  reported vote shares 53.84 / 46.16 percent). The city election
  commission's official results page is no longer published, so
  the invalid-vote and voter totals are left unconfirmed in the
  evidence packet's open questions rather than filled in.
* FY2026 city tax: 56,674,001 thousand yen, printed in the first
  revenue table of Bill No. 3, "FY2026 Otsu City General Account
  Budget", in the city's official FY2026 budget volume; the eight
  city-tax items sum to the printed figure.
* The 2024 mayoral election bulletin is published on the city's
  official site, so the manifesto source search is
  source_registered; promise extraction is stage 3.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "otsu-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_otsu_fy2026_city_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-252018-fiscal-2026-local-tax"
    )
    assert tax["municipality_id"] == "jp-local-252018"
    assert tax["fiscal_year"] == 2026
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["unit"] == "yen"
    assert tax["review_status"] == "reviewed"
    assert tax["amount_yen"] == 56_674_001_000
    assert tax["sources"] == ["otsu-budget-2026", "otsu-budget-2026-book"]
    assert "56,674,001千円" in tax["note"]
    assert "検算済み" in tax["note"]

    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["subject_id"] == "jp-local-252018-fiscal-2026-local-tax"
    )
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    assert packet["claims"]

    catalog_ids = {
        record["id"]
        for record in load_json(
            ROOT / "data" / "catalog" / "otsu_city_finance_sources.json"
        )["records"]
    }
    assert set(tax["sources"]) <= catalog_ids


def test_otsu_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-252018-executive-2024-01-25"
    )
    assert term["person_name"] == "佐藤 健司"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2024-01-25"
    assert term["term_end"] == "2028-01-24"
    assert term["election_date"] == "2024-01-21"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [
        "otsu-city-mayor-election-2024-bulletin"
    ]

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-otsu-city-current-mayor-term"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "54,970票" in election_claim["statement"]
    assert "102,092" in election_claim["statement"]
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
        if search["id"] == "manifesto-source-search-otsu-city-2024"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [
        "otsu-city-mayor-election-2024-bulletin"
    ]
    assert search["nonexistence_claim"] is False
