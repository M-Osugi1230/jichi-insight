"""Issue #1303: Nara Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "nara-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "nara_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-290009-assembly-2023"
SESSION_FEB = "jp-local-290009-assembly-2023-session-2026-02"
SESSION_SEP = "jp-local-290009-assembly-2023-session-2026-09"
FEB_FACTIONS = {
    "自由民主党・無所属の会", "日本維新の会", "自由民主党", "公明党",
    "日本共産党", "立憲民主党", "無所属（森山賀文）", "無所属（阪口保）",
}
SEP_FACTIONS = {
    "自由民主党・無所属の会", "日本維新の会", "自由民主党", "公明党",
    "日本共産党", "改新なら", "無所属（森山賀文）",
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


def test_catalog_is_nara_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 19
    assert {r["municipality_key"] for r in records} == {"nara-prefecture"}
    assert len(source_ids()) == 19


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-290009"
    assert record["name"] == "奈良県議会"
    assert record["seat_count"] == 43
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {
        "自由民主党・無所属の会": 15,
        "日本維新の会": 11,
        "自由民主党": 7,
        "公明党": 3,
        "改新なら": 2,
        "無所属（日本共産党）": 1,
        "無所属": 1,
    }
    assert sum(factions.values()) == 40
    assert len(record["committees"]) == 8
    assert "決算審査特別委員会" in record["committees"]
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert len(sessions) == 2
    feb = sessions[SESSION_FEB]
    assert feb["name"] == "令和8年2月定例会（第366回）"
    assert feb["start_date"] == "2026-02-24"
    assert feb["end_date"] == "2026-03-25"
    sep = sessions[SESSION_SEP]
    assert sep["name"] == "令和8年9月定例会（第368回）"
    assert sep["start_date"] == "2026-09-14"
    assert sep["end_date"] == "2026-10-23"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 121
    kinds = {}
    for p in items:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 22,
        "ordinance": 38,
        "other": 45,
        "personnel": 3,
        "resolution": 11,
        "settlement": 2,
    }
    outcomes = {}
    for p in items:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 121}
    feb = [p for p in items if p["session_id"] == SESSION_FEB]
    sep = [p for p in items if p["session_id"] == SESSION_SEP]
    assert len(feb) == 88
    assert len(sep) == 33


def test_proposal_numbers_cover_official_lists():
    by_session = {}
    for p in proposals():
        by_session.setdefault(p["session_id"], set()).add(
            p["proposal_number"]
        )
    expected_feb = (
        {f"議第{n}号" for n in range(1, 56)}
        | {f"議第{n}号" for n in range(108, 134)}
        | {f"報第{n}号" for n in (35, 36, 37)}
        | {"決議第1号"}
        | {f"意見書第{n}号" for n in (1, 2, 3)}
    )
    assert by_session[SESSION_FEB] == expected_feb
    expected_sep = (
        {f"議第{n}号" for n in range(70, 88)}
        | {f"報第{n}号" for n in range(21, 29)}
        | {"決議第2号"}
        | {f"意見書第{n}号" for n in range(6, 12)}
    )
    assert by_session[SESSION_SEP] == expected_sep


def test_general_account_budget_link():
    by_number = {p["proposal_number"]: p for p in proposals()}
    budget = by_number["議第1号"]
    assert budget["kind"] == "budget"
    assert sorted(budget["related_fiscal_record_ids"]) == sorted([
        "jp-local-290009-fiscal-2026-total-revenue",
        "jp-local-290009-fiscal-2026-total-expenditure",
        "jp-local-290009-fiscal-2026-local-tax",
    ])
    assert budget["decided_at"] == "2026-03-25"
    assert budget["submitted_at"] == "2026-02-24"


def test_settlements_certified_no_pending():
    settlements = [p for p in proposals() if p["kind"] == "settlement"]
    assert {p["proposal_number"] for p in settlements} == {
        "議第74号", "議第85号",
    }
    vbp = votes_by_proposal()
    for p in settlements:
        # Both FY2025 settlement items were certified on 2026-10-23;
        # nothing in scope is pending. (The FY2023 settlement, outside
        # this scope, was the one not certified.)
        assert p["outcome"] == "approved"
        assert p["decided_at"] == "2026-10-23"
    assert vbp[settlements[0]["id"]] is not None
    by_number = {p["proposal_number"]: p for p in proposals()}
    assert vbp[by_number["議第85号"]["id"]]["method"] == "standing"
    assert vbp[by_number["議第85号"]["id"]]["totals"]["for"] == 38
    assert vbp[by_number["議第85号"]["id"]]["totals"]["against"] == 1
    assert vbp[by_number["議第74号"]["id"]]["method"] == "voice"
    assert not [p for p in proposals() if p["outcome"] == "pending"]


def test_votes_reconcile_with_member_marks():
    items = load("votes.json")
    assert len(items) == 121
    methods = {}
    for v in items:
        methods[v["method"]] = methods.get(v["method"], 0) + 1
        assert v["member_vote_availability"] == "published"
        # The chair is excluded; every vote lists the other 39 members.
        assert len(v["member_votes"]) == 39
        tally = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for mv in v["member_votes"]:
            tally[mv["position"]] += 1
        assert tally == v["totals"]
    # Methods were cross-checked against the plenary minutes of the
    # three decision days: 12 standing votes, the rest voice votes.
    assert methods == {"standing": 12, "voice": 109}
    vbp = votes_by_proposal()
    assert set(vbp) == {p["id"] for p in proposals()}
    by_number = {p["proposal_number"]: p for p in proposals()}
    budget_vote = vbp[by_number["議第1号"]["id"]]
    assert budget_vote["method"] == "standing"
    assert budget_vote["totals"] == {
        "absent": 2, "abstained": 0, "against": 1, "for": 36,
    }
    # No petitions were decided in the two sessions in scope.
    assert not [p for p in proposals() if p["kind"] == "petition"]


def test_faction_votes_aggregate_from_member_votes():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 88 * 8 + 33 * 7
    votes = {v["id"]: v for v in load("votes.json")}
    proposals_by_id = {p["id"]: p for p in proposals()}
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], {})[fv["faction_name"]] = fv
    for vote_id, per_faction in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals_by_id[vote["proposal_id"]]
        if proposal["session_id"] == SESSION_FEB:
            assert set(per_faction) == FEB_FACTIONS
        else:
            assert set(per_faction) == SEP_FACTIONS
        assert proposal["decided_at"] == vote["vote_date"]
        assert sum(fv["member_count"] for fv in per_faction.values()) == 40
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
    assert len(expenses) == 44
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert len(factions) == 8
    assert len(members) == 36
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert e["receipt_access"] == "online"
        assert sum(b["amount_yen"] for b in e["breakdown"]) == e["spent_yen"]
        assert max(e["granted_yen"] - e["spent_yen"], 0) == e["returned_yen"]
        assert set(e["sources"]) <= source_ids()
    assert sum(e["granted_yen"] for e in expenses) == 130_560_000
    assert sum(e["spent_yen"] for e in expenses) == 91_247_091
    assert sum(e["returned_yen"] for e in expenses) == 39_312_909
    by_name = {e["recipient_name"]: e for e in expenses}
    assert by_name["自由民主党・無所属の会"]["granted_yen"] == 3_760_000
    assert by_name["自由民主党・無所属の会"]["spent_yen"] == 3_349_264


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
