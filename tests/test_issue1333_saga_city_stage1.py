"""Issue #1333 stage-1 coverage for Saga City (gaps only).

Saga City already carries a Phase 15 reviewed package (the
municipality record, the FY2026 total expenditure record, plan
review and settlement records), so this stage adds only the four
missing items: Mayor Sakai Hidetaka's current term, the FY2026
local-tax record with its evidence packet, the executive sources,
and the manifesto source search.

Determinations and their primary-source basis:

* Mayor's current term 2025-10-23 to 2029-10-22 (second term).
  The mayoral election scheduled for 2025-10-19 was uncontested:
  the city election commission's official meeting materials of
  2025-10-12 state that the election was uncontested because
  only one candidate filed, and the commission's 2025-10-20
  meeting handled the winner notification under Article 101-3
  of the Public Offices Election Act (certificate of election
  issued 2025-10-21). No votes exist and none are synthesised.
  The start 2025-10-23 is constructed under the proviso of
  Article 259 from the previous term's expiry (2025-10-22);
  the mayor himself stated at the official regular press
  conference of 2025-10-24 that he took office on 2021-10-23
  and that the conference was the first of his second term.
  The expiry 2029-10-22 is the four-year construction from the
  start; no official document printing it directly was found,
  and the construction is recorded in the evidence packet and
  carried to #706.
* FY2026 local tax: 34,821,000 thousand yen, from the city's
  official "FY2026 initial budget overview" (2026-03-24), whose
  tax table prints the total in millions of yen; the eight
  component items sum to the printed total (verified). The
  Phase 15 total-expenditure record was registered from the
  same document by the same method. The final cross-check
  against the thousand-yen detail statement remains an open
  question carried over from Phase 15.
* Because the election was uncontested, no election bulletin
  was issued for the current term; the manifesto source search
  records exactly that (no_stable_primary_source_found, with
  the uncontested fact stated in the review note). Saga City is
  not wired into apps/web (the Phase 15 pages use a separate
  route), so this stage makes no web changes for the city.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "saga-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_saga_city_fy2026_local_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    record = next(
        record
        for record in records
        if record["id"] == "jp-local-412015-fiscal-2026-local-tax"
    )
    assert record["municipality_id"] == "jp-local-412015"
    assert record["fiscal_year"] == 2026
    assert record["metric"] == "local_tax"
    assert record["stage"] == "initial_budget"
    assert record["account_type"] == "general"
    assert record["unit"] == "yen"
    assert record["review_status"] == "reviewed"
    assert record["amount_yen"] == 34_821_000_000
    assert record["sources"] == ["saga-budget-2026"]
    assert "検算済み" in record["note"]
    assert "第1号議案" in record["note"]


def test_saga_city_local_tax_evidence_packet():
    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["id"] == "evidence-saga-city-2026-local-tax"
    )
    assert packet["subject_id"] == "jp-local-412015-fiscal-2026-local-tax"
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    claim = packet["claims"][0]
    assert claim["field"] == "amount_yen"
    assert "34,821,000千円" in claim["statement"]
    assert any(
        "最終突合は未実施" in question for question in packet["open_questions"]
    )


def test_saga_city_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-412015-executive-2025-10-23"
    )
    assert term["person_name"] == "坂井 英隆"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2025-10-23"
    assert term["term_end"] == "2029-10-22"
    assert term["election_date"] == "2025-10-19"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-jp-local-412015-executive-2025-10-23"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "無投票" in election_claim["statement"]
    assert "得票数" not in election_claim["statement"]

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
        if search["id"] == "manifesto-source-search-saga-city-2025"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
    assert "無投票" in search["review_note"]
