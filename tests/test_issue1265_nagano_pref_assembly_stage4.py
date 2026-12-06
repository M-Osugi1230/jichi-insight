"""Issue #1265: Nagano Prefectural Assembly stage-4 records.

Registers the February 2026 regular session (443rd, which voted the
FY2026 initial budget) and the September 2026 regular session (445th,
which handled the FY2025 settlements), FY2025 political activity
expenses by faction, and the assembly's disclosure profile. Nagano
does not publish per-member or per-faction votes, so votes are
recorded with the explicit not-published form (same model as Toyama
Prefecture).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "nagano-prefecture" / "assembly"
CATALOG_PATH = ROOT / "data" / "catalog" / "nagano_prefecture_assembly_sources.json"

ASSEMBLY_ID = "jp-local-200000-assembly-2023"
FEB_ID = "jp-local-200000-assembly-2023-session-2026-02"
SEP_ID = "jp-local-200000-assembly-2023-session-2026-09"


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
    assert len(records) == 29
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
        assert record["municipality_key"] == "nagano-prefecture"
        assert record["organization"] == "長野県議会"
        assert record["url"].startswith("https://")


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    assembly = records[0]
    assert assembly["id"] == ASSEMBLY_ID
    assert assembly["municipality_id"] == "jp-local-200000"
    assert assembly["name"] == "長野県議会"
    assert assembly["seat_count"] == 57
    assert assembly["term_start"] == "2023-04-30"
    assert assembly["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in assembly["factions"]}
    assert factions == {
        "自由民主党県議団": 24,
        "改革信州": 13,
        "新政策議員団": 7,
        "日本共産党県議団": 6,
        "公明党長野県議団": 5,
        "無所属": 2,
    }
    assert sum(factions.values()) == 57
    assert len(assembly["committees"]) == 9


def test_session_records():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert set(sessions) == {FEB_ID, SEP_ID}
    feb = sessions[FEB_ID]
    assert feb["name"] == "令和8年2月定例会"
    assert feb["session_type"] == "regular"
    assert feb["start_date"] == "2026-02-13"
    assert feb["end_date"] == "2026-03-16"
    sep = sessions[SEP_ID]
    assert sep["name"] == "令和8年9月定例会"
    assert sep["session_type"] == "regular"
    assert sep["start_date"] == "2026-09-24"
    assert sep["end_date"] == "2026-10-14"


def test_proposals_cover_both_sessions():
    proposals = load("proposals.json")
    assert len(proposals) == 185
    ids = [p["id"] for p in proposals]
    assert len(ids) == len(set(ids))
    for session_id, count in ((FEB_ID, 97), (SEP_ID, 88)):
        numbers = [p["proposal_number"] for p in proposals if p["session_id"] == session_id]
        assert len(numbers) == count
        assert len(numbers) == len(set(numbers))
    for proposal in proposals:
        assert proposal["assembly_id"] == ASSEMBLY_ID
        assert proposal["review_status"] == "reviewed"
    kinds = {}
    outcomes = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
        outcomes[proposal["outcome"]] = outcomes.get(proposal["outcome"], 0) + 1
    assert kinds == {
        "budget": 29,
        "ordinance": 30,
        "other": 33,
        "resolution": 30,
        "petition": 59,
        "personnel": 2,
        "settlement": 2,
    }
    assert outcomes == {"approved": 156, "pending": 17, "withdrawn": 12}


def test_february_budget_bills():
    proposals = load("proposals.json")
    feb_budgets = [
        p for p in proposals
        if p["session_id"] == FEB_ID and p["kind"] == "budget"
    ]
    assert len(feb_budgets) == 28
    first = [p for p in feb_budgets if p["proposal_number"] == "第1号"]
    assert len(first) == 1
    assert first[0]["title"] == "令和８年度長野県一般会計予算案"
    assert first[0]["submitted_at"] == "2026-02-13"
    assert first[0]["decided_at"] == "2026-03-12"
    assert first[0]["outcome"] == "approved"


def test_settlement_proposals_are_pending_without_decision_date():
    proposals = load("proposals.json")
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 2
    for proposal in settlements:
        assert proposal["session_id"] == SEP_ID
        assert proposal["outcome"] == "pending"
        assert proposal["decided_at"] is None
        assert proposal["submitted_at"] == "2026-09-24"
    votes = load("votes.json")
    settlement_ids = {p["id"] for p in settlements}
    assert not [v for v in votes if v["proposal_id"] in settlement_ids]


def test_pending_petitions_have_no_votes():
    proposals = load("proposals.json")
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert len(pending) == 17
    pending_petitions = [p for p in pending if p["kind"] == "petition"]
    assert len(pending_petitions) == 15
    for proposal in pending_petitions:
        assert proposal["decided_at"] is None
    votes = load("votes.json")
    pending_ids = {p["id"] for p in pending}
    assert not [v for v in votes if v["proposal_id"] in pending_ids]


def test_withdrawn_petitions_have_approval_votes():
    proposals = load("proposals.json")
    withdrawn = [p for p in proposals if p["outcome"] == "withdrawn"]
    assert len(withdrawn) == 12
    votes = {v["proposal_id"]: v for v in load("votes.json")}
    for proposal in withdrawn:
        assert proposal["kind"] == "petition"
        assert proposal["decided_at"] == "2026-10-06"
        vote = votes[proposal["id"]]
        assert vote["outcome"] == "approved"
        assert vote["vote_date"] == "2026-10-06"


def test_votes_use_not_published_form():
    votes = load("votes.json")
    assert len(votes) == 168
    proposals = {p["id"]: p for p in load("proposals.json")}
    for vote in votes:
        proposal = proposals[vote["proposal_id"]]
        assert vote["session_id"] == proposal["session_id"]
        assert vote["vote_date"] == proposal["decided_at"]
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["item_scope"] == "plenary"
        if proposal["outcome"] == "withdrawn":
            assert vote["outcome"] == "approved"
        else:
            assert vote["outcome"] == proposal["outcome"]
    assert load("faction_votes.json") == []


def test_political_activity_expenses_reconcile():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 7
    total_granted = 0
    total_spent = 0
    total_returned = 0
    for expense in expenses:
        assert expense["fiscal_year"] == 2025
        assert expense["recipient_type"] == "faction"
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "in_person_only"
        assert len(expense["breakdown"]) == 9
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == expense["spent_yen"]
        assert expense["granted_yen"] - expense["spent_yen"] == expense["returned_yen"]
        total_granted += expense["granted_yen"]
        total_spent += expense["spent_yen"]
        total_returned += expense["returned_yen"]
    assert total_granted == 208_320_000
    assert total_spent == 200_426_218
    assert total_returned == 7_893_782


def test_no_inspection_trips_registered():
    assert load("inspection_trips.json") == []
    assert load("inspection_evidence_packets.json") == []


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["key"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "not_published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_receipts"]["availability"] == "not_published"
    assert items["inspection_trip_reports"]["availability"] == "not_published"
    for key in (
        "member_roster",
        "faction_composition",
        "committee_composition",
        "meeting_minutes",
        "session_broadcast",
        "proposals_and_results",
        "political_activity_expense_reports",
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

    assembly_packets = load("assembly_evidence_packets.json")
    assert {p["subject_id"] for p in assembly_packets} == {ASSEMBLY_ID, FEB_ID, SEP_ID}
    for packet in pv_packets + expense_packets + assembly_packets:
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
