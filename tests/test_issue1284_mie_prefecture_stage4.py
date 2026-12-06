"""Issue #1284: Mie Prefectural Assembly stage-4 records.

Registers the Reiwa 7 regular session of the year-round Mie
Prefectural Assembly (2025-01-20 to 2025-12-22, 337 days): all
255 decided items with per-member votes (Mie votes by
push-button and publishes every member's vote, so the method
is "recorded" after cross-checking the minutes of all ten
vote days), 1,543 faction votes aggregated from the member
votes, and FY2025 political activity expenses in the exact
published units (seven faction grants and 49 member grants).
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "mie-prefecture" / "assembly"
CATALOG_PATH = ROOT / "data" / "catalog" / "mie_prefecture_assembly_sources.json"
SCHEMAS = ROOT / "schemas"

ASSEMBLY_ID = "jp-local-240001-assembly-2023"
SESSION_ID = "jp-local-240001-assembly-2023-session-2025"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load(name):
    return load_json(DATA / name)


def validate(schema_name, records):
    schema = load_json(SCHEMAS / schema_name)
    for record in records:
        jsonschema.validate(record, schema)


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
        assert record["municipality_key"] == "mie-prefecture"
        assert record["organization"] == "三重県議会"
        assert record["url"].startswith("https://")


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    assembly = records[0]
    assert assembly["id"] == ASSEMBLY_ID
    assert assembly["municipality_id"] == "jp-local-240001"
    assert assembly["name"] == "三重県議会"
    assert assembly["seat_count"] == 48
    assert assembly["term_start"] == "2023-04-30"
    assert assembly["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in assembly["factions"]}
    assert factions == {
        "新政みえ": 18,
        "自由民主党": 16,
        "自民党県議団": 5,
        "草莽": 3,
        "公明党": 2,
        "日本共産党": 1,
        "参政党": 1,
        "無所属": 1,
    }
    assert sum(factions.values()) == 47
    assert len(assembly["committees"]) == 8
    validate("assembly.schema.json", records)


def test_session_record():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和7年定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2025-01-20"
    assert session["end_date"] == "2025-12-22"
    validate("session.schema.json", sessions)


def test_proposals_cover_the_whole_session():
    proposals = load("proposals.json")
    assert len(proposals) == 255
    ids = [p["id"] for p in proposals]
    assert len(ids) == len(set(ids))
    numbers = [p["proposal_number"] for p in proposals]
    assert len(numbers) == len(set(numbers))
    for proposal in proposals:
        assert proposal["assembly_id"] == ASSEMBLY_ID
        assert proposal["session_id"] == SESSION_ID
        assert proposal["review_status"] == "reviewed"
        # submission dates are not printed in the results tables
        assert proposal["submitted_at"] is None
        assert proposal["decided_at"] is not None
    kinds = {}
    outcomes = {}
    submitted_by = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
        outcomes[proposal["outcome"]] = outcomes.get(proposal["outcome"], 0) + 1
        submitted_by[proposal["submitted_by"]] = (
            submitted_by.get(proposal["submitted_by"], 0) + 1
        )
    assert kinds == {
        "budget": 76,
        "ordinance": 76,
        "other": 46,
        "personnel": 10,
        "petition": 18,
        "resolution": 13,
        "settlement": 16,
    }
    assert outcomes == {"approved": 249, "rejected": 6}
    assert submitted_by == {"executive": 218, "member": 19, "resident_petition": 18}
    validate("proposal.schema.json", proposals)


def test_fy2025_initial_budget_bill():
    proposals = load("proposals.json")
    budget = [p for p in proposals if p["proposal_number"] == "議案第14号"]
    assert len(budget) == 1
    assert budget[0]["title"] == "令和7年度三重県一般会計予算"
    assert budget[0]["kind"] == "budget"
    assert budget[0]["decided_at"] == "2025-03-21"
    assert budget[0]["outcome"] == "approved"
    votes = {v["proposal_id"]: v for v in load("votes.json")}
    vote = votes[budget[0]["id"]]
    assert vote["totals"] == {"absent": 0, "abstained": 0, "against": 1, "for": 44}
    against = [m["member_name"] for m in vote["member_votes"] if m["position"] == "against"]
    assert against == ["吉田紋華"]


def test_settlement_certifications_are_approved():
    proposals = load("proposals.json")
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 16
    for proposal in settlements:
        assert proposal["title"].startswith("令和6年度")
        assert proposal["outcome"] == "approved"
        assert proposal["decided_at"] in ("2025-10-24", "2025-11-25")


def test_no_pending_items():
    proposals = load("proposals.json")
    assert not [p for p in proposals if p["outcome"] == "pending"]


def test_votes_are_recorded_with_member_votes():
    votes = load("votes.json")
    assert len(votes) == 255
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert {v["proposal_id"] for v in votes} == set(proposals)
    for vote in votes:
        proposal = proposals[vote["proposal_id"]]
        assert vote["vote_date"] == proposal["decided_at"]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["method"] == "recorded"
        assert vote["member_vote_availability"] == "published"
        totals = vote["totals"]
        counts = {"for": 0, "against": 0, "absent": 0}
        for member_vote in vote["member_votes"]:
            if member_vote["position"] in counts:
                counts[member_vote["position"]] += 1
        assert counts == {
            "for": totals["for"],
            "against": totals["against"],
            "absent": totals["absent"],
        }
        assert totals["abstained"] == 0
        # the chair does not vote and is excluded from member_votes
        chair = "稲垣昭義" if vote["vote_date"] <= "2025-03-31" else "服部富男"
        assert chair not in {m["member_name"] for m in vote["member_votes"]}
    validate("vote.schema.json", votes)


def test_faction_votes_aggregate_member_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 1543
    by_vote = {}
    for faction_vote in faction_votes:
        by_vote.setdefault(faction_vote["vote_id"], []).append(faction_vote)
        if faction_vote["for_count"] > 0 and faction_vote["against_count"] > 0:
            assert faction_vote["position"] == "split"
        elif faction_vote["for_count"] > 0:
            assert faction_vote["position"] == "for"
        elif faction_vote["against_count"] > 0:
            assert faction_vote["position"] == "against"
    assert set(by_vote) == set(votes)
    expected_members = {
        "2025-01-20": 46,
        "2025-02-27": 46,
        "2025-03-21": 46,
        "2025-03-31": 46,
        "2025-05-16": 45,
        "2025-06-30": 45,
        "2025-10-24": 48,
        "2025-11-25": 47,
        "2025-12-05": 47,
        "2025-12-22": 47,
    }
    for vote_id, rows in by_vote.items():
        vote = votes[vote_id]
        assert sum(r["for_count"] for r in rows) == vote["totals"]["for"]
        assert sum(r["against_count"] for r in rows) == vote["totals"]["against"]
        # member_count includes the chair
        assert sum(r["member_count"] for r in rows) == expected_members[vote["vote_date"]]
    validate("faction_vote.schema.json", faction_votes)


def test_political_activity_expenses_reconcile():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 56
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert len(factions) == 7
    assert len(members) == 49
    for expense in expenses:
        assert expense["fiscal_year"] == 2025
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == expense["spent_yen"]
        assert expense["returned_yen"] == max(
            0, expense["granted_yen"] - expense["spent_yen"]
        )
    assert len(factions[0]["breakdown"]) == 9
    assert all(len(e["breakdown"]) == 10 for e in members)
    assert sum(e["granted_yen"] for e in expenses) == 181_590_000
    assert sum(e["spent_yen"] for e in expenses) == 140_017_104
    assert sum(e["returned_yen"] for e in expenses) == 43_070_611
    sanseito = [e for e in factions if e["recipient_name"] == "参政党"]
    assert len(sanseito) == 1
    assert sanseito[0]["granted_yen"] == 0
    assert sanseito[0]["spent_yen"] == 0
    validate("political_activity_expense.schema.json", expenses)


def test_no_inspection_trips_registered():
    assert load("inspection_trips.json") == []
    assert load("inspection_evidence_packets.json") == []


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["item"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_receipts"]["availability"] == "published"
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
    validate("disclosure_profile.schema.json", profiles)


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
    assert {p["subject_id"] for p in assembly_packets} == {ASSEMBLY_ID, SESSION_ID}
    for packet in pv_packets + expense_packets + assembly_packets:
        assert packet["review_status"] == "reviewed"
        assert packet["claims"]
    validate(
        "evidence_packet.schema.json",
        pv_packets + expense_packets + assembly_packets,
    )


def test_all_sources_resolve_in_catalogs():
    catalog_ids = {record["id"] for record in load_json(CATALOG_PATH)["records"]}
    for name in (
        "assembly_records.json",
        "sessions.json",
        "proposals.json",
        "votes.json",
        "faction_votes.json",
        "political_activity_expenses.json",
        "inspection_trips.json",
        "disclosure_profiles.json",
    ):
        for record in load(name):
            assert record["sources"], (name, record["id"])
            for source_id in record["sources"]:
                assert source_id in catalog_ids, (name, record["id"], source_id)
