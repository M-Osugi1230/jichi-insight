"""Issue #706: Kumamoto mayor new term (2026-12-03 to 2030-12-02).

Mayor Onishi Kazufumi was re-elected on 2026-11-15 with
133,988 votes and the fourth term started on 2026-12-03, so the
term record is registered under the Issue #706 update cycle.
Stage 1 registered the 2026 election bulletin as a manifesto
source in a search record forward-referencing this term's ID,
and stage 3 registered the 9 promises from the bulletin with
the same forward reference; this test verifies the forward
references now resolve to a registered term and that the
third term is kept with status completed.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXECUTIVES = ROOT / "data" / "entities" / "executives"

TERM_ID = "jp-local-431001-executive-2026-12-03"
PREVIOUS_TERM_ID = "jp-local-431001-executive-2022-12-03"
BULLETIN_ID = "kumamoto-city-mayor-election-2026-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_new_term_record() -> None:
    terms = load_json(EXECUTIVES / "executive_terms.json")
    assert len(terms) == 102
    by_id = {term["id"]: term for term in terms}
    term = by_id[TERM_ID]
    assert term["municipality_id"] == "jp-local-431001"
    assert term["office"] == "mayor"
    assert term["person_name"] == "大西 一史"
    assert term["term_start"] == "2026-12-03"
    assert term["term_end"] == "2030-12-02"
    assert term["election_date"] == "2026-11-15"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [BULLETIN_ID]
    assert term["review_status"] == "reviewed"
    assert term["confidence"] == "high"
    assert term["sources"] == [
        "kumamoto-city-mayor-election-results-2026",
        "kumamoto-city-mayor-profile",
        "kumamoto-pref-mayor-term-expiry-list",
    ]
    # The third term is kept as the completed predecessor; the
    # registry holds exactly one current mayor term for Kumamoto City.
    previous = by_id[PREVIOUS_TERM_ID]
    assert previous["status"] == "completed"
    assert previous["manifesto_source_ids"] == []
    current = [
        t
        for t in terms
        if t["municipality_id"] == "jp-local-431001"
        and t["office"] == "mayor"
        and t["status"] == "current"
    ]
    assert [t["id"] for t in current] == [TERM_ID]


def test_new_term_evidence_packet() -> None:
    packets = load_json(EXECUTIVES / "evidence_packets.json")
    assert len(packets) == 102
    packet = next(p for p in packets if p["subject_id"] == TERM_ID)
    assert packet["id"] == "evidence-kumamoto-city-mayor-term-2026"
    assert packet["subject_type"] == "executive_term"
    assert packet["review_status"] == "reviewed"
    assert packet["open_questions"]
    fields = {claim["field"]: claim for claim in packet["claims"]}
    assert set(fields) == {
        "person_name",
        "election_date",
        "term_start",
        "term_end",
    }
    for claim in packet["claims"]:
        assert claim["decision"] == "accepted"
    assert "133,988票" in fields["election_date"]["statement"]
    assert "2026年11月15日" in fields["election_date"]["statement"]
    assert "2026年12月3日" in fields["term_start"]["statement"]
    assert "2030年12月2日" in fields["term_end"]["statement"]
    terms = load_json(EXECUTIVES / "executive_terms.json")
    term = next(t for t in terms if t["id"] == TERM_ID)
    assert set(fields["term_end"]["source_ids"]) <= set(term["sources"])


def test_forward_references_resolve_to_the_new_term() -> None:
    searches = load_json(EXECUTIVES / "manifesto_source_searches.json")
    search = next(
        s for s in searches if s["id"] == "manifesto-source-search-kumamoto-city-2026"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]

    reviews = load_json(EXECUTIVES / "manifesto_reviews.json")
    review = next(
        r for r in reviews if r["id"] == "manifesto-review-jp-local-431001-2026"
    )
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["promise_records_created"] == 9

    promises = load_json(EXECUTIVES / "promises.json")
    reviewed = [
        p for p in promises if p["review_status"] in ("reviewed", "verified")
    ]
    assert len(reviewed) == 1002
    own = [p for p in promises if p["executive_term_id"] == TERM_ID]
    assert [p["id"] for p in own] == [f"{TERM_ID}-promise-{i:03d}" for i in range(1, 10)]
    for promise in own:
        assert promise["municipality_id"] == "jp-local-431001"
        assert promise["sources"] == [BULLETIN_ID]
        assert promise["review_status"] == "reviewed"
        assert promise["progress_state"] == "not_started"
