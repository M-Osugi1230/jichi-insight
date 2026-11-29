"""Issue #1177: Tokushima Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "tokushima-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "tokushima_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-360007-assembly-2023"
SESSION_ID = "jp-local-360007-assembly-2023-session-2026-09"
FACTIONS = {
    "徳島県議会自由民主党",
    "新しい県政を創る会",
    "自由民主党県民会議",
    "グローカルplus",
    "真政会",
    "公明党徳島県議団",
    "日本共産党",
    "護民官",
    "元気とくしま",
    "日本維新の会",
}
CHAIR = "井川龍二"
# Members whose printed breakdown total exceeds the printed spending
# total; the official form applies a downward adjustment
# (委任額超過分調整) so breakdown - adjustment == spent.
ADJUSTMENTS = {"仁木啓人": 2064, "立川了大": 7665, "岸本淳志": 25488}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_tokushima_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 13
    assert {r["municipality_key"] for r in records} == {
        "tokushima-prefecture"
    }
    assert len(source_ids()) == 13
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "inspection_trips",
        "political_activity_expenses",
        "proposals",
    } <= categories
    assert all(
        r["id"].startswith("tokushima-pref-assembly-") for r in records
    )


def test_assembly_record_matches_official_roster():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-360007"
    assert record["name"] == "徳島県議会"
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 38; the official faction roster lists 36
    # named members (2 vacancies).
    assert record["seat_count"] == 38
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [17, 5, 4, 3, 2, 1, 1, 1, 1, 1]
    assert sum(sizes) == 36
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert len(record["committees"]) == 9


def test_session_is_2026_september_regular_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年9月徳島県議会定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-11"
    assert session["end_date"] == "2026-10-07"


def test_proposals_cover_all_items_of_the_session():
    proposals = load("proposals.json")
    assert len(proposals) == 30
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {
        "executive": 27,
        "member": 2,
        "resident_petition": 1,
    }
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 4,
        "ordinance": 8,
        "other": 16,
        "resolution": 1,
        "petition": 1,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 29, "rejected": 1}
    by_number = {p["proposal_number"]: p for p in proposals}
    assert [by_number[f"議案第{i}号"]["kind"] for i in range(1, 28)] == (
        ["budget"] * 4 + ["ordinance"] * 8 + ["other"] * 15
    )
    # The only rejected item is petition No. 22: the committee's
    # non-adoption was upheld on the floor.
    rejected = [p for p in proposals if p["outcome"] == "rejected"]
    assert [p["proposal_number"] for p in rejected] == ["請願第22号"]
    # The censure resolution against the governor was adopted.
    censure = by_number["議員提出議案第2号"]
    assert censure["kind"] == "resolution"
    assert censure["outcome"] == "approved"
    assert censure["submitted_at"] == "2026-10-07"
    assert censure["decided_at"] == "2026-10-07"
    # Submission dates: governor bills and member bill No. 1 on the
    # opening day; the petition has no officially printed date.
    assert by_number["議員提出議案第1号"]["submitted_at"] == "2026-09-11"
    assert by_number["議員提出議案第1号"]["decided_at"] == "2026-09-11"
    assert all(
        by_number[f"議案第{i}号"]["submitted_at"] == "2026-09-11"
        for i in range(1, 28)
    )
    assert all(
        by_number[f"議案第{i}号"]["decided_at"] == "2026-10-07"
        for i in range(1, 28)
    )
    assert by_number["請願第22号"]["submitted_at"] is None
    assert by_number["請願第22号"]["decided_at"] == "2026-10-07"
    # No FY2025 settlement bills were on this session's agenda (they
    # are handled in the November session), so nothing is pending.
    assert all(p["outcome"] != "pending" for p in proposals)


def test_votes_match_the_official_vote_tables():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 30
    assert {v["proposal_id"] for v in votes} == set(proposals)
    by_number = {
        proposals[v["proposal_id"]]["proposal_number"]: v for v in votes
    }
    for vote in votes:
        proposal = proposals[vote["proposal_id"]]
        # The September 2026 plenary minutes are not yet in the
        # minutes system, so the nature of the vote tables cannot be
        # cross-checked: method stays unknown (tracked in #706).
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "published"
        assert vote["vote_date"] == proposal["decided_at"]
        assert vote["outcome"] == proposal["outcome"]
        # The chair never appears in the member votes.
        assert len(vote["member_votes"]) == 35
        assert CHAIR not in {
            m["member_name"] for m in vote["member_votes"]
        }
        counted = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for member_vote in vote["member_votes"]:
            counted[member_vote["position"]] += 1
        assert vote["totals"] == counted
    # Bill No. 1 (FY2026 supplementary budget): 32 for, 3 against.
    assert by_number["議案第1号"]["totals"] == {
        "for": 32,
        "against": 3,
        "abstained": 0,
        "absent": 0,
    }
    # Censure resolution: 28 for, 5 against, 2 absent (left the room).
    assert by_number["議員提出議案第2号"]["totals"] == {
        "for": 28,
        "against": 5,
        "abstained": 0,
        "absent": 2,
    }
    # Petition No. 22: standing members supported the committee's
    # non-adoption, so 8 members are "for" the petition itself and
    # 27 are "against" it.
    assert by_number["請願第22号"]["totals"] == {
        "for": 8,
        "against": 27,
        "abstained": 0,
        "absent": 0,
    }
    # Every other item passed unanimously among voting members.
    others = [
        v
        for n, v in by_number.items()
        if n not in {"議案第1号", "議員提出議案第2号", "請願第22号"}
    ]
    assert len(others) == 27
    assert all(
        v["totals"] == {"for": 35, "against": 0, "abstained": 0, "absent": 0}
        for v in others
    )


def test_faction_votes_are_aggregated_from_member_votes():
    faction_votes = load("faction_votes.json")
    votes = {v["id"]: v for v in load("votes.json")}
    assert len(faction_votes) == 300
    assert {f["vote_id"] for f in faction_votes} == set(votes)
    for vote_id, vote in votes.items():
        rows = [f for f in faction_votes if f["vote_id"] == vote_id]
        assert len(rows) == 10
        assert {f["faction_name"] for f in rows} == FACTIONS
        # member_count is the faction's full strength (the chair is
        # included in his faction's count but casts no vote).
        assert sum(f["member_count"] for f in rows) == 36
        assert (
            sum(f["for_count"] for f in rows) == vote["totals"]["for"]
        )
        assert (
            sum(f["against_count"] for f in rows)
            == vote["totals"]["against"]
        )
        for row in rows:
            if row["for_count"] > 0 and row["against_count"] > 0:
                assert row["position"] == "split"
            elif row["against_count"] == 0 and row["for_count"] > 0:
                assert row["position"] == "for"
            elif row["for_count"] == 0 and row["against_count"] > 0:
                assert row["position"] == "against"


def test_expenses_reconcile_with_official_reports():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 47
    assert {e["fiscal_year"] for e in expenses} == {2025}
    members = [e for e in expenses if e["recipient_type"] == "member"]
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    assert len(members) == 36
    assert len(factions) == 11
    assert {f["recipient_name"] for f in factions} == FACTIONS | {"川友会"}
    # Every member's grant was spent in full (the printed reports
    # carry no remainder column; returned = granted - spent = 0).
    assert sum(e["granted_yen"] for e in members) == 30_817_799
    assert sum(e["spent_yen"] for e in members) == 30_817_799
    assert all(e["returned_yen"] == 0 for e in members)
    assert sum(e["granted_yen"] for e in factions) == 18_420_944
    assert sum(e["spent_yen"] for e in factions) == 12_594_294
    assert sum(e["returned_yen"] for e in factions) == 5_826_650
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Reports and receipts are published on the website.
        assert expense["receipt_access"] == "online"
        assert len(expense["breakdown"]) == 10
        adjustment = ADJUSTMENTS.get(expense["recipient_name"], 0)
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            - adjustment
            == expense["spent_yen"]
        )
        assert expense["returned_yen"] == (
            expense["granted_yen"] - expense["spent_yen"]
        )
    # The one assembly member without an individual grant report
    # (shown as "-" on the official page) has no member record; her
    # faction's report is registered on its own.
    assert "達田良子" not in {e["recipient_name"] for e in members}
    # Kawamata's member record covers only his Kawayukai period
    # (April-October 2025), as printed in his report.
    kawamata = next(
        e for e in members if e["recipient_name"] == "川真田琢巳"
    )
    assert kawamata["granted_yen"] == 50_011
    assert kawamata["spent_yen"] == 50_011


def test_inspection_trips_are_the_thirteen_published_summaries():
    trips = load("inspection_trips.json")
    assert len(trips) == 13
    assert {t["cost_status"] for t in trips} == {"not_published"}
    assert all(t["total_cost_yen"] is None for t in trips)
    assert all(t["cost_per_person_yen"] is None for t in trips)
    assert all(t["report_status"] == "published" for t in trips)
    assert all(t["trip_type"] == "domestic" for t in trips)
    assert all(
        len(t["participants"]) == t["participant_count"] for t in trips
    )
    assert sum(t["participant_count"] for t in trips) == 95
    assert all(t["destinations"] for t in trips)
    assert all(
        "視察箇所" not in d
        for t in trips
        for d in t["destinations"]
    )


def test_disclosure_profile_notes():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["item"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "not_published"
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
    # Follow-ups: the post-publication cross-check of the vote
    # method, and the FY2025 settlement outcome in the November
    # session (both tracked in #706).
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
    profiles = load("disclosure_profiles.json")
    for item in profiles[0]["items"]:
        assert set(item["source_ids"]) <= ids
    for name in (
        "assembly_evidence_packets.json",
        "proposal_vote_evidence_packets.json",
        "expense_evidence_packets.json",
        "inspection_evidence_packets.json",
    ):
        for packet_record in load(name):
            for claim_record in packet_record["claims"]:
                assert set(claim_record["source_ids"]) <= ids
