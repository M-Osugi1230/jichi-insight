"""Issue #1186: Tochigi Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "tochigi-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "tochigi_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-090000-assembly-2023"
SESSION_ID = "jp-local-090000-assembly-2023-session-2026-09"
JIMIN = "とちぎ自民党議員会"
MINSHU = "民主市民クラブ"
KOMEI = "公明党栃木県議会議員会"
KENMIN = "県民クラブ"
YUME = "夢と希望あふれる栃木を創る会"
ISHIN = "日本維新の会"
KYOSAN = "日本共産党栃木県議団"
FACTIONS = {JIMIN, MINSHU, KOMEI, KENMIN, YUME, ISHIN, KYOSAN}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_tochigi_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 28
    assert {r["municipality_key"] for r in records} == {
        "tochigi-prefecture"
    }
    assert len(source_ids()) == 28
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
    assert record["municipality_id"] == "jp-local-090000"
    assert record["name"] == "栃木県議会"
    # The term end (2027-04-29) is printed on the official faction
    # roster; the start is the day after the previous term expired.
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 50, current membership 45 (five vacancies)
    # as of the 2026-04-20 roster.
    assert record["seat_count"] == 50
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [29, 5, 3, 3, 3, 1, 1]
    assert sum(sizes) == 45
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert len(record["committees"]) == 9


def test_session_is_415th_regular_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年度栃木県議会第415回通常会議"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-17"
    assert session["end_date"] == "2026-10-13"


def test_proposals_cover_all_kinds_and_outcomes():
    proposals = load("proposals.json")
    assert len(proposals) == 40
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {
        "executive": 29,
        "member": 7,
        "resident_petition": 4,
    }
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 2,
        "ordinance": 7,
        "other": 16,
        "settlement": 7,
        "resolution": 4,
        "petition": 4,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 37, "rejected": 2, "pending": 1}
    # The seven FY2025 settlement bills were referred to the
    # settlement special committee in the 415th session and were
    # certified on 2026-11-30 in the 416th session, per the official
    # results list: they are registered as approved with that date,
    # not left pending and not backdated into the 415th session.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 7
    assert all(p["outcome"] == "approved" for p in settlements)
    assert all(p["decided_at"] == "2026-11-30" for p in settlements)
    # The five surplus-disposal bills (18-22) were also decided on
    # 2026-11-30 in the following session.
    surplus = [
        p
        for p in proposals
        if p["proposal_number"] in {
            "第18号議案", "第19号議案", "第20号議案",
            "第21号議案", "第22号議案",
        }
    ]
    assert len(surplus) == 5
    assert all(p["decided_at"] == "2026-11-30" for p in surplus)
    # Petitions: no. 31 continues (pending, undecided), no. 33 was
    # adopted, nos. 34 and 35 were not adopted. Petition no. 32 was
    # decided in the 414th session and is not part of this session.
    petitions = [p for p in proposals if p["kind"] == "petition"]
    assert len(petitions) == 4
    by_number = {p["proposal_number"]: p for p in petitions}
    assert by_number["陳情第31号"]["outcome"] == "pending"
    assert by_number["陳情第31号"]["decided_at"] is None
    assert by_number["陳情第33号"]["outcome"] == "approved"
    assert by_number["陳情第34号"]["outcome"] == "rejected"
    assert by_number["陳情第35号"]["outcome"] == "rejected"
    # Reports (報告) are not decision items and are not registered.
    assert all(
        not p["proposal_number"].startswith("報告") for p in proposals
    )
    # Bill 14's route name follows the bill book (家富町堀込線);
    # the results list prints 堀米線 (recorded in the evidence).
    bill14 = next(
        p for p in proposals if p["proposal_number"] == "第14号議案"
    )
    assert "家富町堀込線" in bill14["title"]


def test_votes_match_published_faction_tables():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 28
    # Votes exist exactly for the items covered by the published
    # faction-position tables of the 415th session: governor bills
    # 1-17, the seven member bills, and the four petitions
    # (including the continued petition no. 31). The twelve items
    # decided on 2026-11-30 in the 416th session have no vote
    # records because that session's tables are not yet published.
    voted_numbers = {
        proposals[v["proposal_id"]]["proposal_number"] for v in votes
    }
    assert voted_numbers == (
        {f"第{i}号議案" for i in range(1, 18)}
        | {f"議第{i}号" for i in range(8, 15)}
        | {"陳情第31号", "陳情第33号", "陳情第34号", "陳情第35号"}
    )
    dates = [v["vote_date"] for v in votes]
    assert dates.count("2026-09-17") == 2
    assert dates.count("2026-10-13") == 26
    for vote in votes:
        # Member-level votes are not published, so only the faction
        # marks are registered. The 415th session minutes are not
        # yet in the minutes system, so the nature of the tables
        # cannot be cross-checked and the method stays unknown.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["outcome"] == proposals[vote["proposal_id"]][
            "outcome"
        ]


def test_faction_votes_follow_the_published_marks():
    faction_votes = load("faction_votes.json")
    votes = load("votes.json")
    assert len(faction_votes) == 28 * 7
    assert {fv["vote_id"] for fv in faction_votes} == {
        v["id"] for v in votes
    }
    assert {fv["faction_name"] for fv in faction_votes} == FACTIONS
    # 188 in-favour marks and 8 against marks, exactly as printed
    # (no abstention marks appear in the 415th session tables).
    positions = [fv["position"] for fv in faction_votes]
    assert positions.count("for") == 188
    assert positions.count("against") == 8
    # Head-counts per faction are not published in the tables.
    assert all(fv["for_count"] is None for fv in faction_votes)
    assert all(fv["against_count"] is None for fv in faction_votes)
    assert all(fv["member_count"] is None for fv in faction_votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    vote_proposal = {v["id"]: v["proposal_id"] for v in votes}

    def marks(proposal_number):
        return {
            fv["faction_name"]: fv["position"]
            for fv in faction_votes
            if proposals[vote_proposal[fv["vote_id"]]][
                "proposal_number"
            ]
            == proposal_number
        }

    # Governor bill 1: only the Communist column is against.
    m = marks("第1号議案")
    assert m[KYOSAN] == "against"
    assert sum(1 for v in m.values() if v == "for") == 6
    # Personnel bills on the opening day: all seven factions for.
    for number in ("第10号議案", "第11号議案"):
        assert set(marks(number).values()) == {"for"}
    # Member bill 11 (agriculture opinion): only Communists against.
    m = marks("議第11号")
    assert m[KYOSAN] == "against"
    assert sum(1 for v in m.values() if v == "for") == 6
    # Petition marks follow the tables' own legend: agreement with
    # the committee result. No. 34 was not adopted; the LDP, Yume
    # and Ishin columns agreed with the committee result while the
    # other four factions disagreed.
    m34 = marks("陳情第34号")
    assert m34[JIMIN] == "for"
    assert m34[YUME] == "for"
    assert m34[ISHIN] == "for"
    assert m34[MINSHU] == "against"
    assert m34[KOMEI] == "against"
    assert m34[KENMIN] == "against"
    assert m34[KYOSAN] == "against"
    # No. 35: only the Communist column disagreed with the
    # committee result (not adopted). No. 31 continued: only the
    # Communist column disagreed with continuation.
    m35 = marks("陳情第35号")
    assert m35[KYOSAN] == "against"
    assert sum(1 for v in m35.values() if v == "for") == 6
    m31 = marks("陳情第31号")
    assert m31[KYOSAN] == "against"
    assert sum(1 for v in m31.values() if v == "for") == 6
    # No. 33 was adopted with all factions in agreement.
    assert set(marks("陳情第33号").values()) == {"for"}


def test_expenses_cover_the_eight_fy2025_factions():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 8
    assert {e["fiscal_year"] for e in expenses} == {2025}
    assert all(e["recipient_type"] == "faction" for e in expenses)
    # Eight factions received funds in FY2025, including えがおの会,
    # which no longer appears in the April 2026 roster.
    assert {e["recipient_name"] for e in expenses} == FACTIONS | {
        "えがおの会"
    }
    # Totals reconcile with the official summary page.
    assert sum(e["granted_yen"] for e in expenses) == 174_600_000
    assert sum(e["spent_yen"] for e in expenses) == 141_825_545
    assert sum(e["returned_yen"] for e in expenses) == 32_774_455
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Receipt copies are viewable only in the assembly library
        # room; they are not published on the web.
        assert expense["receipt_access"] == "in_person_only"
        assert expense["returned_yen"] == (
            expense["granted_yen"] - expense["spent_yen"]
        )
        # The nine official categories sum to the printed total.
        assert len(expense["breakdown"]) == 9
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
    assert items["faction_votes"]["availability"] == "published"
    assert items["faction_votes"]["granularity"] == "faction"
    assert items["member_votes"]["availability"] == "not_published"
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "restricted"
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
    # Follow-ups: the invisible white-text note in the 2026-10-13
    # faction table, and inspection-trip report publication.
    assert len(assembly_packet["open_questions"]) == 2
    # Every cross-session item carries the follow-up to add its
    # faction votes once the 416th session tables are published.
    cross = [
        p
        for p in pv
        if p["subject_type"] == "proposal"
        and any("第416回" in q for q in p["open_questions"])
    ]
    assert len(cross) == 12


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
