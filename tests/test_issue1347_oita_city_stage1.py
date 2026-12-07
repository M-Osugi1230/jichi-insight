"""Issue #1347 stage-1 coverage for Oita City (gaps only).

Oita City already carries a Phase 15 reviewed package (the
municipality record, the FY2026 total expenditure record, plan
review and settlement records), so this stage adds only the
missing items: Mayor Adachi Shinya's current term, the FY2026
local-tax record with its evidence packet, the executive
sources, and the manifesto source search.

Determinations and their primary-source basis:

* Mayor's current term 2023-04-23 to 2027-04-22 (first term).
  The mayoral election of 2023-04-23 was uncontested: the
  prefectural election commission's official record of the
  2023 unified local elections prints "（無投票）" for Oita
  City in the vote and count tables and prints 「無投票」 in
  the vote column of the candidate table, where Adachi Shinya
  is the sole candidate, marked elected. No votes exist and
  none are synthesised. Stage 0 had composed the term as
  2023-04-24 to 2027-04-23 from the first day at the office
  (2023-04-24); the prefecture's municipal handbook (FY2025
  edition, roster as of 2025-07-01) prints the inauguration
  date itself — 2023-04-23 — and the term end 2027-04-22,
  and the prefectural election commission's term-expiry list
  prints the same term end. The predecessor resigned on
  2023-03-02 to run for governor, so the mayoralty was vacant
  and the term runs from the election day under the main text
  of Article 259 of the Public Offices Election Act; the
  composed stage-0 values were corrected to the printed ones.
* FY2026 local tax: 88,128,321 thousand yen, from Table 1 of
  the city's official FY2026 budget book (Bill No. 1); the
  eight component items (citizen tax, fixed-asset tax, light
  vehicle tax, tobacco tax, bathing tax, business-establishment
  tax, city-planning tax, former-law taxes) sum to the printed
  total (verified). The bill passed on 2026-03-26, as already
  confirmed at Phase 15 for the total-expenditure record.
* Because the election was uncontested, no election bulletin
  was issued; the manifesto source search records exactly that
  (no_stable_primary_source_found, with the uncontested fact
  established from the election commission's official record).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "oita-city"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_oita_city_fy2026_local_tax_record():
    records = load_json(PKG / "fiscal_records.json")
    record = next(
        record
        for record in records
        if record["id"] == "jp-local-442011-fiscal-2026-local-tax"
    )
    assert record["municipality_id"] == "jp-local-442011"
    assert record["fiscal_year"] == 2026
    assert record["metric"] == "local_tax"
    assert record["stage"] == "initial_budget"
    assert record["account_type"] == "general"
    assert record["unit"] == "yen"
    assert record["review_status"] == "reviewed"
    assert record["amount_yen"] == 88_128_321_000
    assert record["sources"] == ["oita-budget-2026"]
    assert "88,128,321千円" in record["note"]
    assert "検算" in record["note"]
    assert "議第1号" in record["note"]


def test_oita_city_local_tax_evidence_packet():
    packets = load_json(PKG / "evidence_packets.json")
    packet = next(
        packet
        for packet in packets
        if packet["id"] == "evidence-oita-city-2026-local-tax"
    )
    assert packet["subject_id"] == "jp-local-442011-fiscal-2026-local-tax"
    assert packet["subject_type"] == "fiscal_record"
    assert packet["review_status"] == "reviewed"
    claim = packet["claims"][0]
    assert claim["field"] == "amount_yen"
    assert "88,128,321千円" in claim["statement"]
    assert any(
        "最終突合" in question for question in packet["open_questions"]
    )


def test_oita_city_mayor_term_and_manifesto_search():
    terms = load_json(
        ROOT / "data" / "entities" / "executives" / "executive_terms.json"
    )
    term = next(
        term
        for term in terms
        if term["id"] == "jp-local-442011-executive-2023-04-23"
    )
    assert term["person_name"] == "足立 信也"
    assert term["office"] == "mayor"
    assert term["term_start"] == "2023-04-23"
    assert term["term_end"] == "2027-04-22"
    assert term["election_date"] == "2023-04-23"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == []

    packet = next(
        packet
        for packet in load_json(
            ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
        )
        if packet["id"] == "evidence-jp-local-442011-executive-2023-04-23"
    )
    election_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "election_date"
    )
    assert "無投票" in election_claim["statement"]
    assert "得票数" not in election_claim["statement"]
    term_start_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "term_start"
    )
    assert "令和5年4月23日" in term_start_claim["statement"]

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
        if search["id"] == "manifesto-source-search-oita-city-2023"
    )
    assert search["executive_term_id"] == term["id"]
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["nonexistence_claim"] is False
    assert "無投票" in search["review_note"]
