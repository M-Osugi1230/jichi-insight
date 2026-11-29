"""Issue #1135: Kagawa Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "kagawa-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "kagawa_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-370002-assembly-2023"
SESSION_ID = "jp-local-370002-assembly-2023-session-2026-09"
FACTIONS = {
    "自由民主党香川県政会",
    "香川県議会自由民主党議員会",
    "香川県議会国民民主党議員会",
    "香川県議会立憲民主党議員会",
    "香川県議会公明党議員会",
    "日本共産党香川県議会議員団",
    "香川・せとうちnext",
    "市民派改革ネット",
    "自由保守の会",
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_kagawa_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 16
    assert {r["municipality_key"] for r in records} == {
        "kagawa-prefecture"
    }
    assert len(source_ids()) == 16
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "inspection_trips",
        "political_activity_expenses",
        "proposals",
    } <= categories
    # The assembly catalog uses its own ID prefix so it cannot collide
    # with the fiscal catalog's kagawa-pref-* IDs.
    assert all(
        r["id"].startswith("kagawa-pref-assembly-") for r in records
    )


def test_assembly_record_matches_official_roster():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-370002"
    assert record["name"] == "香川県議会"
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 41 and current membership 41 (no vacancies):
    # the district roster prints 定数41 across 13 districts and the
    # faction roster lists 41 named members.
    assert record["seat_count"] == 41
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [22, 5, 5, 3, 2, 1, 1, 1, 1]
    assert sum(sizes) == 41
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert len(record["committees"]) == 10


def test_session_is_2026_september_regular_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年9月香川県議会定例会"
    assert session["session_type"] == "regular"
    # Convened 2026-09-24 (governor's press conference, 2026-09-07);
    # the final vote day printed in the results list is 2026-10-16.
    assert session["start_date"] == "2026-09-24"
    assert session["end_date"] == "2026-10-16"


def test_proposals_cover_all_kinds_and_outcomes():
    proposals = load("proposals.json")
    assert len(proposals) == 31
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {
        "executive": 16,
        "member": 10,
        "resident_petition": 5,
    }
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 3,
        "ordinance": 3,
        "other": 6,
        "settlement": 4,
        "resolution": 10,
        "petition": 5,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 19, "rejected": 6, "pending": 6}
    # The four FY2025 settlement bills (議案第13-16号) are under
    # continuing review: pending, no decided date, no vote record.
    # They are not recorded as certified.
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert {p["proposal_number"] for p in pending} == {
        "議案第13号",
        "議案第14号",
        "議案第15号",
        "議案第16号",
        "請7-6",
        "陳5-2",
    }
    assert all(p["decided_at"] is None for p in pending)
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 4
    assert all(p["outcome"] == "pending" for p in settlements)
    # All decided bills were decided on the final day, 2026-10-16.
    decided = [p for p in proposals if p["outcome"] != "pending"]
    assert all(p["decided_at"] == "2026-10-16" for p in decided)
    # The governor's 12 initially proposed bills carry the opening day
    # as submitted_at; the settlements and member bills have no
    # officially confirmed submission date and stay null.
    opening = [p for p in proposals if p["submitted_at"] == "2026-09-24"]
    assert {p["proposal_number"] for p in opening} == {
        f"議案第{i}号" for i in range(1, 13)
    }
    # Member bills (opinion-paper drafts): 5 approved, 5 rejected.
    member_bills = {
        p["proposal_number"]: p
        for p in proposals
        if p["proposal_number"].startswith("発議案")
    }
    assert len(member_bills) == 10
    assert {
        n for n, p in member_bills.items() if p["outcome"] == "approved"
    } == {"発議案第2号", "発議案第4号", "発議案第5号", "発議案第6号", "発議案第8号"}
    assert {
        n for n, p in member_bills.items() if p["outcome"] == "rejected"
    } == {"発議案第1号", "発議案第3号", "発議案第7号", "発議案第9号", "発議案第10号"}
    # Petitions: 2 adopted, 1 not adopted, 2 under continuing review.
    # Acceptance numbers are registered exactly as printed (請8-22…).
    petitions = {
        p["proposal_number"]: p
        for p in proposals
        if p["kind"] == "petition"
    }
    assert len(petitions) == 5
    assert petitions["請8-22"]["outcome"] == "approved"
    assert petitions["請8-23"]["outcome"] == "approved"
    assert petitions["請8-25"]["outcome"] == "rejected"
    assert petitions["請7-6"]["outcome"] == "pending"
    assert petitions["陳5-2"]["outcome"] == "pending"


def test_votes_are_not_published_gap_records():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 25
    expected = {
        p["id"] for p in proposals.values() if p["outcome"] != "pending"
    }
    assert len(expected) == 25
    assert {v["proposal_id"] for v in votes} == expected
    for vote in votes:
        # Kagawa publishes neither member-level nor faction-level
        # votes, and the September 2026 plenary minutes are not yet in
        # the minutes system, so the method cannot be cross-checked:
        # method stays unknown and the gap is explicit. Nothing is
        # reconstructed.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["vote_date"] == "2026-10-16"
        assert vote["outcome"] == proposals[vote["proposal_id"]]["outcome"]
    # No faction votes are published either.
    assert load("faction_votes.json") == []


def test_expenses_reconcile_with_official_totals():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 40
    assert {e["fiscal_year"] for e in expenses} == {2025}
    assert {e["recipient_type"] for e in expenses} == {"member"}
    # The official summary table (as of 2026-06-30) lists 40 members;
    # every grant is 300,000 yen/month x 12 = 3,600,000 yen.
    assert all(e["granted_yen"] == 3_600_000 for e in expenses)
    assert sum(e["granted_yen"] for e in expenses) == 144_000_000
    assert sum(e["spent_yen"] for e in expenses) == 118_065_626
    # The printed remainder column totals 29,459,493 yen because
    # members who spent beyond the grant are printed as 0.
    assert sum(e["returned_yen"] for e in expenses) == 29_459_493
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Reports and all attachments (including receipts) have been
        # published on the website since FY2023 grants.
        assert expense["receipt_access"] == "online"
        assert len(expense["breakdown"]) == 10
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            == expense["spent_yen"]
        )
        if expense["spent_yen"] <= expense["granted_yen"]:
            assert expense["returned_yen"] == (
                expense["granted_yen"] - expense["spent_yen"]
            )
        else:
            # Printed as 0 in the official summary table.
            assert expense["returned_yen"] == 0
    overspent = [
        e for e in expenses if e["spent_yen"] > e["granted_yen"]
    ]
    assert len(overspent) == 15
    # The 41st current member (elected in a by-election) is not in
    # the FY2025 summary table; no reason is published and none is
    # recorded.
    assert "武田孝三" not in {e["recipient_name"] for e in expenses}


def test_inspection_trips_are_the_two_published_reports():
    trips = load("inspection_trips.json")
    assert len(trips) == 2
    assert {t["cost_status"] for t in trips} == {"not_published"}
    assert all(t["total_cost_yen"] is None for t in trips)
    assert all(t["report_status"] == "published" for t in trips)
    assert all(t["trip_type"] == "overseas" for t in trips)
    by_id = {t["id"]: t for t in trips}
    taoyuan = by_id[ASSEMBLY_ID + "-trip-2026-taoyuan"]
    assert (taoyuan["start_date"], taoyuan["end_date"]) == (
        "2026-09-20",
        "2026-09-22",
    )
    assert taoyuan["participant_count"] == 9
    assert taoyuan["destinations"] == ["台湾桃園市"]
    brazil = by_id[ASSEMBLY_ID + "-trip-2025-brazil"]
    assert (brazil["start_date"], brazil["end_date"]) == (
        "2025-08-27",
        "2025-09-04",
    )
    assert brazil["participant_count"] == 7
    assert all(
        len(t["participants"]) == t["participant_count"] for t in trips
    )


def test_disclosure_profile_notes():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["item"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "not_published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["member_votes"]["granularity"] == "none"
    assert (
        items["political_activity_expense_reports"]["granularity"]
        == "member"
    )
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "published"
    )
    assert "未収録" in items["meeting_minutes"]["note"]


def test_evidence_packets_cover_every_record():
    proposals = {p["id"] for p in load("proposals.json")}
    votes = {v["id"] for v in load("votes.json")}
    pv = load("proposal_vote_evidence_packets.json")
    assert {
        p["subject_id"] for p in pv if p["subject_type"] == "proposal"
    } == proposals
    assert {
        p["subject_id"] for p in pv if p["subject_type"] == "vote"
    } == votes
    expenses = {e["id"] for e in load("political_activity_expenses.json")}
    ex = load("expense_evidence_packets.json")
    assert {p["subject_id"] for p in ex} == expenses
    trips = {t["id"] for t in load("inspection_trips.json")}
    ins = load("inspection_evidence_packets.json")
    assert {p["subject_id"] for p in ins} == trips
    assembly_packets = load("assembly_evidence_packets.json")
    assert {
        p["subject_id"] for p in assembly_packets
    } == {ASSEMBLY_ID, SESSION_ID}
    assembly_packet = next(
        p for p in assembly_packets if p["subject_id"] == ASSEMBLY_ID
    )
    # Follow-ups: the pending settlements/petitions, and the
    # post-publication cross-check of the vote method.
    assert len(assembly_packet["open_questions"]) == 2


def test_all_sources_resolve_to_catalog():
    ids = source_ids()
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
            assert set(record["sources"]) <= ids, (name, record["id"])
    for name in (
        "assembly_evidence_packets.json",
        "proposal_vote_evidence_packets.json",
        "expense_evidence_packets.json",
        "inspection_evidence_packets.json",
    ):
        for packet_record in load(name):
            for claim_record in packet_record["claims"]:
                assert set(claim_record["source_ids"]) <= ids
