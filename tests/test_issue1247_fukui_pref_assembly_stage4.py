"""Issue #1247: Fukui Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "fukui-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "fukui_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-180009-assembly-2023"
SESSION_ID = "jp-local-180009-assembly-2023-session-2026-09"
JIMIN = "自民党福井県議会"
MINSYU = "民主・みらい"
FUKUI = "ふくいの党"
WAKASA = "越前若狭の会"
KOMEI = "公明党"
FACTIONS = {JIMIN, MINSYU, FUKUI, WAKASA, KOMEI}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_fukui_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    # 12 assembly/session sources plus one document per expense
    # report (38).
    assert len(records) == 50
    assert {r["municipality_key"] for r in records} == {
        "fukui-prefecture"
    }
    assert len(source_ids()) == 50
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "political_activity_expenses",
        "proposals",
    } <= categories


def test_assembly_record_matches_official_roster():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-180009"
    assert record["name"] == "福井県議会"
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 37, current membership 36 (one vacancy in
    # the Fukui City district).
    assert record["seat_count"] == 37
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [26, 4, 3, 2, 1]
    assert sum(sizes) == 36
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert len(record["committees"]) == 7


def test_session_is_r8_444th_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年第444回定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-03"
    assert session["end_date"] == "2026-10-07"


def test_proposals_cover_all_23_items():
    proposals = load("proposals.json")
    assert len(proposals) == 23
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {"executive": 21, "member": 2}
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 7,
        "ordinance": 2,
        "other": 8,
        "personnel": 2,
        "resolution": 2,
        "settlement": 2,
    }
    # All 23 items were approved; there are no pending items. The
    # two FY2025 settlements were under continued review at the end
    # of the 444th session but were certified on 2026-11-27 at the
    # 445th session, before this registration, so they are recorded
    # with that decision date rather than as pending.
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 23}
    by_number = {p["proposal_number"]: p for p in proposals}
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert {p["proposal_number"] for p in settlements} == {
        "第74号議案",
        "第75号議案",
    }
    assert all(p["decided_at"] == "2026-11-27" for p in settlements)
    assert all(p["submitted_at"] == "2026-09-03" for p in settlements)
    # Opinion bill 42 was proposed and decided on the opening day.
    assert by_number["発議第42号"]["submitted_at"] == "2026-09-03"
    assert by_number["発議第42号"]["decided_at"] == "2026-09-03"
    # Governor bills 58-75 were proposed together on the opening
    # day; bill 76 on 2026-09-28; the personnel bills on the
    # closing day.
    assert by_number["第76号議案"]["submitted_at"] == "2026-09-28"
    assert by_number["第77号議案"]["submitted_at"] == "2026-10-07"
    assert by_number["第78号議案"]["submitted_at"] == "2026-10-07"
    assert all(
        p["decided_at"] == "2026-10-07"
        for p in proposals
        if p["kind"] != "settlement"
        and p["proposal_number"] != "発議第42号"
    )


def test_votes_use_minutes_checked_methods():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 23
    methods = [v["method"] for v in votes]
    # Cross-checked against the 444th session minutes (days 1 and
    # 6): every item was decided by standing vote. The two
    # settlements were decided at the 445th session, whose minutes
    # are not yet published, so their method stays unknown.
    assert methods.count("standing") == 21
    assert methods.count("unknown") == 2
    unknown_numbers = {
        proposals[v["proposal_id"]]["proposal_number"]
        for v in votes
        if v["method"] == "unknown"
    }
    assert unknown_numbers == {"第74号議案", "第75号議案"}
    for vote in votes:
        # Only faction-level positions are published; member votes
        # are not reconstructed.
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["outcome"] == proposals[vote["proposal_id"]][
            "outcome"
        ]
        assert vote["vote_date"] == proposals[vote["proposal_id"]][
            "decided_at"
        ]


def test_faction_votes_match_the_official_table():
    faction_votes = load("faction_votes.json")
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Five factions for each of the 23 items (the settlements take
    # their positions from the 445th session table, where all five
    # factions were in favour).
    assert len(faction_votes) == 23 * 5
    assert {fv["vote_id"] for fv in faction_votes} == {
        v["id"] for v in votes
    }
    assert {fv["faction_name"] for fv in faction_votes} == FACTIONS
    positions = [fv["position"] for fv in faction_votes]
    assert positions.count("for") == 114
    assert positions.count("against") == 1
    # The table publishes no counts, so all count fields stay null
    # (Ishikawa precedent for faction-only tables).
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

    # Opinion bill 42 (used-fuel measures): only Minshu-Mirai
    # against, exactly as printed.
    assert positions_of("発議第42号") == {
        JIMIN: "for",
        MINSYU: "against",
        FUKUI: "for",
        WAKASA: "for",
        KOMEI: "for",
    }
    # A governor budget bill and a settlement: all factions for.
    assert set(positions_of("第58号議案").values()) == {"for"}
    assert set(positions_of("第74号議案").values()) == {"for"}


def test_expenses_cover_the_38_fy2025_reports():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 38
    assert {e["fiscal_year"] for e in expenses} == {2025}
    types = [e["recipient_type"] for e in expenses]
    assert types.count("faction") == 1
    assert types.count("member") == 37
    assert {
        e["recipient_name"]
        for e in expenses
        if e["recipient_type"] == "faction"
    } == {MINSYU}
    # Totals reconcile with the sum of the 38 official reports.
    assert sum(e["granted_yen"] for e in expenses) == 129_600_000
    assert sum(e["spent_yen"] for e in expenses) == 99_300_200
    assert sum(e["returned_yen"] for e in expenses) == 30_518_635
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Receipts and payment certificates are published inside
        # the same PDFs.
        assert expense["receipt_access"] == "published"
        # The printed category amounts sum to the printed total.
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            == expense["spent_yen"]
        )


def test_inspection_trips_empty_with_disclosed_gap():
    assert load("inspection_trips.json") == []
    assert load("inspection_evidence_packets.json") == []
    profiles = load("disclosure_profiles.json")
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert items["inspection_trip_reports"]["availability"] == (
        "not_published"
    )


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
        == "published"
    )
    assert items["petition_results"]["availability"] == "published"
    # The minutes cross-check succeeded for the 444th session, so
    # the method is recorded rather than left unknown.
    assert "起立採決" in items["meeting_minutes"]["note"]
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
    assembly_packets = load("assembly_evidence_packets.json")
    assert {
        p["subject_id"] for p in assembly_packets
    } == {ASSEMBLY_ID, SESSION_ID}
    assembly_packet = next(
        p for p in assembly_packets if p["subject_id"] == ASSEMBLY_ID
    )
    # Follow-ups: confirm the settlement vote method once the
    # 445th session minutes are published, and register the other
    # FY2026 sessions.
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
