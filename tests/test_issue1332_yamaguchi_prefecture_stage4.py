"""Issue #1332: Yamaguchi Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "yamaguchi-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "yamaguchi_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-350001-assembly-2023"
SESSION_MAR = "jp-local-350001-assembly-2023-session-2026-03"
SESSION_SEP = "jp-local-350001-assembly-2023-session-2026-09"
# Faction composition on the official roster as of 2026-08-23 (45 members,
# 2 vacancies). In March 2026 the assembly had 47 members in 12 factions.
CURRENT_FACTIONS = {
    "自由民主党": 27,
    "公明党": 5,
    "やまぐち県政会": 4,
    "日本共産党": 2,
    "社民党・市民連合": 1,
    "新政クラブ": 1,
    "草の根": 1,
    "県民の誇りを育む会": 1,
    "すずらんの会": 1,
    "未来創政の会": 1,
    "無所属の会": 1,
}
MARCH_COUNTS = dict(CURRENT_FACTIONS)
MARCH_COUNTS["日本共産党"] = 3
MARCH_COUNTS["自由民主党新生会"] = 1


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def proposals():
    return load("proposals.json")


def votes_by_proposal():
    return {v["proposal_id"]: v for v in load("votes.json")}


def test_catalog_is_yamaguchi_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 27
    assert {r["municipality_key"] for r in records} == {
        "yamaguchi-prefecture"
    }
    assert len(source_ids()) == 27


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-350001"
    assert record["name"] == "山口県議会"
    # The seat reduction to 45 was enacted on 2026-07-03 but applies only
    # from the next general election, so the current term keeps 47 seats.
    assert record["seat_count"] == 47
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == CURRENT_FACTIONS
    assert sum(factions.values()) == 45
    assert len(record["committees"]) == 8
    assert "決算特別委員会" in record["committees"]
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert len(sessions) == 2
    mar = sessions[SESSION_MAR]
    assert mar["name"] == "令和8年3月定例会"
    assert mar["start_date"] == "2026-03-02"
    assert mar["end_date"] == "2026-03-19"
    sep = sessions[SESSION_SEP]
    assert sep["name"] == "令和8年9月定例会"
    assert sep["start_date"] == "2026-09-07"
    assert sep["end_date"] == "2026-09-30"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 86
    kinds = {}
    for p in items:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 36,
        "ordinance": 21,
        "other": 15,
        "personnel": 2,
        "settlement": 6,
        "resolution": 3,
        "petition": 3,
    }
    outcomes = {}
    for p in items:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 77, "rejected": 3, "pending": 6}
    mar = [p for p in items if p["session_id"] == SESSION_MAR]
    sep = [p for p in items if p["session_id"] == SESSION_SEP]
    assert len(mar) == 66
    assert len(sep) == 20
    assert len({p["id"] for p in items}) == 86


def test_proposal_numbers_cover_official_lists():
    by_session = {}
    for p in proposals():
        by_session.setdefault(p["session_id"], set()).add(
            p["proposal_number"]
        )
    expected_mar = {f"議案第{n}号" for n in range(1, 66)} | {"請願第1号"}
    assert by_session[SESSION_MAR] == expected_mar
    expected_sep = (
        {f"議案第{n}号" for n in range(1, 16)}
        | {f"意見書案第{n}号" for n in range(1, 4)}
        | {"請願第1号", "請願第2号"}
    )
    assert by_session[SESSION_SEP] == expected_sep


def test_march_bill1_links_fy2026_fiscal_records():
    bill1 = next(
        p for p in proposals()
        if p["session_id"] == SESSION_MAR and p["proposal_number"] == "議案第1号"
    )
    assert bill1["title"] == "令和8年度山口県一般会計予算"
    assert bill1["outcome"] == "approved"
    assert bill1["decided_at"] == "2026-03-19"
    assert bill1["related_fiscal_record_ids"] == [
        "jp-local-350001-fiscal-2026-local-tax",
        "jp-local-350001-fiscal-2026-total-expenditure",
        "jp-local-350001-fiscal-2026-total-revenue",
    ]


def test_march_personnel_and_member_bill_dates():
    by_number = {
        p["proposal_number"]: p
        for p in proposals()
        if p["session_id"] == SESSION_MAR
    }
    personnel = by_number["議案第46号"]
    assert personnel["kind"] == "personnel"
    assert personnel["decided_at"] == "2026-03-13"
    member_bill = by_number["議案第65号"]
    assert member_bill["submitted_by"] == "member"
    assert member_bill["submitted_at"] == "2026-03-19"
    assert member_bill["title"] == "山口県議会会議規則の一部を改正する規則"


def test_pending_fy2025_settlements_have_no_votes():
    votes = votes_by_proposal()
    pending = [
        p for p in proposals() if p["outcome"] == "pending"
    ]
    assert len(pending) == 6
    for p in pending:
        assert p["kind"] == "settlement"
        assert p["session_id"] == SESSION_SEP
        assert p["decided_at"] is None
        # Still under continued review by the settlement special
        # committee, so no vote record is attached.
        assert p["id"] not in votes
    numbers = {p["proposal_number"] for p in pending}
    assert numbers == {f"議案第{n}号" for n in range(9, 15)}


def test_votes_are_faction_level_only():
    votes = load("votes.json")
    assert len(votes) == 80
    for v in votes:
        # Member-level votes are not published and must not be restored.
        assert v["member_vote_availability"] == "not_published"
        assert v["member_votes"] == []
        assert v["totals"] is None
        # Plenary minutes are held in the external search system and the
        # cross-check is still open, so the method stays unknown (#706).
        assert v["method"] == "unknown"
        assert set(v["sources"]) <= source_ids()
    decided = {p["id"] for p in proposals() if p["outcome"] != "pending"}
    assert {v["proposal_id"] for v in votes} == decided


def test_faction_votes_counts_and_membership():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 946
    votes = {v["id"]: v for v in load("votes.json")}
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
        # The official table gives faction positions only; head counts of
        # for/against inside a faction are not published.
        assert fv["for_count"] is None
        assert fv["against_count"] is None
        assert fv["position"] in ("for", "against")
        assert set(fv["sources"]) <= source_ids()
    assert len(by_vote) == 80
    for vote_id, rows in by_vote.items():
        proposal = next(
            p for p in proposals() if p["id"] == votes[vote_id]["proposal_id"]
        )
        expected = (
            MARCH_COUNTS
            if proposal["session_id"] == SESSION_MAR
            else CURRENT_FACTIONS
        )
        got = {r["faction_name"]: r["member_count"] for r in rows}
        assert got == expected, vote_id
        assert sum(got.values()) == sum(expected.values())
        positions = {r["faction_name"]: r["position"] for r in rows}
        if proposal["outcome"] == "approved":
            assert "for" in positions.values()
        else:
            assert (
                list(positions.values()).count("against")
                > list(positions.values()).count("for")
            )


def test_march_bill1_faction_split():
    votes = votes_by_proposal()
    bill1 = next(
        p for p in proposals()
        if p["session_id"] == SESSION_MAR and p["proposal_number"] == "議案第1号"
    )
    rows = [
        fv for fv in load("faction_votes.json")
        if fv["vote_id"] == votes[bill1["id"]]["id"]
    ]
    against = {r["faction_name"] for r in rows if r["position"] == "against"}
    assert against == {"日本共産党", "社民党・市民連合"}


def test_expenses_reconcile_with_official_summary():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 46
    total_granted = sum(e["granted_yen"] for e in expenses)
    total_spent = sum(e["spent_yen"] for e in expenses)
    total_returned = sum(e["returned_yen"] for e in expenses)
    assert total_granted == 192_500_000
    assert total_spent == 170_463_260
    assert total_returned == 22_036_740
    assert total_granted - total_spent == total_returned
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert e["recipient_type"] == "member"
        assert e["report_status"] == "published"
        assert e["receipt_access"] == "online"
        assert e["granted_yen"] - e["spent_yen"] == e["returned_yen"]
        assert set(e["sources"]) <= source_ids()
    partial = [e for e in expenses if e["granted_yen"] != 4_200_000]
    assert len(partial) == 1
    assert partial[0]["recipient_name"] == "有近眞知子"
    assert partial[0]["granted_yen"] == 3_500_000
    names = {e["recipient_name"] for e in expenses}
    # 井原寿加子 declined the grant, so no row exists for her.
    assert "井原寿加子" not in names


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {i["item"]: i["availability"] for i in profiles[0]["items"]}
    assert items["faction_votes"] == "published"
    assert items["member_votes"] == "not_published"
    assert items["political_activity_expense_reports"] == "published"
    assert items["political_activity_expense_receipts"] == "published"


def test_evidence_packets():
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    packet = assembly_packets[0]
    assert packet["subject_id"] == ASSEMBLY_ID
    fields = {c["field"] for c in packet["claims"]}
    assert "seat_reduction" in fields
    assert "pending_settlements" in fields
    assert packet["open_questions"]
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 80
    assert {p["subject_id"] for p in vote_packets} == {
        v["proposal_id"] for v in load("votes.json")
    }
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 46
    assert load("inspection_trips.json") == []
    assert load("inspection_evidence_packets.json") == []
