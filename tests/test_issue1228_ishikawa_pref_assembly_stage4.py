"""Issue #1228: Ishikawa Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "ishikawa-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "ishikawa_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-170003-assembly-2023"
SESSION_ID = "jp-local-170003-assembly-2023-session-2026-09"
JIMIN = "自由民主党石川県議会議員協議会"
MIRAI = "未来石川議員会"
KOMEI = "公明党"
KYOSAN = "日本共産党"
MASSUGU = "まっすぐ県民目線の会"
SANSEI = "参政党"
FACTIONS = {JIMIN, MIRAI, KOMEI, KYOSAN, MASSUGU, SANSEI}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_ishikawa_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    # 11 assembly/session sources plus one document per expense
    # report (45).
    assert len(records) == 56
    assert {r["municipality_key"] for r in records} == {
        "ishikawa-prefecture"
    }
    assert len(source_ids()) == 56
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
    assert record["municipality_id"] == "jp-local-170003"
    assert record["name"] == "石川県議会"
    # Term as printed on the official roster (2026-03-02).
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 41, current membership 40 (one vacancy in
    # the Kanazawa City district).
    assert record["seat_count"] == 41
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [29, 6, 2, 1, 1, 1]
    assert sum(sizes) == 40
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert len(record["committees"]) == 10
    assert "決算特別委員会" in record["committees"]


def test_session_is_r8_fourth_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年第4回定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-08"
    assert session["end_date"] == "2026-09-30"


def test_proposals_cover_all_79_items():
    proposals = load("proposals.json")
    assert len(proposals) == 79
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {
        "executive": 63,
        "member": 10,
        "resident_petition": 6,
    }
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 3,
        "ordinance": 4,
        "other": 37,
        "personnel": 2,
        "petition": 6,
        "resolution": 10,
        "settlement": 17,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 53, "rejected": 7, "pending": 19}
    # Every decided item was decided on 2026-09-30; the 19 pending
    # items (17 FY2025 settlements and bills 38/39 on undistributed
    # surplus) carry no decision date.
    for proposal in proposals:
        if proposal["outcome"] == "pending":
            assert proposal["decided_at"] is None
        else:
            assert proposal["decided_at"] == "2026-09-30"
    # The settlements carry no bill numbers in the official results
    # list, so the number follows the Gunma/Chiba precedent.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 17
    assert {p["proposal_number"] for p in settlements} == {"決算認定"}
    assert all(p["submitted_at"] == "2026-09-08" for p in settlements)
    # Member opinion bills and petitions have no published
    # submission dates, so submitted_at stays null (Tochigi and
    # Ibaraki precedent) rather than being guessed.
    assert all(
        p["submitted_at"] is None
        for p in proposals
        if p["submitted_by"] in ("member", "resident_petition")
    )
    # Governor bills: 1-43 on the opening day, bill 44 on
    # 2026-09-17, the two personnel bills on 2026-09-30.
    gov = {
        p["proposal_number"]: p
        for p in proposals
        if p["submitted_by"] == "executive" and p["kind"] != "settlement"
    }
    assert gov["議案第44号"]["submitted_at"] == "2026-09-17"
    assert gov["議案第45号"]["submitted_at"] == "2026-09-30"
    assert gov["議案第46号"]["submitted_at"] == "2026-09-30"


def test_votes_use_minutes_checked_methods():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 79
    assert {v["vote_date"] for v in votes} == {"2026-09-30"}
    methods = [v["method"] for v in votes]
    # Cross-checked against the 2026-09-30 plenary minutes: the 11
    # debated items were decided by standing vote, everything else
    # (including the continuation decisions) by no-objection.
    assert methods.count("standing") == 11
    assert methods.count("unanimous") == 68
    for vote in votes:
        # Only faction-level positions are published; member votes
        # are not reconstructed.
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["outcome"] == proposals[vote["proposal_id"]][
            "outcome"
        ]
    standing_numbers = {
        proposals[v["proposal_id"]]["proposal_number"]
        for v in votes
        if v["method"] == "standing"
    }
    assert standing_numbers == {
        "議会第6号", "議会第7号", "議会第8号", "議会第9号", "議会第10号",
        "議案第1号", "議案第8号",
        "請願第54号", "請願第55号", "請願第56号", "請願第57号",
    }


def test_faction_votes_match_the_official_table():
    faction_votes = load("faction_votes.json")
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Six factions for each of the 60 decided items. The 19 pending
    # items have no faction votes: the table prints 継 (continue)
    # for every faction, which has no position value.
    assert len(faction_votes) == 60 * 6
    decided_vote_ids = {
        v["id"]
        for v in votes
        if proposals[v["proposal_id"]]["outcome"] != "pending"
    }
    assert {fv["vote_id"] for fv in faction_votes} == decided_vote_ids
    assert {fv["faction_name"] for fv in faction_votes} == FACTIONS
    positions = [fv["position"] for fv in faction_votes]
    assert positions.count("for") == 329
    assert positions.count("against") == 31
    # The table publishes no counts, so all count fields stay null
    # (Ibaraki precedent for faction-only tables).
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

    # Governor bill 1 (FY2026 general-account supplementary budget):
    # only the Communists against, exactly as printed.
    assert positions_of("議案第1号") == {
        JIMIN: "for", MIRAI: "for", KOMEI: "for",
        KYOSAN: "against", MASSUGU: "for", SANSEI: "for",
    }
    # Opinion bill 10 (rejected): only the Communists for.
    assert positions_of("議会第10号") == {
        JIMIN: "against", MIRAI: "against", KOMEI: "against",
        KYOSAN: "for", MASSUGU: "against", SANSEI: "against",
    }
    # Petition 53-1 (adopted unanimously) and petition 57.
    assert set(positions_of("請願第53号の1").values()) == {"for"}
    assert positions_of("請願第57号") == {
        JIMIN: "against", MIRAI: "for", KOMEI: "for",
        KYOSAN: "for", MASSUGU: "against", SANSEI: "for",
    }


def test_expenses_cover_the_45_fy2025_reports():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 45
    assert {e["fiscal_year"] for e in expenses} == {2025}
    types = [e["recipient_type"] for e in expenses]
    assert types.count("faction") == 2
    assert types.count("member") == 43
    assert {e["recipient_name"] for e in expenses if
            e["recipient_type"] == "faction"} == {MIRAI, KOMEI}
    # Totals reconcile with the sum of the 45 official reports.
    assert sum(e["granted_yen"] for e in expenses) == 144_900_000
    assert sum(e["spent_yen"] for e in expenses) == 118_071_659
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Receipt copies are viewable only at the assembly library.
        assert expense["receipt_access"] == "in_person_only"
        # The printed category amounts sum to the printed total.
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            == expense["spent_yen"]
        )
        if expense["returned_yen"] is not None:
            assert expense["returned_yen"] == (
                expense["granted_yen"] - expense["spent_yen"]
            )
    # 18 reports print a negative balance (spending above the
    # grant); returned_yen cannot be negative in the schema, so it
    # stays null (Maebashi precedent).
    assert sum(1 for e in expenses if e["returned_yen"] is None) == 18
    assert (
        sum(e["returned_yen"] for e in expenses
            if e["returned_yen"] is not None)
        == 28_617_196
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
        == "restricted"
    )
    assert items["petition_results"]["availability"] == "published"
    # The minutes cross-check succeeded for Ishikawa, so the method
    # is recorded rather than left unknown.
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
    # Follow-ups: the pending settlements/surplus bills once
    # decided, and the other FY2026 sessions.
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
