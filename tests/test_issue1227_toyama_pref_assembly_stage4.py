"""Issue #1227: Toyama Prefectural Assembly stage-4 records.

Registers the September 2026 regular session (Reiwa 8) proposals and
plenary outcomes, FY2025 political activity expenses by faction, and
committee inspection trips. Toyama does not publish per-member or
per-faction votes, so votes are recorded with the explicit
not-published form (same model as Fukuoka Prefecture).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "toyama-prefecture" / "assembly"
CATALOG_PATH = ROOT / "data" / "catalog" / "toyama_prefecture_assembly_sources.json"

ASSEMBLY_ID = "jp-local-160008-assembly-2023"
SESSION_ID = "jp-local-160008-assembly-2023-session-2026-09"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load(name):
    return load_json(DATA / name)


def all_catalog_source_ids():
    catalog = load_json(CATALOG_PATH)
    return {record["id"] for record in catalog["records"]}


def test_catalog_has_required_fields_and_unique_ids():
    catalog = load_json(CATALOG_PATH)
    assert catalog["version"] == "0.1.0"
    assert catalog["scope"] == "pilot"
    records = catalog["records"]
    assert len(records) == 30
    ids = [record["id"] for record in records]
    assert len(ids) == len(set(ids))
    for record in records:
        for key in (
            "id",
            "municipality_key",
            "organization",
            "category",
            "title",
            "url",
            "source_kind",
            "availability",
            "indexed_at",
            "review_status",
            "confidence",
            "notes",
        ):
            assert record[key], (record["id"], key)
        assert record["municipality_key"] == "toyama-prefecture"
        assert record["organization"] == "富山県議会"
        assert record["url"].startswith("https://")


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    assembly = records[0]
    assert assembly["id"] == ASSEMBLY_ID
    assert assembly["municipality_id"] == "jp-local-160008"
    assert assembly["name"] == "富山県議会"
    assert assembly["seat_count"] == 40
    assert assembly["term_start"] == "2023-04-30"
    assert assembly["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in assembly["factions"]}
    assert factions == {
        "自由民主党富山県議会議員会": 34,
        "富山県議会立憲民主党議員会": 3,
        "日本共産党富山県議員会": 1,
        "公明党富山県議員会": 1,
    }
    assert sum(factions.values()) == 39
    assert len(assembly["committees"]) == 11


def test_session_record():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["assembly_id"] == ASSEMBLY_ID
    assert session["name"] == "令和8年9月定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-07"
    assert session["end_date"] == "2026-09-30"


def test_proposals_cover_september_session():
    proposals = load("proposals.json")
    assert len(proposals) == 47
    numbers = [p["proposal_number"] for p in proposals]
    assert len(numbers) == len(set(numbers))
    for proposal in proposals:
        assert proposal["assembly_id"] == ASSEMBLY_ID
        assert proposal["session_id"] == SESSION_ID
        assert proposal["review_status"] == "reviewed"
    kinds = {}
    outcomes = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
        outcomes[proposal["outcome"]] = outcomes.get(proposal["outcome"], 0) + 1
    assert kinds == {
        "budget": 6,
        "ordinance": 8,
        "other": 20,
        "resolution": 6,
        "settlement": 7,
    }
    assert outcomes == {"approved": 39, "pending": 7, "rejected": 1}


def test_settlement_proposals_are_pending_without_decision_date():
    proposals = load("proposals.json")
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 7
    for proposal in settlements:
        assert proposal["outcome"] == "pending"
        assert proposal["decided_at"] is None
        assert proposal["submitted_at"] == "2026-09-07"
    votes = load("votes.json")
    settlement_ids = {p["id"] for p in settlements}
    assert not [v for v in votes if v["proposal_id"] in settlement_ids]


def test_rejected_member_resolution():
    proposals = load("proposals.json")
    rejected = [p for p in proposals if p["outcome"] == "rejected"]
    assert len(rejected) == 1
    assert rejected[0]["proposal_number"] == "議員提出議案第13号"
    assert rejected[0]["submitted_by"] == "member"
    votes = load("votes.json")
    vote = [v for v in votes if v["proposal_id"] == rejected[0]["id"]]
    assert len(vote) == 1
    assert vote[0]["outcome"] == "rejected"


def test_votes_use_not_published_form():
    votes = load("votes.json")
    assert len(votes) == 40
    proposals = {p["id"]: p for p in load("proposals.json")}
    for vote in votes:
        assert vote["session_id"] == SESSION_ID
        assert vote["vote_date"] == "2026-09-30"
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["outcome"] == proposals[vote["proposal_id"]]["outcome"]
    assert load("faction_votes.json") == []


def test_political_activity_expenses_reconcile():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 5
    total_granted = 0
    total_spent = 0
    total_returned = 0
    for expense in expenses:
        assert expense["fiscal_year"] == 2025
        assert expense["recipient_type"] == "faction"
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        assert len(expense["breakdown"]) == 10
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == expense["spent_yen"]
        if expense["returned_yen"] is not None:
            assert expense["granted_yen"] - expense["spent_yen"] == expense["returned_yen"]
            total_returned += expense["returned_yen"]
        total_granted += expense["granted_yen"]
        total_spent += expense["spent_yen"]
    assert total_granted == 144_000_000
    assert total_spent == 112_249_757
    assert total_returned == 31_947_887


def test_self_funded_expense_has_null_returned():
    expenses = load("political_activity_expenses.json")
    jcp = [e for e in expenses if e["recipient_name"] == "日本共産党"]
    assert len(jcp) == 1
    assert jcp[0]["granted_yen"] == 3_600_000
    assert jcp[0]["spent_yen"] == 3_797_644
    assert jcp[0]["returned_yen"] is None


def test_inspection_trips():
    trips = load("inspection_trips.json")
    assert len(trips) == 10
    for trip in trips:
        assert trip["assembly_id"] == ASSEMBLY_ID
        assert trip["trip_type"] == "domestic"
        assert trip["cost_status"] == "not_published"
        assert trip["total_cost_yen"] is None
        assert trip["cost_per_person_yen"] is None
        assert trip["report_status"] == "published"
        assert trip["participant_count"] == len(trip["participants"])
        assert trip["destinations"]
    counts = sorted(t["participant_count"] for t in trips)
    assert counts == [7, 7, 8, 8, 8, 8, 8, 8, 9, 10]


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["key"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "not_published"
    assert items["faction_votes"]["availability"] == "not_published"
    for key in (
        "member_roster",
        "faction_composition",
        "committee_composition",
        "meeting_minutes",
        "session_broadcast",
        "proposals_and_results",
        "political_activity_expense_reports",
        "political_activity_expense_receipts",
        "inspection_trip_reports",
        "petition_results",
    ):
        assert items[key]["availability"] == "published", key


def test_evidence_packets_cover_every_record():
    proposals = load("proposals.json")
    votes = load("votes.json")
    pv_packets = load("proposal_vote_evidence_packets.json")
    assert len(pv_packets) == len(proposals) + len(votes)
    covered = {(p["subject_type"], p["subject_id"]) for p in pv_packets}
    for proposal in proposals:
        assert ("proposal", proposal["id"]) in covered
    for vote in votes:
        assert ("vote", vote["id"]) in covered

    expenses = load("political_activity_expenses.json")
    expense_packets = load("expense_evidence_packets.json")
    assert {p["subject_id"] for p in expense_packets} == {e["id"] for e in expenses}

    trips = load("inspection_trips.json")
    trip_packets = load("inspection_evidence_packets.json")
    assert {p["subject_id"] for p in trip_packets} == {t["id"] for t in trips}

    assembly_packets = load("assembly_evidence_packets.json")
    assert {p["subject_id"] for p in assembly_packets} == {ASSEMBLY_ID, SESSION_ID}
    for packet in (
        pv_packets + expense_packets + trip_packets + assembly_packets
    ):
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]


def test_all_sources_resolve_in_catalogs():
    catalog_ids = all_catalog_source_ids()
    for name in (
        "assembly_records.json",
        "sessions.json",
        "proposals.json",
        "votes.json",
        "political_activity_expenses.json",
        "inspection_trips.json",
        "disclosure_profiles.json",
    ):
        for record in load(name):
            assert record["sources"], (name, record["id"])
            for source_id in record["sources"]:
                assert source_id in catalog_ids, (name, record["id"], source_id)
