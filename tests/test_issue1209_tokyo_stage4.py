"""Issue #1209: Tokyo Metropolitan Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "tokyo-prefecture" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "tokyo_prefecture_assembly_sources.json"
ASSEMBLY_ID = "jp-local-130001-assembly-2025"
SESSION_ID = "jp-local-130001-assembly-2025-session-2026-02"

CURRENT_FACTIONS = {
    "都民ファーストの会 東京都議団": 31,
    "東京都議会自由民主党": 23,
    "東京都議会立憲民主党・ミライ会議・生活者ネットワーク・無所属の会": 20,
    "都議会公明党": 19,
    "日本共産党東京都議会議員団": 14,
    "国民民主党東京都議団": 9,
    "東京都議会参政党": 3,
    "地域政党 自由を守る会": 2,
    "無所属（東京・品川からやさしい未来を）": 1,
    "無所属（新時代の八王子）": 1,
    "無所属（グリーンな東京）": 1,
}

EXPENSE_FACTIONS = {
    "都民ファーストの会東京都議団",
    "東京都議会自由民主党",
    "東京都議会立憲民主党・ミライ会議・生活者ネットワーク・無所属の会",
    "都議会公明党",
    "日本共産党東京都議会議員団",
    "国民民主党東京都議団",
    "東京都議会参政党",
    "地域政党 自由を守る会",
    "やちよの会",
    "東京・品川からやさしい未来を",
    "新時代の八王子",
    "グリーンな東京",
    "ミライ会議",
    "東京維新の会",
    "都議会生活者ネットワーク",
    "東京を元気にする会",
    "八王子・民主の会",
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_tokyo_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 18
    assert {r["municipality_key"] for r in records} == {"tokyo-prefecture"}
    assert len(source_ids()) == 18
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "political_activity_expenses",
        "proposals",
    } <= categories
    assert all(r["url"].startswith("https://") for r in records)


def test_assembly_record_matches_official_pages():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-130001"
    assert record["name"] == "東京都議会"
    # The term end (2029-07-22) is printed in the Tokyo Metropolitan
    # Election Administration Commission list; the start is the day
    # after the previous term expired (2025-07-22).
    assert record["term_start"] == "2025-07-23"
    assert record["term_end"] == "2029-07-22"
    assert record["seat_count"] == 127
    # Faction composition as of 2026-11-04: 124 sitting members,
    # three vacancies against the statutory 127 seats.
    sizes = {f["name"]: f["member_count"] for f in record["factions"]}
    assert sizes == CURRENT_FACTIONS
    assert sum(sizes.values()) == 124
    assert len(record["committees"]) == 13


def test_session_is_first_regular_session_of_2026():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年第1回定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-02-18"
    assert session["end_date"] == "2026-03-27"


def test_proposals_cover_the_whole_session():
    proposals = load("proposals.json")
    assert len(proposals) == 235
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {
        "executive": 131,
        "member": 10,
        "resident_petition": 94,
    }
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 33,
        "ordinance": 67,
        "other": 31,
        "personnel": 6,
        "resolution": 4,
        "petition": 94,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 190, "rejected": 45}
    # Decision days, each cross-checked against the plenary minutes:
    # five personnel consents on 2026-02-27 (minutes no. 4, added
    # agenda), 27 bills and two consultations on 2026-03-05 (minutes
    # no. 5 agenda), everything else on the closing day 2026-03-27
    # (minutes no. 6 agenda and the petition status page).
    decided = {}
    for proposal in proposals:
        decided[proposal["decided_at"]] = (
            decided.get(proposal["decided_at"], 0) + 1
        )
    assert decided == {
        "2026-02-27": 5,
        "2026-03-05": 29,
        "2026-03-27": 201,
    }
    # The 122 numbered governor bills are all present, all submitted
    # on the opening day and all approved as proposed.
    numbered = {
        p["proposal_number"]: p
        for p in proposals
        if p["proposal_number"].startswith("第")
        and p["proposal_number"].endswith("号議案")
    }
    assert len(numbered) == 122
    assert all(
        p["submitted_at"] == "2026-02-18" for p in numbered.values()
    )
    assert all(p["outcome"] == "approved" for p in numbered.values())
    mid = {
        n
        for n, p in numbered.items()
        if p["decided_at"] == "2026-03-05"
    }
    assert mid == (
        {"第36号議案", "第50号議案", "第114号議案"}
        | {f"第{i}号議案" for i in range(89, 108)}
        | {f"第{i}号議案" for i in range(117, 122)}
    )
    # The FY2026 general-account budget (bill 1) links to the three
    # stage-1 fiscal records.
    bill1 = numbered["第1号議案"]
    assert bill1["kind"] == "budget"
    assert bill1["decided_at"] == "2026-03-27"
    assert bill1["related_fiscal_record_ids"] == [
        "jp-local-130001-fiscal-2026-total-revenue",
        "jp-local-130001-fiscal-2026-local-tax",
        "jp-local-130001-fiscal-2026-total-expenditure",
    ]
    # Member bills: six ordinances rejected, four resolutions adopted.
    member = [p for p in proposals if p["submitted_by"] == "member"]
    assert len(member) == 10
    assert all(p["submitted_at"] is None for p in member)
    assert all(p["decided_at"] == "2026-03-27" for p in member)
    rejected_member = {
        p["proposal_number"] for p in member if p["outcome"] == "rejected"
    }
    assert rejected_member == {
        f"議員提出議案第{i}号" for i in range(1, 7)
    }
    # Petitions and petitions-by-residents decided in this session
    # are the batch referred in the 4th regular session of 2025:
    # 31 petitions (28 adopted) and 63 chinjō (27 adopted).
    petitions = [p for p in proposals if p["kind"] == "petition"]
    assert len(petitions) == 94
    seigan = [
        p for p in petitions if p["proposal_number"].startswith("請願")
    ]
    chinjo = [
        p for p in petitions if p["proposal_number"].startswith("陳情")
    ]
    assert len(seigan) == 31
    assert len(chinjo) == 63
    assert sum(1 for p in seigan if p["outcome"] == "approved") == 28
    assert sum(1 for p in chinjo if p["outcome"] == "approved") == 27
    assert {
        p["proposal_number"]
        for p in seigan
        if p["outcome"] == "rejected"
    } == {"請願7第38号", "請願7第40号", "請願7第45号"}
    assert all(p["submitted_at"] is None for p in petitions)
    assert all(p["decided_at"] == "2026-03-27" for p in petitions)
    # No FY2025 settlement proposal belongs to this session: the two
    # settlement certifications were submitted to the 3rd regular
    # session and remained under continued review there (recorded
    # as an open question, not registered here).
    assert all(p["kind"] != "settlement" for p in proposals)


def test_votes_are_not_published_gap_records():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 235
    assert {v["proposal_id"] for v in votes} == set(proposals)
    for vote in votes:
        # The Tokyo Metropolitan Assembly publishes neither member
        # level nor faction level votes: plenary votes are taken by
        # standing or by no-objection confirmation, and only the
        # outcome per item is published. Per the verification
        # criteria the gap itself is registered, nothing is
        # reconstructed, and the method stays unknown.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
    # No faction votes exist to register.
    assert load("faction_votes.json") == []


def test_expenses_cover_the_seventeen_fy2025_factions():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 17
    assert {e["fiscal_year"] for e in expenses} == {2025}
    assert all(e["recipient_type"] == "faction" for e in expenses)
    # FY2025 spans the June 2025 election: the 17 recipients include
    # factions formed on 2025-07-23 and factions dissolved on
    # 2025-07-22 or earlier, exactly as printed in the official
    # summary table (2026-11-27 corrected edition).
    assert {e["recipient_name"] for e in expenses} == EXPENSE_FACTIONS
    # Totals reconcile with the printed total column.
    assert sum(e["granted_yen"] for e in expenses) == 752_500_000
    assert sum(e["spent_yen"] for e in expenses) == 665_264_398
    assert sum(e["returned_yen"] for e in expenses) == 87_235_602
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Receipt copies are published on the dedicated website.
        assert expense["receipt_access"] == "online"
        assert expense["returned_yen"] == (
            expense["granted_yen"] - expense["spent_yen"]
        )
        # The fourteen official categories sum to the printed total.
        assert len(expense["breakdown"]) == 14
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
        "published"
    )
    assert "収録していない" in items["inspection_trip_reports"]["note"]


def test_disclosure_profile_notes():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["item"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    # The Fukuoka-style explicit-gap registration: neither faction
    # nor member votes are published by this assembly.
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["faction_votes"]["granularity"] == "faction"
    assert items["member_votes"]["availability"] == "not_published"
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "published"
    )
    assert "公表されていない" in items["member_votes"]["note"]
    assert "不採択" in items["petition_results"]["note"]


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
    # Follow-ups: the FY2025 settlement certifications under
    # continued review in the 3rd regular session, and the
    # published-but-unregistered committee inspection reports.
    assert len(assembly_packet["open_questions"]) == 2
    session_packet = next(
        p for p in assembly_packets if p["subject_id"] == SESSION_ID
    )
    assert len(session_packet["open_questions"]) == 1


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
