"""Issue #1362: Kagoshima Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "kagoshima-prefecture" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "kagoshima_prefecture_assembly_sources.json"
ASSEMBLY_ID = "jp-local-460001-assembly-2023"
SESSION_FEB = "jp-local-460001-assembly-2023-session-2026-02"
SESSION_SEP = "jp-local-460001-assembly-2023-session-2026-09"
# Composition at the 3rd regular session (incl. the LDP chair).
FACTIONS_SEP = {
    "自由民主党": 34,
    "県民連合": 7,
    "公明党": 3,
    "共産党": 1,
    "無所属Ａ": 1,
    "無所属Ｂ": 1,
    "無所属Ｃ": 1,
    "無所属Ｄ": 1,
    "無所属Ｅ": 1,
}
# Composition at the 1st regular session (six independents, LDP 32 + chair).
FACTIONS_FEB = {
    "自由民主党": 33,
    "県民連合": 7,
    "公明党": 3,
    "共産党": 1,
    "無所属Ａ": 1,
    "無所属Ｂ": 1,
    "無所属Ｃ": 1,
    "無所属Ｄ": 1,
    "無所属Ｅ": 1,
    "無所属Ｆ": 1,
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def proposals():
    return load("proposals.json")


def votes_by_proposal():
    out = {}
    for v in load("votes.json"):
        out.setdefault(v["proposal_id"], []).append(v)
    return out


def faction_votes_by_vote():
    out = {}
    for fv in load("faction_votes.json"):
        out.setdefault(fv["vote_id"], []).append(fv)
    return out


def test_catalog_is_kagoshima_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 20
    assert {r["municipality_key"] for r in records} == {"kagoshima-prefecture"}
    assert len(source_ids()) == 20


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-460001"
    assert record["name"] == "鹿児島県議会"
    assert record["seat_count"] == 51
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == FACTIONS_SEP
    # One seat is vacant, so the composition sums to the current
    # membership (50), not the statutory seat count (51).
    assert sum(factions.values()) == 50
    assert len(record["committees"]) == 8
    assert "決算特別委員会" in record["committees"]
    assert "予算特別委員会" in record["committees"]
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert len(sessions) == 2
    feb = sessions[SESSION_FEB]
    assert feb["name"] == "令和8年第1回定例会"
    assert feb["start_date"] == "2026-02-20"
    assert feb["end_date"] == "2026-03-27"
    sep = sessions[SESSION_SEP]
    assert sep["name"] == "令和8年第3回定例会"
    assert sep["start_date"] == "2026-09-11"
    assert sep["end_date"] == "2026-10-09"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 101
    kinds = {}
    for p in items:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 25,
        "ordinance": 30,
        "other": 23,
        "personnel": 2,
        "petition": 14,
        "settlement": 3,
        "resolution": 4,
    }
    outcomes = {}
    for p in items:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {
        "approved": 86,
        "rejected": 10,
        "withdrawn": 2,
        "pending": 3,
    }
    feb = [p for p in items if p["session_id"] == SESSION_FEB]
    sep = [p for p in items if p["session_id"] == SESSION_SEP]
    assert len(feb) == 71
    assert len(sep) == 30


def test_proposal_numbers_cover_official_lists():
    by_session = {}
    for p in proposals():
        by_session.setdefault(p["session_id"], set()).add(p["proposal_number"])
    expected_feb = (
        {f"議案第{n}号" for n in range(1, 64)}
        | {"専第1号", "専第2号", "議第1号", "議第2号", "議第3号"}
        | {"陳情第5023号", "陳情第5024号", "陳情第3003号"}
    )
    assert by_session[SESSION_FEB] == expected_feb
    expected_sep = (
        {f"議案第{n}号" for n in range(86, 100)}
        | {"諮問第1号", "意見書"}
        | {f"陳情第{n}号" for n in range(1044, 1052)}
        | {"陳情第4231号", "陳情第4232号", "陳情第4233号"}
    )
    assert by_session[SESSION_SEP] == expected_sep


def test_fy2026_budget_proposal_links_stage1_fiscal_records():
    budget = next(
        p for p in proposals() if p["proposal_number"] == "議案第22号"
    )
    assert budget["title"] == "令和8年度鹿児島県一般会計予算"
    assert budget["kind"] == "budget"
    assert budget["outcome"] == "approved"
    assert budget["decided_at"] == "2026-03-25"
    assert budget["related_fiscal_record_ids"] == [
        "jp-local-460001-fiscal-2026-local-tax",
        "jp-local-460001-fiscal-2026-total-expenditure",
        "jp-local-460001-fiscal-2026-total-revenue",
    ]
    fiscal = json.loads(
        (ROOT / "data" / "reviewed" / "kagoshima-prefecture" / "fiscal_records.json").read_text(
            encoding="utf-8"
        )
    )
    fiscal_ids = {r["id"] for r in fiscal}
    assert set(budget["related_fiscal_record_ids"]) <= fiscal_ids


def test_votes_cover_all_decided_proposals():
    by_proposal = votes_by_proposal()
    decided = [p for p in proposals() if p["outcome"] != "pending"]
    assert len(decided) == 98
    assert set(by_proposal) == {p["id"] for p in decided}
    for v in load("votes.json"):
        # Member-level votes are not published; the method could not
        # be collated against the minutes (search system returned
        # HTTP 429), so every vote is method unknown with no totals.
        assert v["method"] == "unknown"
        assert v["member_vote_availability"] == "not_published"
        assert v["member_votes"] == []
        assert v["totals"] is None
        assert v["item_scope"] == "plenary"
        assert set(v["sources"]) <= source_ids()


def test_pending_settlements_have_no_votes():
    by_proposal = votes_by_proposal()
    settlements = [p for p in proposals() if p["kind"] == "settlement"]
    assert {p["proposal_number"] for p in settlements} == {
        "議案第88号",
        "議案第92号",
        "議案第97号",
    }
    for p in settlements:
        assert p["outcome"] == "pending"
        assert p["decided_at"] is None
        assert p["id"] not in by_proposal


def test_faction_votes_match_published_tables():
    by_vote = faction_votes_by_vote()
    votes = {v["id"]: v for v in load("votes.json")}
    props = {p["id"]: p for p in proposals()}
    assert len(load("faction_votes.json")) == 923
    covered = 0
    for vote_id, fvs in by_vote.items():
        proposal = props[votes[vote_id]["proposal_id"]]
        expected = (
            FACTIONS_FEB if proposal["session_id"] == SESSION_FEB else FACTIONS_SEP
        )
        assert {f["faction_name"]: f["member_count"] for f in fvs} == expected
        for f in fvs:
            # Positions only: the published tables are faction-level,
            # so per-faction for/against counts are not published.
            assert f["for_count"] is None
            assert f["against_count"] is None
            assert set(f["sources"]) <= source_ids()
        covered += 1
    # Member Bills Gi 1-3 are absent from the published tables.
    assert covered == 95


def test_budget_vote_positions():
    props = {p["proposal_number"]: p for p in proposals()}
    by_proposal = votes_by_proposal()
    by_vote = faction_votes_by_vote()
    vote = by_proposal[props["議案第22号"]["id"]][0]
    positions = {
        f["faction_name"]: f["position"] for f in by_vote[vote["id"]]
    }
    assert positions == {
        "自由民主党": "for",
        "県民連合": "for",
        "公明党": "for",
        "共産党": "against",
        "無所属Ａ": "for",
        "無所属Ｂ": "against",
        "無所属Ｃ": "absent",
        "無所属Ｄ": "against",
        "無所属Ｅ": "against",
        "無所属Ｆ": "against",
    }


def test_consultation_vote_positions():
    props = {p["proposal_number"]: p for p in proposals()}
    by_proposal = votes_by_proposal()
    by_vote = faction_votes_by_vote()
    vote = by_proposal[props["諮問第1号"]["id"]][0]
    assert vote["vote_date"] == "2026-10-01"
    positions = {
        f["faction_name"]: f["position"] for f in by_vote[vote["id"]]
    }
    assert positions["自由民主党"] == "for"
    assert positions["共産党"] == "abstained"
    assert positions["無所属Ｃ"] == "for"


def test_expenses_arithmetic():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 10
    assert {e["recipient_type"] for e in expenses} == {"faction"}
    assert {e["fiscal_year"] for e in expenses} == {2025}
    for e in expenses:
        assert e["report_status"] == "published"
        assert e["receipt_access"] == "in_person_only"
        assert sum(b["amount_yen"] for b in e["breakdown"]) == e["spent_yen"]
        assert len(e["breakdown"]) == 9
        assert set(e["sources"]) <= source_ids()
    assert sum(e["granted_yen"] for e in expenses) == 181_500_000
    assert sum(e["spent_yen"] for e in expenses) == 177_463_867
    assert sum(e["returned_yen"] for e in expenses) == 19_229_317
    ldp = next(
        e for e in expenses if e["recipient_name"] == "自由民主党鹿児島県議会議員団"
    )
    assert ldp["granted_yen"] == 120_300_000
    assert ldp["spent_yen"] == 135_456_041
    assert ldp["returned_yen"] == 0


def test_inspection_trips_empty_with_disclosure_note():
    assert load("inspection_trips.json") == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    profile = load("disclosure_profiles.json")[0]
    items = {i["item"]: i["availability"] for i in profile["items"]}
    assert items["member_votes"] == "not_published"
    assert items["faction_votes"] == "published"
    assert items["inspection_trip_reports"] == "not_published"
    assert items["political_activity_expense_reports"] == "published"
    assert items["political_activity_expense_receipts"] == "restricted"


def test_evidence_packets_cover_subjects():
    packets = load("proposal_vote_evidence_packets.json")
    assert {pk["subject_id"] for pk in packets} == {p["id"] for p in proposals()}
    expense_packets = load("expense_evidence_packets.json")
    expenses = load("political_activity_expenses.json")
    assert {pk["subject_id"] for pk in expense_packets} == {
        e["id"] for e in expenses
    }
    for pk in packets + expense_packets:
        for claim in pk["claims"]:
            assert set(claim["source_ids"]) <= source_ids()
