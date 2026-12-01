"""Issue #1208: Gunma Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "gunma-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "gunma_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-100005-assembly-2023"
SESSION_ID = "jp-local-100005-assembly-2023-session-2026-09"
JIMIN = "自由民主党"
TSURUMAU = "つる舞う"
LIBERAL = "リベラル群馬"
KOMEI = "公明党"
KYOSAN = "日本共産党"
MUSHOZOKU = "無所属の会"
SEKISHINKAI = "赤榛会"
SHINSHIN = "真心"
FACTIONS = {
    JIMIN, TSURUMAU, LIBERAL, KOMEI, KYOSAN, MUSHOZOKU, SEKISHINKAI,
    SHINSHIN,
}
CHAIR = "金井康夫"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_gunma_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 23
    assert {r["municipality_key"] for r in records} == {
        "gunma-prefecture"
    }
    assert len(source_ids()) == 23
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
    assert record["municipality_id"] == "jp-local-100005"
    assert record["name"] == "群馬県議会"
    # Term as printed on the official roster (2026-09-15).
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 50, current membership 46 (four vacancies).
    assert record["seat_count"] == 50
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [30, 4, 4, 3, 2, 1, 1, 1]
    assert sum(sizes) == 46
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert len(record["committees"]) == 11


def test_session_is_r8_third_session_first_half():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    # The 3rd session of Reiwa 8 runs 2026-09-15 to 2026-12-11 in
    # two halves; the registered unit is the first half, which is
    # also the assembly's own unit for publishing vote results.
    assert session["name"] == "令和8年第3回前期定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-15"
    assert session["end_date"] == "2026-10-27"


def test_proposals_cover_all_37_items():
    proposals = load("proposals.json")
    assert len(proposals) == 37
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {"executive": 33, "committee": 4}
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 2,
        "ordinance": 1,
        "other": 9,
        "personnel": 2,
        "settlement": 19,
        "resolution": 4,
    }
    # Every item was decided in the first half; no settlement is
    # left pending because all FY2025 accounts were certified on
    # 2026-10-27.
    assert {p["outcome"] for p in proposals} == {"approved"}
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 19
    # The settlements carry no bill numbers: they were submitted as
    # three umbrella bills and decided per account, so the number
    # follows the Chiba precedent.
    assert {p["proposal_number"] for p in settlements} == {"決算認定"}
    assert all(p["submitted_at"] == "2026-10-08" for p in settlements)
    assert all(p["decided_at"] == "2026-10-27" for p in settlements)
    # No petitions are registered: the petition review results for
    # this session are not yet published (see disclosure profile).
    assert all(p["kind"] != "petition" for p in proposals)


def test_votes_register_member_positions_as_printed():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 37
    dates = [v["vote_date"] for v in votes]
    assert dates.count("2026-09-18") == 1
    assert dates.count("2026-09-28") == 1
    assert dates.count("2026-10-08") == 13
    assert dates.count("2026-10-27") == 22
    for vote in votes:
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "published"
        assert vote["outcome"] == proposals[vote["proposal_id"]][
            "outcome"
        ]
        # 45 voting members: the chair is printed as 「議」 and does
        # not vote, so he is excluded from member_votes.
        assert len(vote["member_votes"]) == 45
        assert CHAIR not in {
            m["member_name"] for m in vote["member_votes"]
        }
        totals = vote["totals"]
        counted = sum(
            1
            for m in vote["member_votes"]
            if m["position"] in totals
        )
        assert counted == sum(totals.values())
        for position in ("for", "against", "abstained", "absent"):
            assert totals[position] == sum(
                1
                for m in vote["member_votes"]
                if m["position"] == position
            )
    # The printed totals: 25 unanimous items and 12 items carried
    # 43-2, the two against votes always being the two Communist
    # members.
    pairs = {
        (v["totals"]["for"], v["totals"]["against"]) for v in votes
    }
    assert pairs == {(45, 0), (43, 2), (44, 0)}
    against_members = {
        m["member_name"]
        for v in votes
        for m in v["member_votes"]
        if m["position"] == "against"
    }
    assert against_members == {"酒井宏明", "大沢綾子"}
    assert sum(v["totals"]["against"] for v in votes) == 24
    # Bill 120 (2026-09-28): Hongo Takaaki's cell is printed "-"
    # and he is outside the printed voter count of 44. Whether he
    # was absent or abstained cannot be told from the published
    # table, so the position stays unknown.
    bill120 = next(
        v
        for v in votes
        if proposals[v["proposal_id"]]["proposal_number"] == "第120号"
    )
    assert bill120["totals"] == {
        "for": 44,
        "against": 0,
        "abstained": 0,
        "absent": 0,
    }
    hongo = next(
        m for m in bill120["member_votes"]
        if m["member_name"] == "本郷高明"
    )
    assert hongo["position"] == "unknown"


def test_faction_votes_are_aggregated_from_member_votes():
    faction_votes = load("faction_votes.json")
    votes = load("votes.json")
    assert len(faction_votes) == 37 * 8
    assert {fv["vote_id"] for fv in faction_votes} == {
        v["id"] for v in votes
    }
    assert {fv["faction_name"] for fv in faction_votes} == FACTIONS
    positions = [fv["position"] for fv in faction_votes]
    assert positions.count("for") == 284
    assert positions.count("against") == 12
    assert positions.count("split") == 0
    by_vote = {v["id"]: v for v in votes}
    for fv in faction_votes:
        members = [
            m
            for m in by_vote[fv["vote_id"]]["member_votes"]
        ]
        assert fv["for_count"] + fv["against_count"] <= len(members)
    # The LDP count includes the chair, who does not vote.
    jimin = [fv for fv in faction_votes if fv["faction_name"] == JIMIN]
    assert {fv["member_count"] for fv in jimin} == {30}
    assert {fv["for_count"] for fv in jimin} == {29}
    # On the 12 divided items only the Communists are against.
    divided = [
        fv
        for fv in faction_votes
        if by_vote[fv["vote_id"]]["totals"]["against"] == 2
    ]
    assert len(divided) == 12 * 8
    assert {
        fv["faction_name"] for fv in divided
        if fv["position"] == "against"
    } == {KYOSAN}
    # Bill 120: Liberal Gunma is "for" with 3 of its 4 members
    # voting (one member's position is unknown).
    proposals = {p["id"]: p for p in load("proposals.json")}
    bill120_vote = next(
        v
        for v in votes
        if proposals[v["proposal_id"]]["proposal_number"] == "第120号"
    )
    liberal = next(
        fv
        for fv in faction_votes
        if fv["vote_id"] == bill120_vote["id"]
        and fv["faction_name"] == LIBERAL
    )
    assert liberal["position"] == "for"
    assert liberal["for_count"] == 3
    assert liberal["member_count"] == 4


def test_expenses_cover_the_seven_fy2025_factions():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 7
    assert {e["fiscal_year"] for e in expenses} == {2025}
    assert all(e["recipient_type"] == "faction" for e in expenses)
    # Seven factions received funds in FY2025, including Ishin and
    # Anseikai, which no longer appear in the current roster
    # (Anseikai dissolved on 2025-06-06).
    assert {e["recipient_name"] for e in expenses} == FACTIONS - {
        MUSHOZOKU, SEKISHINKAI, SHINSHIN,
    } | {"群馬維新の会", "安政会"}
    # Totals reconcile with the sum of the official faction pages.
    assert sum(e["granted_yen"] for e in expenses) == 164_100_000
    assert sum(e["spent_yen"] for e in expenses) == 149_221_430
    assert sum(e["returned_yen"] for e in expenses) == 14_878_570
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Receipts are published on the web together with the
        # reports.
        assert expense["receipt_access"] == "online"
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
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "published"
    assert "集計" in items["faction_votes"]["note"]
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "published"
    )
    assert items["petition_results"]["availability"] == (
        "not_published"
    )
    assert "未公表" in items["petition_results"]["note"]
    assert "unknown" in items["member_votes"]["note"]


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
    # Follow-ups: minutes cross-check for the vote method and bill
    # 120's dash, petition registration once published, and
    # inspection-trip reports if they become available.
    assert len(assembly_packet["open_questions"]) == 3
    session_packet = next(
        p for p in assembly_packets if p["subject_id"] == SESSION_ID
    )
    # The second half of the session (2026-11-20 to 2026-12-11) is
    # still in session at registration time and is a follow-up.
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
