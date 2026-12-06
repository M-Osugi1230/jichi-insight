"""Issue #1266: Gifu Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "gifu-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "gifu_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-210005-assembly-2023"
SESSION_1 = "jp-local-210005-assembly-2023-session-2026-02"
SESSION_4 = "jp-local-210005-assembly-2023-session-2026-09"
JIMIN = "県政自民クラブ"
KENMIN = "県民クラブ"
KOMEI = "岐阜県議会公明党"
KYOSAN = "日本共産党"
FACTIONS = {
    JIMIN,
    KENMIN,
    KOMEI,
    KYOSAN,
    "無所属A",
    "無所属B",
    "無所属C",
}
PENDING_NUMBERS = (
    {f"議第{n}号" for n in range(87, 101)}
    | {"議第109号", "議第110号", "議第111号"}
)


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_gifu_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    # 7 assembly sources, 11 proposal/minutes sources, 7 expense
    # sources and 10 inspection sources.
    assert len(records) == 35
    assert {r["municipality_key"] for r in records} == {
        "gifu-prefecture"
    }
    assert len(source_ids()) == 35
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "inspection_trips",
        "political_activity_expenses",
        "proposals",
    } <= categories


def test_assembly_record_matches_official_roster():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-210005"
    assert record["name"] == "岐阜県議会"
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 46, current membership 45 (one vacancy),
    # per the faction roster as of 2026-05-01.
    assert record["seat_count"] == 46
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [34, 5, 2, 1, 3]
    assert sum(sizes) == 45
    assert len(record["committees"]) == 12


def test_sessions_are_r8_first_and_fourth():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {s["id"]: s for s in sessions}
    first = by_id[SESSION_1]
    assert first["name"] == "令和8年第1回定例会"
    assert first["session_type"] == "regular"
    assert first["start_date"] == "2026-02-26"
    assert first["end_date"] == "2026-03-25"
    fourth = by_id[SESSION_4]
    assert fourth["name"] == "令和8年第4回定例会"
    assert fourth["start_date"] == "2026-09-17"
    assert fourth["end_date"] == "2026-10-08"


def test_proposals_cover_all_116_items():
    proposals = load("proposals.json")
    assert len(proposals) == 116
    per_session = {}
    for proposal in proposals:
        per_session[proposal["session_id"]] = (
            per_session.get(proposal["session_id"], 0) + 1
        )
    assert per_session == {SESSION_1: 78, SESSION_4: 38}
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 28,
        "ordinance": 23,
        "other": 31,
        "personnel": 3,
        "petition": 7,
        "resolution": 10,
        "settlement": 14,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 95, "pending": 17, "rejected": 4}
    by_number = {p["proposal_number"]: p for p in proposals}
    # The FY2025 settlements and the surplus-disposal items were
    # referred to the settlement special committee and remained
    # under continued review at the close of the 4th session, so
    # they are pending and must not read as certified.
    pending = {p["proposal_number"] for p in proposals
               if p["outcome"] == "pending"}
    assert pending == PENDING_NUMBERS
    assert all(
        by_number[n]["decided_at"] is None for n in PENDING_NUMBERS
    )
    assert all(
        by_number[n]["kind"] == "settlement"
        for n in PENDING_NUMBERS
        if int(n[2:-1]) <= 100
    )
    # The FY2026 general account budget passed by majority on the
    # closing day of the 1st session.
    budget = by_number["議第1号"]
    assert budget["kind"] == "budget"
    assert budget["submitted_at"] == "2026-02-26"
    assert budget["decided_at"] == "2026-03-25"
    # Spot dates fixed by the minutes: the public safety
    # commission consent on the opening day, the FY2025
    # supplementary budgets mid-session, the late-submitted bill
    # on the closing day, the settlement-committee motion on
    # 2026-10-02 and the personnel consent on the closing day.
    assert by_number["議第67号"]["decided_at"] == "2026-02-26"
    assert by_number["議第15号"]["decided_at"] == "2026-03-18"
    assert by_number["議第69号"]["submitted_at"] == "2026-03-25"
    assert by_number["県議第13号"]["submitted_at"] == "2026-10-02"
    assert by_number["県議第13号"]["decided_at"] == "2026-10-02"
    assert by_number["議第113号"]["submitted_at"] == "2026-10-08"
    assert by_number["議第113号"]["decided_at"] == "2026-10-08"
    # Petition submission dates are not published, so they stay
    # null rather than being guessed (Aichi precedent).
    assert all(
        p["submitted_at"] is None
        for p in proposals
        if p["kind"] == "petition"
    )


def test_votes_use_minutes_checked_methods():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 116
    methods = [v["method"] for v in votes]
    # Cross-checked against the plenary minutes: the 14 majority
    # items were decided by standing vote, the unanimous items on
    # the minutes-checked days by voice vote (異議なし). The
    # unanimous items decided on 2026-02-26 and 2026-03-18 keep
    # method "unanimous" until those days' minutes are checked
    # (follow-up in Issue #706), and the 17 continued items had
    # no plenary vote at all.
    assert methods.count("standing") == 14
    assert methods.count("voice_vote") == 70
    assert methods.count("unanimous") == 15
    assert methods.count("unknown") == 17
    unknown_numbers = {
        proposals[v["proposal_id"]]["proposal_number"]
        for v in votes
        if v["method"] == "unknown"
    }
    assert unknown_numbers == PENDING_NUMBERS
    for vote in votes:
        # Only faction-level positions are published; member votes
        # are not reconstructed.
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        if proposal["outcome"] == "pending":
            # The session closed on 2026-10-08 with the items
            # still under continued review.
            assert vote["vote_date"] == "2026-10-08"
        else:
            assert vote["vote_date"] == proposal["decided_at"]


def test_faction_votes_match_the_official_table():
    faction_votes = load("faction_votes.json")
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Seven published groups for each of the 14 majority items.
    assert len(faction_votes) == 14 * 7
    assert {fv["faction_name"] for fv in faction_votes} == FACTIONS
    # The table publishes no counts, so all count fields stay
    # null (Ishikawa/Fukui precedent for faction-only tables).
    for fv in faction_votes:
        assert fv["for_count"] is None
        assert fv["against_count"] is None
        assert fv["member_count"] is None
    by_number = {
        proposals[v["proposal_id"]]["proposal_number"]: v["id"]
        for v in votes
    }

    def positions_of(number):
        vote_id = by_number[number]
        return {
            fv["faction_name"]: fv["position"]
            for fv in faction_votes
            if fv["vote_id"] == vote_id
        }

    majority_pattern = {
        JIMIN: "for", KENMIN: "for", KOMEI: "for", KYOSAN: "against",
        "無所属A": "for", "無所属B": "for", "無所属C": "for",
    }
    # FY2026 general account budget: only the Communists against.
    assert positions_of("議第1号") == majority_pattern
    # Bill 86: Kenmin Club is recorded "for" following the
    # assembly's own published correction (the "※" note says the
    # club's stated opposition resulted from a procedural error).
    assert positions_of("議第86号") == majority_pattern
    # Rejected petitions: the table's marks are agreement with
    # the rejection, so positions are converted to support for
    # adoption of the petition itself.
    assert positions_of("請願第39号") == {
        JIMIN: "against", KENMIN: "against", KOMEI: "against",
        KYOSAN: "for", "無所属A": "against", "無所属B": "against",
        "無所属C": "against",
    }
    assert positions_of("請願第44号") == {
        JIMIN: "against", KENMIN: "for", KOMEI: "against",
        KYOSAN: "for", "無所属A": "against", "無所属B": "against",
        "無所属C": "against",
    }


def test_expenses_cover_the_48_fy2025_reports():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 48
    assert {e["fiscal_year"] for e in expenses} == {2025}
    assert {e["recipient_type"] for e in expenses} == {"member"}
    assert len({e["recipient_name"] for e in expenses}) == 48
    # Totals reconcile with the sum of the 48 official reports.
    # Returned is below granted minus spent because reports whose
    # spending exceeded the grant print a zero balance (the excess
    # is borne by the member).
    assert sum(e["granted_yen"] for e in expenses) == 179_520_000
    assert sum(e["spent_yen"] for e in expenses) == 142_244_885
    assert sum(e["returned_yen"] for e in expenses) == 39_096_904
    granted_counts = {}
    for expense in expenses:
        granted_counts[expense["granted_yen"]] = (
            granted_counts.get(expense["granted_yen"], 0) + 1
        )
    assert granted_counts == {
        990_000: 1,
        1_650_000: 1,
        1_980_000: 2,
        3_300_000: 2,
        3_960_000: 42,
    }
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Reports are online; the receipts themselves are only
        # viewable in person at the assembly information room.
        assert expense["receipt_access"] == "in_person_only"
        # The printed category amounts sum to the printed total.
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            == expense["spent_yen"]
        )
        expected_returned = max(
            expense["granted_yen"] - expense["spent_yen"], 0
        )
        assert expense["returned_yen"] == expected_returned


def test_inspection_trips_cover_fy2026_committee_visits():
    trips = load("inspection_trips.json")
    assert len(trips) == 16
    assert sum(t["participant_count"] for t in trips) == 121
    committees = {}
    for trip in trips:
        assert trip["cost_status"] == "not_published"
        assert trip["total_cost_yen"] is None
        assert trip["cost_per_person_yen"] is None
        assert trip["participant_count"] == len(trip["participants"])
        assert trip["start_date"] >= "2026-05-25"
        assert trip["end_date"] <= "2026-08-28"
        key = trip["title"].split("視察")[0]
        committees[key] = committees.get(key, 0) + 1
    assert len(committees) == 9


def test_disclosure_profile_notes():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["item"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "not_published"
    assert items["faction_votes"]["availability"] == "published"
    assert items["faction_votes"]["granularity"] == "faction"
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "not_published"
    )
    assert items["petition_results"]["availability"] == "published"
    # 陳情 are distributed to committees but never voted on, so
    # they are out of scope by the assembly's own rules.
    assert "採決は行われない" in items["petition_results"]["note"]
    assert "起立" in items["meeting_minutes"]["note"]
    assert "突合" in items["meeting_minutes"]["note"]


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
    tp = load("inspection_evidence_packets.json")
    assert {p["subject_id"] for p in tp} == trips
    assembly_packets = load("assembly_evidence_packets.json")
    assert {p["subject_id"] for p in assembly_packets} == {ASSEMBLY_ID}
    # Follow-ups: the pending settlements, the minutes check for
    # the two early decision days, the other FY2026 sessions and
    # the roster variance inside one faction-vote PDF.
    assert len(assembly_packets[0]["open_questions"]) == 4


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
