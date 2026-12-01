"""Issue #1228: Ishikawa cluster stage 1 (Kanazawa City).

Kanazawa City's municipality record, FY2026 initial-budget
total, FY2024 settlement and the settlement indicator set were
already registered under Phase 15, so stage 1 covers only the
missing pieces: Mayor Murayama Takashi's current term, the
FY2026 city tax, the executive sources, and the initial
manifesto source search for the current term.

The mayor was re-elected on 2026-03-08 in a term-expiry
election with 118,174 votes. The city election commission's
official tally (Tanaka 36,441, Nakauchi 13,074, Tokuno 5,038)
sums to the printed valid-vote total 172,727, with 5,996
invalid votes and a 48.59% turnout, replacing the
press-reported figures kept at stage 0. The current term runs
2026-03-13 to 2030-03-12: the end is stated directly in the
prefectural election commission's term-expiry list, while the
start is a construction from the first term's expiry under
the Article 259 proviso and stays an open question. The first
term (2022-03-13 to 2026-03-12) is not registered, following
the programme's practice for a completed first term with no
notable early end (the Shinjuku precedent); the reasoning is
recorded in the evidence packet.

The official election bulletin (issued by the city election
commission, two pages) could not be linked from the city's
current official pages, so the original PDF was obtained from
the public bulletin archive and registered with its SHA-256
digest, with the acquisition route stated in the source
record; its candidate panels are image-only, so promise
registration is stage 3. The FY2026 city tax (91,278,030
thousand yen) is printed in the revenue table of the city's
FY2026 budget summary; the 23 revenue items sum to the
already-registered general account total 207,800,000 thousand
yen. The general-account bill number and voting day remain
unidentified, as recorded in the Phase 15 registration.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "kanazawa-city"
MID = "jp-local-172014"
TERM_ID = "jp-local-172014-executive-2026-03-13"
BULLETIN = "kanazawa-city-mayor-election-2026-bulletin"
SEARCH_ID = "manifesto-source-search-kanazawa-city-2026"


def load_json(relative_path: str | Path):
    path = ROOT / relative_path if isinstance(relative_path, str) else relative_path
    return json.loads(path.read_text(encoding="utf-8"))


def test_kanazawa_city_identity_was_already_registered() -> None:
    municipality = load_json(BASE / "municipality.json")

    assert municipality["id"] == MID
    assert municipality["official_code"] == "172014"
    assert municipality["name_ja"] == "金沢市"
    # Stage 1 does not touch the Phase 15 municipality record.
    assert municipality["data_status"] == "reviewed"


def test_kanazawa_fy2026_local_tax_added() -> None:
    records = load_json(BASE / "fiscal_records.json")
    assert len(records) == 4
    tax = next(r for r in records if r["id"].endswith("fiscal-2026-local-tax"))
    assert tax["municipality_id"] == MID
    assert tax["metric"] == "local_tax"
    assert tax["stage"] == "initial_budget"
    assert tax["account_type"] == "general"
    assert tax["amount_yen"] == 91_278_030_000
    assert tax["period_start"] == "2026-04-01"
    assert tax["period_end"] == "2027-03-31"
    # The 23 revenue items of the budget summary's table sum to
    # the already-registered general account total; the note
    # records the cross-check.
    assert "検算" in tax["note"]
    assert "207,800,000千円" in tax["note"]

    packets = load_json(BASE / "evidence_packets.json")
    assert len(packets) == 4
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_mayor_current_term_registered() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    kanazawa_terms = [t for t in terms if t["municipality_id"] == MID]
    # Only the current term is registered; the completed first
    # term is intentionally not registered (see the packet).
    assert len(kanazawa_terms) == 1
    term = kanazawa_terms[0]
    assert term["id"] == TERM_ID
    assert term["office"] == "mayor"
    assert term["person_name"] == "村山 卓"
    assert term["term_start"] == "2026-03-13"
    assert term["term_end"] == "2030-03-12"
    assert term["election_date"] == "2026-03-08"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [BULLETIN]
    assert len(term["sources"]) == 4


def test_mayor_term_evidence_packet() -> None:
    packets = load_json("data/entities/executives/evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == TERM_ID)
    election_claim = next(
        c for c in packet["claims"] if c["field"] == "election_date"
    )
    # The votes come from the city commission's official tally
    # and sum to the printed valid-vote total.
    assert "118,174票" in election_claim["statement"]
    assert "172,727票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2030年3月12日" in term_end_claims[0]["statement"]
    # The packet records both the constructed start date and
    # the decision not to register the first term.
    joined_questions = " ".join(packet["open_questions"])
    assert "2026-03-13" in joined_questions
    assert "第1期" in joined_questions


def test_manifesto_source_search_registration() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json("data/catalog/executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    assert (
        "ded55947173addc643a4f7634ba337ac96377e0145f23d4fab530974e8533071"
        in record["notes"]
    )
    # The acquisition route (public bulletin archive, not the
    # city's own site) is stated in the source record.
    assert "アーカイブ" in record["notes"]
