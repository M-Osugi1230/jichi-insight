"""Issue #1285: Shiga Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "shiga-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "shiga_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-250007-assembly-2023"
SESSION_FEB = "jp-local-250007-assembly-2023-session-2026-02"
SESSION_SEP = "jp-local-250007-assembly-2023-session-2026-09"
JIMIN = "自由民主党滋賀県議会議員団"
TEAM = "チームしが県議団"
SAZANAMI = "さざなみ倶楽部"
ISHIN = "滋賀維新の会"
KOMEI = "公明党滋賀県議団"
KYOSAN = "日本共産党滋賀県議会議員団"
MUSHOZOKU = "無所属"
FACTIONS = {JIMIN, TEAM, SAZANAMI, ISHIN, KOMEI, KYOSAN, MUSHOZOKU}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def proposals():
    return load("proposals.json")


def votes_by_proposal():
    return {v["proposal_id"]: v for v in load("votes.json")}


def test_catalog_is_shiga_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    # 7 assembly sources, 13 proposal/minutes sources, 3 expense
    # sources and 1 inspection source.
    assert len(records) == 24
    assert {r["municipality_key"] for r in records} == {
        "shiga-prefecture"
    }
    assert len(source_ids()) == 24
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "inspection_trips",
        "political_activity_expenses",
        "proposals",
    } <= categories


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-250007"
    assert record["name"] == "滋賀県議会"
    assert record["seat_count"] == 44
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {
        JIMIN: 21,
        TEAM: 10,
        ISHIN: 3,
        KOMEI: 2,
        KYOSAN: 2,
        SAZANAMI: 2,
        MUSHOZOKU: 3,
    }
    assert sum(factions.values()) == 43
    assert len(record["committees"]) == 11
    assert "決算特別委員会" in record["committees"]
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {s["id"]: s for s in sessions}
    feb = by_id[SESSION_FEB]
    assert feb["name"] == "令和8年2月定例会議"
    assert feb["start_date"] == "2026-02-16"
    assert feb["end_date"] == "2026-03-19"
    sep = by_id[SESSION_SEP]
    assert sep["name"] == "令和8年9月定例会議"
    assert sep["start_date"] == "2026-09-17"
    assert sep["end_date"] == "2026-10-15"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 138
    kinds = {}
    outcomes = {}
    for p in items:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert kinds == {
        "budget": 37,
        "ordinance": 39,
        "other": 29,
        "petition": 12,
        "personnel": 4,
        "resolution": 11,
        "settlement": 6,
    }
    # Nothing is pending: the FY2025 settlements were certified
    # on 2026-11-27 and are registered as approved.
    assert outcomes == {"approved": 124, "rejected": 14}


def test_proposal_numbers_cover_official_lists():
    items = proposals()
    feb = {p["proposal_number"] for p in items
           if p["session_id"] == SESSION_FEB}
    expected_feb = (
        {"会第1号", "会第2号"}
        | {f"議第{n}号" for n in range(2, 81)}
        | {f"意見書第{n}号" for n in range(1, 6)}
        | {"決議第1号"}
        | {f"請願第{n}号" for n in range(1, 8)}
    )
    assert feb == expected_feb
    sep = {p["proposal_number"] for p in items
           if p["session_id"] == SESSION_SEP}
    expected_sep = (
        {f"議第{n}号" for n in range(115, 149)}
        | {f"意見書第{n}号" for n in range(13, 18)}
        | {f"請願第{n}号" for n in range(12, 17)}
    )
    assert sep == expected_sep


def test_general_account_budget_link():
    by_number = {p["proposal_number"]: p for p in proposals()}
    budget = by_number["議第2号"]
    assert budget["kind"] == "budget"
    assert sorted(budget["related_fiscal_record_ids"]) == sorted([
        "jp-local-250007-fiscal-2026-local-tax",
        "jp-local-250007-fiscal-2026-total-expenditure",
        "jp-local-250007-fiscal-2026-total-revenue",
    ])
    assert budget["decided_at"] == "2026-03-19"


def test_settlements_certified_with_november_votes():
    by_number = {p["proposal_number"]: p for p in proposals()}
    vbp = votes_by_proposal()
    for n in range(126, 132):
        p = by_number[f"議第{n}号"]
        assert p["kind"] == "settlement"
        assert p["outcome"] == "approved"
        assert p["decided_at"] == "2026-11-27"
        vote = vbp[p["id"]]
        # The November minutes are unpublished, so the method
        # stays unknown pending confirmation (Issue #706).
        assert vote["method"] == "unknown"
        assert vote["vote_date"] == "2026-11-27"
    surplus = by_number["議第147号"]
    assert surplus["outcome"] == "approved"
    assert vbp[surplus["id"]]["totals"]["for"] == 42


def test_votes_reconcile_with_printed_counts():
    items = load("votes.json")
    assert len(items) == 138
    methods = {}
    for v in items:
        methods[v["method"]] = methods.get(v["method"], 0) + 1
        assert v["member_vote_availability"] == "published"
        assert v["member_votes"]
        tally = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for mv in v["member_votes"]:
            tally[mv["position"]] += 1
        assert tally == v["totals"]
        # The chair never appears as a member vote.
        assert len(v["member_votes"]) in (39, 40, 42)
    assert methods == {"standing": 131, "unknown": 7}
    vbp = votes_by_proposal()
    assert set(vbp) == {p["id"] for p in proposals()}
    by_number = {p["proposal_number"]: p for p in proposals()}
    # The FY2026 general account budget passed 37-2.
    budget_vote = vbp[by_number["議第2号"]["id"]]
    assert budget_vote["totals"]["for"] == 37
    assert budget_vote["totals"]["against"] == 2
    # The audit-commissioner consent had one non-participant.
    consent_vote = vbp[by_number["議第148号"]["id"]]
    assert consent_vote["totals"] == {
        "absent": 0, "abstained": 1, "against": 2, "for": 37,
    }
    # Rejected petitions carry the inverted member marks.
    petition_vote = vbp[by_number["請願第1号"]["id"]]
    assert petition_vote["totals"]["for"] == 9
    assert petition_vote["totals"]["against"] == 30


def test_faction_votes_aggregate_from_member_votes():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 138 * 7
    vbp = {v["id"]: v for v in load("votes.json")}
    member_votes = load("faction_votes.json")
    by_vote = {}
    for fv in member_votes:
        by_vote.setdefault(fv["vote_id"], {})[fv["faction_name"]] = fv
    proposals_by_id = {p["id"]: p for p in proposals()}
    roster_by_vote = {}
    for vote in vbp.values():
        roster_by_vote[vote["id"]] = vote
    for vote_id, per_faction in by_vote.items():
        assert set(per_faction) == FACTIONS
        vote = roster_by_vote[vote_id]
        proposal = proposals_by_id[vote["proposal_id"]]
        assert proposal["decided_at"] == vote["vote_date"]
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
    assert len(expenses) == 48
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert len(factions) == 6
    assert len(members) == 42
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert e["receipt_access"] == "online"
        assert sum(b["amount_yen"] for b in e["breakdown"]) == e["spent_yen"]
        assert max(e["granted_yen"] - e["spent_yen"], 0) == e["returned_yen"]
        assert set(e["sources"]) <= source_ids()
    assert sum(e["granted_yen"] for e in expenses) == 146_470_344
    assert sum(e["spent_yen"] for e in expenses) == 127_774_280
    assert sum(e["returned_yen"] for e in expenses) == 20_946_074
    by_name = {e["recipient_name"]: e for e in expenses}
    assert by_name[JIMIN]["granted_yen"] == 23_408_755
    assert by_name["有村國俊"]["granted_yen"] == 1_200_005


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
