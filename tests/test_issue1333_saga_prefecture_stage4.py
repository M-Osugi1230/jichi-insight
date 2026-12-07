"""Issue #1333: Saga Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "saga-prefecture" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "saga_prefecture_assembly_sources.json"
ASSEMBLY_ID = "jp-local-410000-assembly-2023"
SESSION_FEB = "jp-local-410000-assembly-2023-session-2026-02"
SESSION_NOV = "jp-local-410000-assembly-2023-session-2026-11"
FACTIONS = {
    "自由民主党": 17,
    "自由民主党ネクストさが": 11,
    "県民ネットワーク": 6,
    "公明党": 2,
    "日本共産党": 1,
}
CHAIR = "宮原真一"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def proposals():
    return load("proposals.json")


def votes_by_proposal():
    return {v["proposal_id"]: v for v in load("votes.json")}


def test_catalog_is_saga_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 18
    assert {r["municipality_key"] for r in records} == {"saga-prefecture"}
    assert len(source_ids()) == 18


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-410000"
    assert record["name"] == "佐賀県議会"
    assert record["seat_count"] == 37
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == FACTIONS
    assert sum(factions.values()) == 37
    assert len(record["committees"]) == 9
    assert "決算特別委員会" in record["committees"]
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert len(sessions) == 2
    feb = sessions[SESSION_FEB]
    assert feb["name"] == "令和8年2月定例会"
    assert feb["start_date"] == "2026-02-13"
    assert feb["end_date"] == "2026-03-16"
    nov = sessions[SESSION_NOV]
    assert nov["name"] == "令和8年11月定例会"
    assert nov["start_date"] == "2026-11-05"
    assert nov["end_date"] == "2026-11-26"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 106
    kinds = {}
    for p in items:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 41,
        "ordinance": 31,
        "other": 23,
        "resolution": 6,
        "personnel": 2,
        "settlement": 2,
        "amendment": 1,
    }
    outcomes = {}
    for p in items:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 105, "rejected": 1}
    feb = [p for p in items if p["session_id"] == SESSION_FEB]
    nov = [p for p in items if p["session_id"] == SESSION_NOV]
    assert len(feb) == 78
    assert len(nov) == 28


def test_proposal_numbers_cover_official_lists():
    by_session = {}
    for p in proposals():
        by_session.setdefault(p["session_id"], set()).add(
            p["proposal_number"]
        )
    expected_feb = (
        {f"甲第{n}号議案" for n in range(1, 36)}
        | {f"乙第{n}号議案" for n in range(1, 39)}
        | {"議第1号議案"}
        | {f"意第{n}号意見書案" for n in range(1, 5)}
    )
    assert by_session[SESSION_FEB] == expected_feb
    expected_nov = (
        {f"甲第{n}号議案" for n in range(46, 53)}
        | {f"乙第{n}号議案" for n in range(59, 76)}
        | {"議第4号議案", "議第5号議案"}
        | {"意第12号意見書案", "意第13号意見書案"}
    )
    assert by_session[SESSION_NOV] == expected_nov


def test_general_account_budget_link():
    by_number = {p["proposal_number"]: p for p in proposals()}
    budget = by_number["甲第1号議案"]
    assert budget["kind"] == "budget"
    assert sorted(budget["related_fiscal_record_ids"]) == sorted([
        "jp-local-410000-fiscal-2026-total-revenue",
        "jp-local-410000-fiscal-2026-total-expenditure",
        "jp-local-410000-fiscal-2026-local-tax",
    ])
    assert budget["submitted_at"] == "2026-02-13"
    assert budget["decided_at"] == "2026-03-16"
    vote = votes_by_proposal()[budget["id"]]
    assert vote["totals"] == {
        "absent": 0, "abstained": 0, "against": 1, "for": 35,
    }


def test_fy2025_settlements_certified_in_november():
    by_number = {p["proposal_number"]: p for p in proposals()}
    vbp = votes_by_proposal()
    # The FY2025 settlements were submitted at the September session,
    # referred to the settlement special committee on 2026-09-10 and
    # reviewed during the recess; the plenary certified both on
    # 2026-11-26 (printed word: 認定), so they are not pending.
    for number, against in (("乙第59号議案", 1), ("乙第60号議案", 0)):
        p = by_number[number]
        assert p["kind"] == "settlement"
        assert p["session_id"] == SESSION_NOV
        assert p["submitted_at"] == "2026-09-08"
        assert p["decided_at"] == "2026-11-26"
        assert p["outcome"] == "approved"
        assert vbp[p["id"]]["totals"] == {
            "absent": 0, "abstained": 0,
            "against": against, "for": 36 - against,
        }
    assert not [p for p in proposals() if p["outcome"] == "pending"]


def test_rejected_opinion_paper():
    by_number = {p["proposal_number"]: p for p in proposals()}
    rejected = [p for p in proposals() if p["outcome"] == "rejected"]
    assert [p["proposal_number"] for p in rejected] == ["意第13号意見書案"]
    vote = votes_by_proposal()[by_number["意第13号意見書案"]["id"]]
    assert vote["totals"] == {
        "absent": 0, "abstained": 0, "against": 27, "for": 9,
    }


def test_votes_reconcile_with_member_marks():
    items = load("votes.json")
    assert len(items) == 106
    for v in items:
        # Standing votes were collated against the official flash
        # minutes of the plenary (the chair asks members in favour to
        # stand), so every method is standing.
        assert v["method"] == "standing"
        assert v["member_vote_availability"] == "published"
        # The chair does not vote; every vote lists the other 36
        # members.
        assert len(v["member_votes"]) == 36
        names = {mv["member_name"] for mv in v["member_votes"]}
        assert CHAIR not in names
        # The vote tables print 猪村理恵子, but the official roster
        # form 猪村利恵子 is registered.
        assert "猪村利恵子" in names
        assert "猪村理恵子" not in names
        tally = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for mv in v["member_votes"]:
            tally[mv["position"]] += 1
        assert tally == v["totals"]
        assert v["outcome"] == votes_by_proposal()[
            v["proposal_id"]
        ]["outcome"]
    vbp = votes_by_proposal()
    assert set(vbp) == {p["id"] for p in proposals()}


def test_faction_votes_aggregate_from_member_votes():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 106 * 5
    votes = {v["id"]: v for v in load("votes.json")}
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], {})[fv["faction_name"]] = fv
    for vote_id, per_faction in by_vote.items():
        vote = votes[vote_id]
        assert set(per_faction) == set(FACTIONS)
        # Membership includes the chair (LDP, 17).
        assert sum(fv["member_count"] for fv in per_faction.values()) == 37
        assert per_faction["自由民主党"]["member_count"] == 17
        total_for = sum(fv["for_count"] for fv in per_faction.values())
        total_against = sum(
            fv["against_count"] for fv in per_faction.values()
        )
        assert total_for == vote["totals"]["for"]
        assert total_against == vote["totals"]["against"]
        for fv in per_faction.values():
            if fv["for_count"] > 0 and fv["against_count"] > 0:
                assert fv["position"] == "split"
            elif fv["against_count"] == 0 and fv["for_count"] > 0:
                assert fv["position"] == "for"
            elif fv["for_count"] == 0 and fv["against_count"] > 0:
                assert fv["position"] == "against"
            assert fv["member_count"] >= (
                fv["for_count"] + fv["against_count"]
            )


def test_expenses_reconcile():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 5
    # Saga publishes the reports per faction only (the grant is
    # JPY 300,000 per month per member, paid to the faction).
    assert {e["recipient_type"] for e in expenses} == {"faction"}
    assert {e["recipient_name"] for e in expenses} == {
        "自由民主党佐賀県議会議員団",
        "自由民主党ネクストさが佐賀県議会議員団",
        "県民ネットワーク",
        "公明党",
        "日本共産党",
    }
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert e["receipt_access"] == "in_person_only"
        assert (
            sum(b["amount_yen"] for b in e["breakdown"]) == e["spent_yen"]
        )
        assert e["granted_yen"] - e["spent_yen"] == e["returned_yen"]
        assert set(e["sources"]) <= source_ids()
    assert sum(e["granted_yen"] for e in expenses) == 133_200_000
    assert sum(e["spent_yen"] for e in expenses) == 110_534_650
    assert sum(e["returned_yen"] for e in expenses) == 22_665_350
    by_name = {e["recipient_name"]: e for e in expenses}
    assert by_name["自由民主党佐賀県議会議員団"]["granted_yen"] == 61_200_000
    assert by_name["日本共産党"]["granted_yen"] == 3_600_000


def test_no_inspection_trips_published():
    assert load("inspection_trips.json") == []
    assert load("inspection_evidence_packets.json") == []


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["political_activity_expense_reports"][
        "granularity"
    ] == "faction"
    assert items["political_activity_expense_receipts"][
        "availability"
    ] == "restricted"
    assert items["inspection_trip_reports"][
        "availability"
    ] == "published"


def test_evidence_packets_cover_all_records():
    assembly_packets = load("assembly_evidence_packets.json")
    assert {p["subject_id"] for p in assembly_packets} == {ASSEMBLY_ID}
    pv_packets = load("proposal_vote_evidence_packets.json")
    subjects = {p["subject_id"] for p in pv_packets}
    assert {p["id"] for p in proposals()} <= subjects
    assert {v["id"] for v in load("votes.json")} <= subjects
    expense_packets = load("expense_evidence_packets.json")
    assert {p["subject_id"] for p in expense_packets} == {
        e["id"] for e in load("political_activity_expenses.json")
    }
    for packet in assembly_packets + pv_packets + expense_packets:
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= source_ids()
            assert claim["source_ids"]


def test_all_sources_resolve_to_catalog():
    ids = source_ids()
    for name in (
        "assembly_records.json",
        "sessions.json",
        "proposals.json",
        "votes.json",
        "faction_votes.json",
        "political_activity_expenses.json",
        "disclosure_profiles.json",
    ):
        for record in load(name):
            assert set(record["sources"]) <= ids, (name, record["id"])
