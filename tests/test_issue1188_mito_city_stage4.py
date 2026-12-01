"""Issue #1188: Mito City assembly (cluster 25 stage 4) checks.

Pins the counts and cross-checks for the Mito City Council data taken
from the Reiwa 8 3rd regular session (令和8年第3回定例会, 2026-09-07
to 2026-09-30).  Unlike the stage-0 inventory assumed, Mito does NOT
publish member-level votes: the official results list (議案等一覧)
prints only each item's title and outcome, and the council newsletter
No. 257 carries no vote table either, so all 39 votes are pinned as
member_vote_availability=not_published with totals null.  The vote
method stays unknown because the session's minutes are not yet in
the official minutes search system, so no cross-check against the
minutes was possible; the follow-up is tracked under Issue #706.
The seat count is 28 (ordinance seats and current membership agree),
not the 45 that circulated at inventory time.  Both FY2025
settlements were certified (認定) on 2026-09-30 -- the general and
special accounts by majority in committee, the public-enterprise
accounts unanimously -- so nothing about the settlements is pending.
The only pending items are the five petitions left under continued
review.  Political activity expenses are granted to factions at
90,000 yen per member per month (paid semi-annually) per the
FY2026 city administration overview; no web publication of the
expense reports could be confirmed, so no amount records are
registered, and the system-level arithmetic (faction member counts
x 90,000 yen = 2,520,000 yen per month for 28 members) is pinned
here instead.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "mito-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "mito_city_assembly_sources.json"
ASM = "jp-local-082015-assembly-2023"
SESSION = f"{ASM}-session-2026-09"
FACTION_COUNTS = {
    "NEXT310": 9,
    "魁，水戸": 6,
    "公明党水戸市議会": 5,
    "日本共産党水戸市議団": 3,
    "立憲みと": 2,
    "国民民主党みと": 1,
    "水政会": 1,
    "みと元気プロジェクト": 1,
}
PENDING_PETITIONS = {
    "令和7年請願第1号",
    "令和8年請願第3号",
    "令和7年陳情第7号",
    "令和8年陳情第1号",
    "令和8年陳情第2号",
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def validate(schema_name, records):
    schema = load_schema(schema_name)
    for record in records:
        jsonschema.validate(record, schema)


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    records = catalog["records"]
    ids = [entry["id"] for entry in records]
    assert len(ids) == len(set(ids))
    assert all(
        entry["municipality_key"] == "mito-city" for entry in records
    )
    assert len(records) == 24


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-082015"
    assert record["name"] == "水戸市議会"
    # Ordinance seats and current membership are both 28; the 45
    # figure from the inventory stage was not Mito's.
    assert record["seat_count"] == 28
    assert record["term_start"] == "2023-05-29"
    assert record["term_end"] == "2027-05-28"
    by_name = {f["name"]: f["member_count"] for f in record["factions"]}
    # Composition as of 2026-09-30 per the official faction roster.
    assert by_name == FACTION_COUNTS
    assert sum(by_name.values()) == 28
    assert len(record["committees"]) == 5


def test_sessions():
    sessions = load("sessions.json")
    validate("session.schema.json", sessions)
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION
    assert session["name"] == "令和8年第3回定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-07"
    assert session["end_date"] == "2026-09-30"


def test_proposals():
    proposals = load("proposals.json")
    validate("proposal.schema.json", proposals)
    assert len(proposals) == 72
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "ordinance": 4,
        "budget": 7,
        "personnel": 4,
        "settlement": 2,
        "resolution": 7,
        "petition": 9,
        "other": 39,
    }
    assert sum(1 for p in proposals if p["submitted_by"] == "executive") == 49
    assert sum(1 for p in proposals if p["submitted_by"] == "member") == 7
    assert sum(1 for p in proposals if p["submitted_by"] == "other") == 7
    assert (
        sum(1 for p in proposals if p["submitted_by"] == "resident_petition")
        == 9
    )
    assert all(p["session_id"] == SESSION for p in proposals)
    assert sum(1 for p in proposals if p["outcome"] == "approved") == 34
    assert sum(1 for p in proposals if p["outcome"] == "rejected") == 5
    assert sum(1 for p in proposals if p["outcome"] == "pending") == 5
    assert sum(1 for p in proposals if p["outcome"] == "not_assessable") == 28
    by_number = {}
    for p in proposals:
        by_number.setdefault(p["proposal_number"], []).append(p)
    # Both FY2025 settlements were certified on the final day; the
    # inventory open question is resolved as certified, not pending.
    for n in ("認定第1号", "認定第2号"):
        assert by_number[n][0]["outcome"] == "approved"
        assert by_number[n][0]["decided_at"] == "2026-09-30"
        assert by_number[n][0]["kind"] == "settlement"
    # The pending items are exactly the five petitions under
    # continued review; they carry no decision date.
    pending = {p["proposal_number"] for p in proposals
               if p["outcome"] == "pending"}
    assert pending == PENDING_PETITIONS
    for p in proposals:
        if p["outcome"] == "pending":
            assert p["decided_at"] is None
            assert p["kind"] == "petition"
    # Reports 32-59 were noted without a vote; their handling day is
    # not published, so no dates are asserted for them.  Report 31
    # (the FY2026 supplementary-budget emergency disposition) was
    # formally approved on the final day.
    reports = [p for p in proposals
               if p["proposal_number"].startswith("報告第")]
    assert len(reports) == 29
    for p in reports:
        if p["proposal_number"] == "報告第31号":
            assert p["outcome"] == "approved"
            assert p["decided_at"] == "2026-09-30"
        else:
            assert p["outcome"] == "not_assessable"
            assert p["decided_at"] is None
            assert p["submitted_at"] is None
    # Three of the seven member-submitted opinion bills were
    # rejected; the four adopted ones are dated 2026-09-30.
    opinions = {p["proposal_number"]: p for p in proposals
                if p["proposal_number"].startswith("議第")}
    assert len(opinions) == 7
    assert {n for n, p in opinions.items() if p["outcome"] == "rejected"} == {
        "議第13号", "議第14号", "議第15号",
    }
    # Petition No. 3 of Reiwa 8 was registered with the acceptance
    # date printed in the petition document table (2026-08-28); the
    # review-results table prints 2026-08-29, a discrepancy kept as
    # an open question in its evidence packet.
    petition3 = by_number["令和8年請願第3号"][0]
    assert petition3["submitted_at"] == "2026-08-28"
    # Petition No. 2 of Reiwa 8 was deemed adopted (みなし採択).
    assert by_number["令和8年請願第2号"][0]["outcome"] == "approved"


def test_votes():
    votes = load("votes.json")
    validate("vote.schema.json", votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 39
    # Votes exist exactly for the decided proposals: the pending
    # petitions and the noted reports have none.
    decided = {pid for pid, p in proposals.items()
               if p["outcome"] not in ("pending", "not_assessable")}
    assert {v["proposal_id"] for v in votes} == decided
    for vote in votes:
        prop = proposals[vote["proposal_id"]]
        # Mito publishes no member-level or faction-level votes; the
        # gap is explicit and nothing is reconstructed.
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        # The minutes cross-check is unfinished, so the nature of
        # the vote is not asserted: method unknown.
        assert vote["method"] == "unknown"
        assert vote["outcome"] == prop["outcome"]
        assert vote["vote_date"] == prop["decided_at"]


def test_faction_votes():
    faction_votes = load("faction_votes.json")
    validate("faction_vote.schema.json", faction_votes)
    # Faction-level votes are not published either.
    assert faction_votes == []


def test_expenses():
    expenses = load("political_activity_expenses.json")
    validate("political_activity_expense.schema.json", expenses)
    # No web publication of the expense reports could be confirmed,
    # so no amount records are registered (the gap is documented in
    # the disclosure profile and the expense evidence packet).
    assert expenses == []
    # System-level arithmetic from the official overview: factions
    # receive 90,000 yen per member per month, so the faction member
    # counts must reproduce the 28-member total of 2,520,000 yen.
    assert sum(FACTION_COUNTS.values()) == 28
    assert sum(c * 90000 for c in FACTION_COUNTS.values()) == 2520000
    packets = load("expense_evidence_packets.json")
    assert len(packets) == 1
    assert packets[0]["subject_id"] == ASM


def test_inspection_trips():
    trips = load("inspection_trips.json")
    validate("inspection_trip.schema.json", trips)
    # A member dispatch was decided, but no publication of the
    # council's own trip reports could be confirmed; the gap is
    # recorded in the disclosure profile and the inspection packet.
    assert trips == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    assert packets[0]["subject_id"] == ASM


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    validate("disclosure_profile.schema.json", profiles)
    assert len(profiles) == 1
    assert profiles[0]["as_of"] == "2026-12-01"
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "not_published"
    assert items["member_votes"]["granularity"] == "none"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["committee_composition"]["availability"] == "published"
    assert items["committee_composition"]["granularity"] == "member"
    assert (
        items["political_activity_expense_reports"]["availability"]
        == "not_published"
    )
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "not_published"
    )
    assert items["meeting_minutes"]["availability"] == "published"
    assert items["inspection_trip_reports"]["availability"] == "unknown"
    assert items["petition_results"]["availability"] == "published"
    assert items["session_broadcast"]["availability"] == "published"


def test_evidence_packets():
    packets = []
    for name in (
        "assembly_evidence_packets.json",
        "proposal_vote_evidence_packets.json",
        "expense_evidence_packets.json",
        "inspection_evidence_packets.json",
    ):
        packets.extend(load(name))
    validate("evidence_packet.schema.json", packets)
    assert len(packets) == 75
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 72
    assert all(p["subject_type"] == "proposal" for p in vote_packets)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert {p["subject_id"] for p in vote_packets} == set(proposals)
    # Only the five pending petitions keep open questions (their
    # conclusions in a later session); petition No. 3 of Reiwa 8
    # additionally keeps the acceptance-date discrepancy between
    # the two official tables.
    pending = [p for p in vote_packets if p["open_questions"]]
    assert len(pending) == 5
    by_subject = {p["subject_id"]: p for p in vote_packets}
    petition3 = next(
        pid for pid, p in proposals.items()
        if p["proposal_number"] == "令和8年請願第3号"
    )
    assert len(by_subject[petition3]["open_questions"]) == 2
    # The assembly packet keeps the open questions the primary
    # sources could not settle (the minutes cross-check, the
    # faction reorganization timing, and the pending petitions).
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    assert len(assembly_packets[0]["open_questions"]) == 3
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 1
    assert len(expense_packets[0]["open_questions"]) == 1
