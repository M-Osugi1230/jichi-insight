"""Issue #1284: Tsu City assembly (cluster 30 stage 4) checks.

Pins the counts and cross-checks for the Tsu City Council data taken
from the Reiwa 8 first regular session (令和8年第1回定例会,
2026-02-27 to 2026-03-26, which decided the FY2026 initial budgets)
and the Reiwa 8 third regular session (令和8年第3回定例会,
2026-08-27 to 2026-09-30, which certified the FY2025 settlements).
Both sessions belong to the current assembly elected on 2026-01-25
(seat count reduced from 34 to 30).  The council bulletin (議会だより
第81号・第83号) publishes, for items decided by majority, only the
names of the members who did not vote in favour (賛成しなかった議員);
no per-member affirmative votes are published, so only the published
dissenters are registered and vote totals stay null.  The vote method
is unknown for every item except 議案第39号 (FY2026 general account
budget), whose electronic vote was cross-checked against the official
minutes in stage 1, so it is recorded.  Faction votes are not derived
from dissenters-only data.  19 March items （議案第1〜11・13〜16・
18〜21号） appear only on page 13 of bulletin No. 81, which could not
be retrieved; they are not registered and are tracked under Issue
#706.  FY2025 political activity expenses are published per faction:
15 reports for April 2025 to February 2026 (factions of the former
34-seat assembly) and 8 reports for March 2026 (factions of the
current 30-seat assembly); all 23 were arithmetically verified.
Three March reports have total-cell anomalies in the original
documents (blank for 津みらい and 津市創成, printed as 0 yen for
公明党議員団）; the registered amounts follow the category sums,
which agree with the printed remainders.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "tsu-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "tsu_city_assembly_sources.json"
ASM = "jp-local-242012-assembly-2026"
SESS_M = f"{ASM}-session-2026-03"
SESS_S = f"{ASM}-session-2026-09"

FACTION_COUNTS = {
    "津みらい": 7,
    "市政躍動": 6,
    "津市創成": 5,
    "公明党議員団": 3,
    "あおぞら": 3,
    "超党派議員連盟": 3,
    "津くらし政策の会": 2,
    "無会派": 1,
}

# Dissenters published by the council bulletin for majority-decided
# items: proposal_number -> {member_name: position}.  Members marked
# （退席） in the bulletin are registered as absent.
DISSENTERS = {
    "議案第12号": {"滝勝弘": "against", "佐藤チコ": "against"},
    "議案第17号": {"滝勝弘": "against", "村主英明": "against"},
    "議案第39号": {"滝勝弘": "against"},
    "議案第40号": {"滝勝弘": "against"},
    "議案第41号": {"滝勝弘": "against", "中野裕子": "against"},
    "議案第42号": {"滝勝弘": "against"},
    "議案第46号": {"滝勝弘": "against"},
    "議案第48号": {"滝勝弘": "against"},
    "議案第89号": {"滝勝弘": "against"},
    "認定第1号": {
        "滝勝弘": "against", "八太正年": "against",
        "長谷川植": "against", "佐藤チコ": "against",
    },
    "認定第2号": {"滝勝弘": "against"},
    "認定第3号": {"滝勝弘": "against"},
    "認定第4号": {"滝勝弘": "against"},
    "認定第8号": {"滝勝弘": "against"},
    "認定第10号": {"滝勝弘": "against"},
    "請願第5号": {
        "長谷川植": "against", "佐藤チコ": "against",
        "青木秀晃": "against", "小林貴虎": "against",
    },
    "意見書第2号": {
        "八太正年": "against", "長谷川植": "against", "瀧裕司": "against",
        "石川正浩": "against", "青木秀晃": "against", "𠮷川一正": "against",
        "奥野栄作": "against", "保田勝平": "against", "石川禎紀": "against",
        "村主英明": "against", "小林貴虎": "against", "山路小百合": "against",
        "福田慶一": "absent", "佐藤チコ": "absent",
    },
}

SCHEMAS = {
    "assembly_records.json": "assembly",
    "sessions.json": "session",
    "proposals.json": "proposal",
    "votes.json": "vote",
    "faction_votes.json": "faction_vote",
    "political_activity_expenses.json": "political_activity_expense",
    "disclosure_profiles.json": "disclosure_profile",
    "assembly_evidence_packets.json": "evidence_packet",
    "proposal_vote_evidence_packets.json": "evidence_packet",
    "expense_evidence_packets.json": "evidence_packet",
    "inspection_evidence_packets.json": "evidence_packet",
    "inspection_trips.json": "inspection_trip",
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads(
        (ROOT / "schemas" / f"{name}.schema.json").read_text(encoding="utf-8")
    )


def test_data_files_match_schemas():
    for filename, schema_name in SCHEMAS.items():
        schema = load_schema(schema_name)
        for record in load(filename):
            jsonschema.validate(record, schema)


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog"))
    records = catalog["records"]
    ids = [r["id"] for r in records]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "tsu-city" for r in records)
    assert len(records) == 39


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-242012"
    assert record["seat_count"] == 30
    assert record["term_start"] == "2026-02-05"
    assert record["term_end"] == "2030-02-04"
    counts = {f["name"]: f["member_count"] for f in record["factions"]}
    assert counts == FACTION_COUNTS
    assert sum(counts.values()) == record["seat_count"]
    assert len(record["committees"]) == 6


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert len(sessions) == 2
    march = sessions[SESS_M]
    assert (march["start_date"], march["end_date"]) == ("2026-02-27", "2026-03-26")
    sept = sessions[SESS_S]
    assert (sept["start_date"], sept["end_date"]) == ("2026-08-27", "2026-09-30")
    assert all(s["assembly_id"] == ASM for s in sessions.values())


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 79
    march = [p for p in proposals if p["session_id"] == SESS_M]
    sept = [p for p in proposals if p["session_id"] == SESS_S]
    assert len(march) == 36
    assert len(sept) == 43
    assert all(p["outcome"] == "approved" for p in proposals)
    assert all(p["decided_at"] == "2026-03-26" for p in march)
    assert all(p["decided_at"] == "2026-09-30" for p in sept)
    by_number = {p["proposal_number"]: p for p in proposals}
    budget = by_number["議案第39号"]
    assert budget["kind"] == "budget"
    assert budget["submitted_at"] == "2026-02-27"
    assert budget["title"] == "令和8年度津市一般会計予算"
    settlements = [p for p in sept if p["kind"] == "settlement"]
    assert len(settlements) == 12
    petitions = [p for p in sept if p["kind"] == "petition"]
    assert len(petitions) == 4
    assert all(p["submitted_by"] == "resident_petition" for p in petitions)
    # The 19 March items listed only on the unretrieved bulletin page
    # must stay unregistered.
    for missing in ("議案第1号", "議案第11号", "議案第13号", "議案第21号"):
        assert missing not in by_number


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 79
    published = 0
    for vote in votes:
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        assert vote["totals"] is None
        dissent = DISSENTERS.get(proposal["proposal_number"], {})
        actual = {m["member_name"]: m["position"] for m in vote["member_votes"]}
        assert actual == dissent
        if dissent:
            published += 1
            assert vote["member_vote_availability"] == "published"
        else:
            assert vote["member_vote_availability"] == "not_published"
        if proposal["proposal_number"] == "議案第39号":
            assert vote["method"] == "recorded"
        else:
            assert vote["method"] == "unknown"
    assert published == 17


def test_faction_votes():
    # Faction tallies are not published and cannot be derived from
    # dissenters-only data, so nothing is registered.
    assert load("faction_votes.json") == []


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 23
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert e["recipient_type"] == "faction"
        assert e["receipt_access"] == "in_person_only"
        assert len(e["breakdown"]) == 9
        assert sum(b["amount_yen"] for b in e["breakdown"]) == e["spent_yen"]
        assert e["granted_yen"] - e["spent_yen"] == e["returned_yen"]
    by_name = {}
    for e in expenses:
        by_name.setdefault(e["recipient_name"], []).append(e)
    # 津みらい and 津市創成 report both periods separately.
    assert len(by_name["津みらい"]) == 2
    assert len(by_name["津市創成"]) == 2
    packets = load("expense_evidence_packets.json")
    assert len(packets) == 23
    assert {p["subject_id"] for p in packets} == {e["id"] for e in expenses}


def test_inspection_trips():
    assert load("inspection_trips.json") == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    assert len(packets[0]["open_questions"]) == 1


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_reports"]["granularity"] == "faction"
    assert items["political_activity_expense_receipts"]["availability"] == "restricted"
    assert items["inspection_trip_reports"]["availability"] == "unknown"


def test_evidence_packets():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 79
    proposal_ids = {p["id"] for p in load("proposals.json")}
    assert {p["subject_id"] for p in packets} == proposal_ids
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    assert len(assembly_packets[0]["open_questions"]) == 5
