"""Issue #1304 stage 4: Wakayama Prefectural Assembly registration."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "wakayama-prefecture" / "assembly"
ASM = "jp-local-300004-assembly-2023"
FEB = ASM + "-session-2026-02"
SEP = ASM + "-session-2026-09"


def load(name):
    data = json.loads((BASE / name).read_text(encoding="utf-8"))
    return data if isinstance(data, list) else data["records"]


def catalog(name):
    return json.loads(
        (ROOT / "data" / "catalog" / name).read_text(encoding="utf-8")
    )["records"]


def proposals():
    return {p["id"]: p for p in load("proposals.json")}


def proposal_by_number(number):
    for p in proposals().values():
        if p["proposal_number"] == number:
            return p
    raise KeyError(number)


def votes_by_proposal():
    return {v["proposal_id"]: v for v in load("votes.json")}


def test_assembly_record():
    (record,) = load("assembly_records.json")
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-300004"
    assert record["name"] == "和歌山県議会"
    assert record["seat_count"] == 42
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = record["factions"]
    assert len(factions) == 9
    assert sum(f["member_count"] for f in factions) == 42
    by_name = {f["name"]: f["member_count"] for f in factions}
    assert by_name["自由民主党県議団"] == 27
    assert by_name["改新クラブ"] == 5
    assert by_name["公明党県議団"] == 3
    assert len(record["committees"]) == 9
    assert record["review_status"] == "reviewed"


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert set(sessions) == {FEB, SEP}
    feb = sessions[FEB]
    assert (feb["start_date"], feb["end_date"]) == ("2026-02-19", "2026-03-17")
    assert feb["session_type"] == "regular"
    sep = sessions[SEP]
    assert (sep["start_date"], sep["end_date"]) == ("2026-09-08", "2026-09-29")


def test_proposal_counts_and_kinds():
    props = proposals()
    assert len(props) == 110
    kinds = {}
    for p in props.values():
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 32,
        "ordinance": 34,
        "other": 30,
        "settlement": 2,
        "personnel": 1,
        "resolution": 11,
    }
    by_session = {}
    for p in props.values():
        by_session[p["session_id"]] = by_session.get(p["session_id"], 0) + 1
    assert by_session == {FEB: 80, SEP: 30}
    outcomes = {}
    for p in props.values():
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 108, "pending": 2}
    assert all(p["review_status"] == "reviewed" for p in props.values())


def test_fy2026_initial_budget_link():
    bill1 = proposal_by_number("議案第1号")
    assert bill1["kind"] == "budget"
    assert bill1["decided_at"] == "2026-03-17"
    assert bill1["related_fiscal_record_ids"] == [
        "jp-local-300004-fiscal-2026-local-tax",
        "jp-local-300004-fiscal-2026-total-expenditure",
        "jp-local-300004-fiscal-2026-total-revenue",
    ]


def test_settlements_pending_without_votes():
    voted = set(votes_by_proposal())
    for number in ("議案第123号", "議案第124号"):
        p = proposal_by_number(number)
        assert p["kind"] == "settlement"
        assert p["outcome"] == "pending"
        assert p["decided_at"] is None
        assert p["id"] not in voted


def test_votes():
    votes = votes_by_proposal()
    assert len(votes) == 108
    methods = {}
    for v in votes.values():
        methods[v["method"]] = methods.get(v["method"], 0) + 1
    assert methods == {"standing": 99, "voice": 8, "recorded": 1}
    for v in votes.values():
        assert v["member_vote_availability"] == "not_published"
        assert v["member_votes"] == []
        assert v["review_status"] == "reviewed"
    with_totals = {pid: v for pid, v in votes.items() if v["totals"] is not None}
    personnel = proposal_by_number("議案第125号")
    assert set(with_totals) == {personnel["id"]}
    ballot = with_totals[personnel["id"]]
    assert ballot["method"] == "recorded"
    assert ballot["totals"] == {
        "abstained": 0,
        "absent": 0,
        "against": 0,
        "for": 40,
    }


def test_faction_votes():
    fvs = load("faction_votes.json")
    assert len(fvs) == 883
    votes = {v["id"]: v for v in load("votes.json")}
    props = proposals()
    by_vote = {}
    for f in fvs:
        by_vote.setdefault(f["vote_id"], []).append(f)
    personnel_vote = votes_by_proposal()[proposal_by_number("議案第125号")["id"]]
    assert personnel_vote["id"] not in by_vote
    feb_counts = {
        "自由民主党県議団": 25,
        "改新クラブ": 5,
        "公明党県議団": 3,
        "無所属の会": 2,
        "日本共産党": 1,
        "無所属クラブ": 1,
        "みらいの会": 1,
        "無所属": 1,
    }
    sep_counts = {
        "自由民主党県議団": 27,
        "改新クラブ": 5,
        "公明党県議団": 3,
        "無所属の会": 2,
        "日本共産党": 1,
        "無所属クラブ": 1,
        "みらいの会": 1,
        "一の会": 1,
        "無所属": 1,
    }
    for vote_id, rows in by_vote.items():
        proposal = props[votes[vote_id]["proposal_id"]]
        expected = feb_counts if proposal["session_id"] == FEB else sep_counts
        assert {r["faction_name"]: r["member_count"] for r in rows} == expected
        for r in rows:
            assert r["for_count"] is None and r["against_count"] is None
            assert r["position"] in ("for", "against", "split")
            assert r["review_status"] == "reviewed"


def _positions(session_id, faction):
    props = proposals()
    votes = votes_by_proposal()
    pid_to_vote = {pid: v["id"] for pid, v in votes.items()}
    out = {}
    for f in load("faction_votes.json"):
        if f["faction_name"] != faction:
            continue
        for pid, p in props.items():
            if pid_to_vote.get(pid) == f["vote_id"] and p["session_id"] == session_id:
                out[p["proposal_number"]] = f["position"]
    return out


def test_communist_positions():
    feb = _positions(FEB, "日本共産党")
    assert {n for n, pos in feb.items() if pos == "against"} == {
        "議案第1号",
        "議案第3号",
        "議案第7号",
        "議案第8号",
        "議案第16号",
        "議案第44号",
        "議案第45号",
    }
    sep = _positions(SEP, "日本共産党")
    assert {n for n, pos in sep.items() if pos == "against"} == {
        "議案第105号",
        "議案第106号",
        "議案第107号",
        "議案第109号",
        "議案第110号",
        "議案第118号",
        "議案第119号",
        "和議第57号",
        "和議第60号",
    }


def test_bill107_split_and_against():
    vote = votes_by_proposal()[proposal_by_number("議案第107号")["id"]]
    positions = {
        f["faction_name"]: f["position"]
        for f in load("faction_votes.json")
        if f["vote_id"] == vote["id"]
    }
    assert positions["改新クラブ"] == "split"
    assert positions["公明党県議団"] == "against"
    assert positions["無所属の会"] == "against"
    assert positions["みらいの会"] == "against"
    assert positions["日本共産党"] == "against"
    assert positions["自由民主党県議団"] == "for"


def test_expenses_reconcile():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 50
    types = {}
    for e in expenses:
        types[e["recipient_type"]] = types.get(e["recipient_type"], 0) + 1
        assert e["fiscal_year"] == 2025
        assert sum(b["amount_yen"] for b in e["breakdown"]) == e["expenditure_yen"]
        assert all(b["amount_yen"] > 0 for b in e["breakdown"])
        if e["expenditure_yen"] <= e["grant_yen"]:
            assert e["grant_yen"] - e["expenditure_yen"] == e["returned_yen"]
        else:
            assert e["returned_yen"] == 0
        assert e["sources"] == ["wakayama-pref-assembly-seimu-2025-index"]
    assert types == {"faction": 8, "member": 42}
    assert sum(e["grant_yen"] for e in expenses) == 146_850_000
    assert sum(e["expenditure_yen"] for e in expenses) == 140_608_320
    assert sum(e["returned_yen"] for e in expenses) == 10_732_001
    by_name = {e["recipient_name"]: e for e in expenses}
    jimin = by_name["自由民主党県議団"]
    assert (jimin["grant_yen"], jimin["expenditure_yen"], jimin["returned_yen"]) == (
        9_330_000,
        7_574_884,
        1_755_116,
    )
    full = [
        e
        for e in expenses
        if e["recipient_type"] == "member" and e["grant_yen"] == 3_240_000
    ]
    assert len(full) == 38


def test_disclosure_profile():
    (profile,) = load("disclosure_profiles.json")
    items = {i["item"]: i["availability"] for i in profile["items"]}
    assert items["member_roster"] == "published"
    assert items["faction_votes"] == "published"
    assert items["member_votes"] == "not_published"
    assert items["political_activity_expense_reports"] == "published"
    assert items["political_activity_expense_receipts"] == "not_published"
    assert items["inspection_trip_reports"] == "not_published"
    assert items["meeting_minutes"] == "published"
    assert load("inspection_trips.json") == []
    assert load("inspection_evidence_packets.json") == []


def test_evidence_packets():
    (assembly_packet,) = load("assembly_evidence_packets.json")
    fields = {c["field"] for c in assembly_packet["claims"]}
    assert {"term_and_seats", "factions", "member_votes_not_published"} <= fields
    proposal_packets = load("proposal_vote_evidence_packets.json")
    assert len(proposal_packets) == 110
    pending_ids = {
        proposal_by_number(n)["id"] for n in ("議案第123号", "議案第124号")
    }
    pending = [p for p in proposal_packets if p["subject_id"] in pending_ids]
    assert len(pending) == 2
    assert all(p["open_questions"] for p in pending)
    assert len(load("expense_evidence_packets.json")) == 50


def test_catalog_records():
    records = catalog("wakayama_prefecture_assembly_sources.json")
    assert len(records) == 15
    ids = {r["id"] for r in records}
    assert "wakayama-pref-assembly-r8-feb-sanpi" in ids
    assert "wakayama-pref-assembly-r8-sep-sanpi" in ids
    assert "wakayama-pref-assembly-seimu-2025-index" in ids
    assert all(r["review_status"] == "reviewed" for r in records)
