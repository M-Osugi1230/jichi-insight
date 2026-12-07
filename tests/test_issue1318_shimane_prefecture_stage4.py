"""Issue #1318: Shimane Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "shimane-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "shimane_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-320005-assembly-2023"
SESSION_FEB = "jp-local-320005-assembly-2023-session-2026-02"
SESSION_SEP = "jp-local-320005-assembly-2023-session-2026-09"
FACTIONS = {
    "自由民主党島根県議会議員連盟": 15,
    "自由民主党ネクスト島根": 10,
    "民主県民クラブ": 5,
    "公明党島根県議団": 2,
    "日本共産党島根県議団": 2,
    "無所属": 1,
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def proposals():
    return load("proposals.json")


def votes_by_proposal():
    return {v["proposal_id"]: v for v in load("votes.json")}


def test_catalog_is_shimane_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 16
    assert {r["municipality_key"] for r in records} == {
        "shimane-prefecture"
    }
    assert len(source_ids()) == 16


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-320005"
    assert record["name"] == "島根県議会"
    assert record["seat_count"] == 37
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == FACTIONS
    assert sum(factions.values()) == 35
    assert len(record["committees"]) == 9
    assert "決算特別委員会" in record["committees"]
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert len(sessions) == 2
    feb = sessions[SESSION_FEB]
    assert feb["name"] == "令和8年2月定例会（第498回）"
    assert feb["start_date"] == "2026-02-12"
    assert feb["end_date"] == "2026-03-12"
    sep = sessions[SESSION_SEP]
    assert sep["name"] == "令和8年9月定例会（第500回）"
    assert sep["start_date"] == "2026-09-09"
    assert sep["end_date"] == "2026-10-09"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 125
    kinds = {}
    for p in items:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 58,
        "ordinance": 36,
        "other": 14,
        "personnel": 4,
        "resolution": 4,
        "petition": 2,
        "settlement": 7,
    }
    outcomes = {}
    for p in items:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 116, "rejected": 2, "pending": 7}
    feb = [p for p in items if p["session_id"] == SESSION_FEB]
    sep = [p for p in items if p["session_id"] == SESSION_SEP]
    assert len(feb) == 82
    assert len(sep) == 43


def test_proposal_numbers_cover_official_lists():
    by_session = {}
    for p in proposals():
        by_session.setdefault(p["session_id"], set()).add(
            p["proposal_number"]
        )
    expected_feb = (
        {f"第{n}号議案" for n in range(1, 77)}
        | {"承認第1号議案", "承認第2号議案"}
        | {"議員提出第1号議案", "議員提出第2号議案", "議員提出第3号議案"}
        | {"請願第28号"}
    )
    assert by_session[SESSION_FEB] == expected_feb
    expected_sep = (
        {f"第{n}号議案" for n in range(93, 125)}
        | {"承認第7号議案"}
        | {f"認定第{n}号議案" for n in range(1, 7)}
        | {"議員提出第7号議案", "議員提出第8号議案", "議員提出第9号議案"}
        | {"請願第31号"}
    )
    assert by_session[SESSION_SEP] == expected_sep


def test_general_account_budget_link():
    by_number = {p["proposal_number"]: p for p in proposals()}
    budget = by_number["第3号議案"]
    assert budget["kind"] == "budget"
    assert sorted(budget["related_fiscal_record_ids"]) == sorted([
        "jp-local-320005-fiscal-2026-total-revenue",
        "jp-local-320005-fiscal-2026-total-expenditure",
        "jp-local-320005-fiscal-2026-local-tax",
    ])
    assert budget["submitted_at"] == "2026-02-12"
    assert budget["decided_at"] == "2026-03-12"
    vote = votes_by_proposal()[budget["id"]]
    assert vote["totals"] == {
        "absent": 1, "abstained": 0, "against": 3, "for": 30,
    }


def test_pending_settlements_not_certified():
    pending = [p for p in proposals() if p["outcome"] == "pending"]
    assert {p["proposal_number"] for p in pending} == {
        "第121号議案",
        "認定第1号議案", "認定第2号議案", "認定第3号議案",
        "認定第4号議案", "認定第5号議案", "認定第6号議案",
    }
    vbp = votes_by_proposal()
    for p in pending:
        # The FY2025 settlements and the electricity-enterprise item
        # were carried over for continued review on 2026-10-09; they
        # are not certified and carry no vote record.
        assert p["kind"] == "settlement"
        assert p["decided_at"] is None
        assert p["id"] not in vbp
    assert len(vbp) == 118


def test_votes_reconcile_with_member_marks():
    items = load("votes.json")
    assert len(items) == 118
    for v in items:
        # The minutes search system could not be reached during
        # verification, so every method stays unknown (Issue #706).
        assert v["method"] == "unknown"
        assert v["member_vote_availability"] == "published"
        # The chair does not vote; every vote lists the other 34
        # members (chair Ikeda Hajime in February, Yamane Seiji in
        # September).
        assert len(v["member_votes"]) == 34
        names = {mv["member_name"] for mv in v["member_votes"]}
        if v["vote_date"] <= "2026-03-12":
            assert "池田一" not in names
            assert "山根成二" in names
        else:
            assert "山根成二" not in names
            assert "池田一" in names
        tally = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for mv in v["member_votes"]:
            tally[mv["position"]] += 1
        assert tally == v["totals"]
    vbp = votes_by_proposal()
    decided = {p["id"] for p in proposals() if p["outcome"] != "pending"}
    assert set(vbp) == decided


def test_petitions_converted_from_committee_report_votes():
    by_number = {p["proposal_number"]: p for p in proposals()}
    vbp = votes_by_proposal()
    # The published marks are positions on the General Affairs
    # Committee's report (both reports recommended rejection), so the
    # registered member positions are converted to positions on the
    # petitions themselves, as in the Shiga precedent.
    pet28 = by_number["請願第28号"]
    assert pet28["outcome"] == "rejected"
    assert pet28["submitted_at"] == "2026-02-24"
    assert vbp[pet28["id"]]["totals"] == {
        "absent": 1, "abstained": 0, "against": 32, "for": 1,
    }
    pet31 = by_number["請願第31号"]
    assert pet31["outcome"] == "rejected"
    assert pet31["submitted_at"] == "2026-09-17"
    assert vbp[pet31["id"]]["totals"] == {
        "absent": 2, "abstained": 0, "against": 31, "for": 1,
    }


def test_faction_votes_aggregate_from_member_votes():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 118 * 6
    votes = {v["id"]: v for v in load("votes.json")}
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], {})[fv["faction_name"]] = fv
    for vote_id, per_faction in by_vote.items():
        vote = votes[vote_id]
        assert set(per_faction) == set(FACTIONS)
        assert sum(fv["member_count"] for fv in per_faction.values()) == 35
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
    assert len(expenses) == 41
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert len(factions) == 6
    assert len(members) == 35
    assert {e["recipient_name"] for e in factions} == {
        "自由民主党島根県議会議員連盟", "自由民主党ネクスト島根",
        "民主県民クラブ", "日本共産党島根県議団", "公明党島根県議団",
        "新成紀",
    }
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert e["receipt_access"] == "online"
        assert sum(b["amount_yen"] for b in e["breakdown"]) == e["spent_yen"]
        if e["recipient_name"] == "大屋俊弘":
            # His report's printed total (2,856,556 yen) is 50,000 yen
            # less than the sum of its printed category amounts
            # (2,906,556 yen, each corroborated by the itemised notes);
            # spent_yen is the category sum and returned_yen is the
            # printed remainder of 383,444 yen.
            assert e["spent_yen"] == 2_906_556
            assert e["returned_yen"] == 383_444
        else:
            assert (
                max(e["granted_yen"] - e["spent_yen"], 0)
                == e["returned_yen"]
            )
        assert set(e["sources"]) <= source_ids()
    assert sum(e["granted_yen"] for e in expenses) == 126_000_000
    assert sum(e["spent_yen"] for e in expenses) == 116_794_825
    assert sum(e["returned_yen"] for e in expenses) == 13_598_056
    by_name = {e["recipient_name"]: e for e in expenses}
    assert by_name["自由民主党島根県議会議員連盟"]["granted_yen"] == 5_400_000
    assert by_name["新成紀"]["granted_yen"] == 360_000
    assert by_name["中村絢"]["granted_yen"] == 3_240_000
    assert by_name["中村絢"]["spent_yen"] == 3_883_770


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
    assert items["political_activity_expense_receipts"][
        "availability"
    ] == "published"
    assert items["inspection_trip_reports"][
        "availability"
    ] == "not_published"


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
