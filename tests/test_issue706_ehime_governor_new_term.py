"""Issue #706: Ehime governor new term (2026-12-01 to 2030-11-30).

Governor Nakamura Tokihiro was re-elected on 2026-11-15 with
382,623 votes and the fifth term started on 2026-12-01, so the
term record is registered under the Issue #706 update cycle.
Stage 1 registered the 2026 election bulletin as a manifesto
source in a search record forward-referencing this term's ID,
and stage 3 registered the 8 promises from the bulletin with
the same forward reference; this test verifies the forward
references now resolve to a registered term and that the
fourth term is kept with status completed.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXECUTIVES = ROOT / "data" / "entities" / "executives"

TERM_ID = "jp-local-380008-executive-2026-12-01"
PREVIOUS_TERM_ID = "jp-local-380008-executive-2022-12-01"
BULLETIN_ID = "ehime-pref-governor-election-2026-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_new_term_record() -> None:
    terms = load_json(EXECUTIVES / "executive_terms.json")
    assert len(terms) == 102
    by_id = {term["id"]: term for term in terms}
    term = by_id[TERM_ID]
    assert term["municipality_id"] == "jp-local-380008"
    assert term["office"] == "governor"
    assert term["person_name"] == "中村 時広"
    assert term["term_start"] == "2026-12-01"
    assert term["term_end"] == "2030-11-30"
    assert term["election_date"] == "2026-11-15"
    assert term["status"] == "current"
    assert term["manifesto_source_ids"] == [BULLETIN_ID]
    assert term["review_status"] == "reviewed"
    assert term["confidence"] == "high"
    assert term["sources"] == [
        "ehime-pref-governor-election-2026-ballot-results",
        "ehime-pref-governor-election-2026-turnout",
        "ehime-pref-election-schedule-2026",
        "ehime-governors-term-list",
    ]
    # The fourth term is kept as the completed predecessor; the
    # registry holds exactly one current governor term for Ehime.
    previous = by_id[PREVIOUS_TERM_ID]
    assert previous["status"] == "completed"
    assert previous["manifesto_source_ids"] == []
    current = [
        t
        for t in terms
        if t["municipality_id"] == "jp-local-380008"
        and t["office"] == "governor"
        and t["status"] == "current"
    ]
    assert [t["id"] for t in current] == [TERM_ID]


def test_new_term_evidence_packet() -> None:
    packets = load_json(EXECUTIVES / "evidence_packets.json")
    assert len(packets) == 102
    packet = next(p for p in packets if p["subject_id"] == TERM_ID)
    assert packet["id"] == "evidence-ehime-pref-governor-term-2026"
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
    assert "382,623票" in fields["election_date"]["statement"]
    assert "2026年11月15日" in fields["election_date"]["statement"]
    assert "2026年12月1日" in fields["term_start"]["statement"]
    assert "2030年11月30日" in fields["term_end"]["statement"]
    terms = load_json(EXECUTIVES / "executive_terms.json")
    term = next(t for t in terms if t["id"] == TERM_ID)
    assert set(fields["term_end"]["source_ids"]) <= set(term["sources"])


def test_forward_references_resolve_to_the_new_term() -> None:
    searches = load_json(EXECUTIVES / "manifesto_source_searches.json")
    search = next(
        s for s in searches if s["id"] == "manifesto-source-search-ehime-pref-2026"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]

    reviews = load_json(EXECUTIVES / "manifesto_reviews.json")
    review = next(
        r for r in reviews if r["id"] == "manifesto-review-jp-local-380008-2026"
    )
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["promise_records_created"] == 8

    promises = load_json(EXECUTIVES / "promises.json")
    reviewed = [
        p for p in promises if p["review_status"] in ("reviewed", "verified")
    ]
    assert len(reviewed) == 1002
    own = [p for p in promises if p["executive_term_id"] == TERM_ID]
    assert [p["id"] for p in own] == [f"{TERM_ID}-promise-{i:03d}" for i in range(1, 9)]
    for promise in own:
        assert promise["municipality_id"] == "jp-local-380008"
        assert promise["sources"] == [BULLETIN_ID]
        assert promise["review_status"] == "reviewed"
        if promise["id"] == f"{TERM_ID}-promise-004":
            # The vision record is not progress-tracked.
            assert promise["progress_state"] == "not_assessable"
        else:
            assert promise["progress_state"] == "not_started"
