"""Issue #1136: Takamatsu City assembly (cluster 21 stage 4) checks.

Pins the counts and cross-checks for the Takamatsu City Council data
taken from the Reiwa 8 5th regular session (令和8年第5回定例会,
2026-09-04 to 2026-09-25) and the FY2025 political activity expense
reports.  The published vote table (議案等審議結果（賛否状況）) shows
one mark per faction for faction members, so individual votes are
recorded only for the three independent members, exactly as
published; faction positions are recorded in faction_votes.  The
FY2025 settlement items （認定第1〜3号) were continued for further
review, so they are pinned as pending with no vote records.  The
minutes of the session are not yet published in the official minutes
system (latest available is the 4th regular session), so the vote
table's nature could not be cross-checked against the minutes and
every vote method is pinned as unknown, with the follow-up tracked
in the assembly evidence packet under Issue #706.
"""

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "takamatsu-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "takamatsu_city_assembly_sources.json"
ASM = "jp-local-372013-assembly-2023"
SESSION = f"{ASM}-session-2026-09"
CATEGORIES = ["調査研究費", "研修費", "広報費", "広聴費", "要請・陳情活動費",
              "会議費", "資料作成費", "資料購入費", "人件費", "事務所費"]
FACTION_COUNTS = {
    "自由民主党清新会": 17,
    "市民フォーラム21": 7,
    "公明党議員会": 5,
    "自由民主党議員会": 4,
    "日本共産党議員団": 2,
}
INDEPENDENTS = ["香川洋二", "太田安由美", "五条陽子"]
DISCLOSURE_ITEMS = [
    "member_roster", "faction_composition", "committee_composition",
    "proposals_and_results", "faction_votes", "member_votes",
    "political_activity_expense_reports",
    "political_activity_expense_receipts", "inspection_trip_reports",
    "meeting_minutes", "session_broadcast", "petition_results",
]


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def validate(schema_name, records):
    schema = load_schema(schema_name)
    for record in records:
        jsonschema.validate(record, schema)


def catalog_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {entry["id"] for entry in catalog["records"]}


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    records = catalog["records"]
    ids = [entry["id"] for entry in records]
    assert len(records) == 58
    assert len(ids) == len(set(ids))
    assert all(entry["municipality_key"] == "takamatsu-city" for entry in records)


def test_all_record_sources_exist_in_catalog():
    ids = catalog_ids()
    for name in ("assembly_records.json", "sessions.json", "proposals.json",
                 "votes.json", "faction_votes.json",
                 "political_activity_expenses.json", "disclosure_profiles.json",
                 "inspection_trips.json"):
        for record in load(name):
            assert set(record["sources"]) <= ids, (name, record["id"])
    for name in ("assembly_evidence_packets.json",
                 "proposal_vote_evidence_packets.json",
                 "expense_evidence_packets.json",
                 "inspection_evidence_packets.json"):
        for packet_record in load(name):
            for entry in packet_record["claims"]:
                assert set(entry["source_ids"]) <= ids, (name, packet_record["id"])


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-372013"
    assert record["seat_count"] == 40
    assert record["term_start"] == "2023-05-02"
    assert record["term_end"] == "2027-05-01"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {**FACTION_COUNTS, "無所属": 3}
    # statutory seats are 40; current membership is 38 (2 vacancies)
    assert sum(factions.values()) == 38
    assert len(record["committees"]) == 9


def test_session_record():
    records = load("sessions.json")
    validate("session.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == SESSION
    assert record["name"] == "令和8年第5回定例会"
    assert record["start_date"] == "2026-09-04"
    assert record["end_date"] == "2026-09-25"


def test_proposals():
    records = load("proposals.json")
    validate("proposal.schema.json", records)
    assert len(records) == 41
    assert Counter(r["kind"] for r in records) == {
        "budget": 3, "ordinance": 9, "other": 12, "settlement": 3,
        "personnel": 6, "resolution": 6, "petition": 2,
    }
    assert Counter(r["submitted_by"] for r in records) == {
        "executive": 33, "member": 6, "resident_petition": 2,
    }
    assert Counter(r["outcome"] for r in records) == {
        "approved": 33, "approved_with_amendment": 1, "rejected": 4, "pending": 3,
    }
    assert Counter(r["submitted_at"] for r in records) == {
        "2026-09-04": 26, "2026-09-16": 1, "2026-09-25": 6,
        "2026-08-25": 1, "2026-08-24": 1, None: 6,
    }
    for record in records:
        assert record["session_id"] == SESSION
        if record["outcome"] == "pending":
            assert record["kind"] == "settlement"
            assert record["decided_at"] is None
        else:
            assert record["decided_at"] == "2026-09-25"
        if record["submitted_by"] == "member":
            # no submission date is printed in any primary source
            assert record["submitted_at"] is None
    petitions = {r["proposal_number"]: r for r in records if r["kind"] == "petition"}
    assert petitions["請願第2号"]["outcome"] == "approved"
    assert petitions["請願第2号"]["submitted_at"] == "2026-08-25"
    assert petitions["陳情第6号"]["outcome"] == "rejected"
    assert petitions["陳情第6号"]["submitted_at"] == "2026-08-24"
    amended = [r for r in records if r["outcome"] == "approved_with_amendment"]
    assert [r["proposal_number"] for r in amended] == ["議員提出議案第7号"]


def test_votes():
    proposals = {r["id"]: r for r in load("proposals.json")}
    records = load("votes.json")
    validate("vote.schema.json", records)
    assert len(records) == 38
    for record in records:
        # minutes not yet published: the vote table's nature is unverified
        assert record["method"] == "unknown"
        assert record["totals"] is None
        assert record["vote_date"] == "2026-09-25"
        assert record["member_vote_availability"] == "published"
        # only the three independent members have published individual marks
        assert [m["member_name"] for m in record["member_votes"]] == INDEPENDENTS
        proposal = proposals[record["proposal_id"]]
        assert proposal["outcome"] != "pending"
        if proposal["outcome"] == "approved_with_amendment":
            assert record["outcome"] == "approved"
            assert record["item_scope"] == "修正案"
        else:
            assert record["outcome"] == proposal["outcome"]
            assert record["item_scope"] is None
    by_number = {proposals[r["proposal_id"]]["proposal_number"]: r for r in records}
    marks = {n: {m["member_name"]: m["position"] for m in r["member_votes"]}
             for n, r in by_number.items()}
    assert marks["議案第110号"]["太田安由美"] == "against"
    assert marks["議案第112号"]["太田安由美"] == "against"
    assert marks["議員提出議案第8号"] == {
        "香川洋二": "against", "太田安由美": "for", "五条陽子": "against"}
    assert marks["議員提出議案第11号"] == {
        "香川洋二": "for", "太田安由美": "against", "五条陽子": "against"}
    assert marks["陳情第6号"] == {
        "香川洋二": "against", "太田安由美": "for", "五条陽子": "for"}
    assert marks["請願第2号"] == {
        "香川洋二": "for", "太田安由美": "for", "五条陽子": "for"}


def test_faction_votes():
    votes = load("votes.json")
    proposals = {r["id"]: r for r in load("proposals.json")}
    records = load("faction_votes.json")
    validate("faction_vote.schema.json", records)
    assert len(records) == len(votes) * len(FACTION_COUNTS) == 190
    per_vote = Counter(r["vote_id"] for r in records)
    assert set(per_vote.values()) == {5}
    for record in records:
        assert record["member_count"] == FACTION_COUNTS[record["faction_name"]]
        assert record["for_count"] is None
        assert record["against_count"] is None
    assert Counter(r["position"] for r in records) == {"for": 175, "against": 15}
    by_vote = {}
    for record in records:
        by_vote.setdefault(record["vote_id"], {})[record["faction_name"]] = record["position"]
    vote_by_number = {proposals[v["proposal_id"]]["proposal_number"]: v for v in votes}
    divided = by_vote[vote_by_number["議員提出議案第9号"]["id"]]
    assert divided == {
        "自由民主党清新会": "against", "市民フォーラム21": "for",
        "公明党議員会": "for", "自由民主党議員会": "against",
        "日本共産党議員団": "for",
    }
    for number in ("議案第125号", "議案第127号"):
        positions = by_vote[vote_by_number[number]["id"]]
        assert positions["日本共産党議員団"] == "against"
        assert sum(1 for p in positions.values() if p == "against") == 1


def test_expenses():
    records = load("political_activity_expenses.json")
    validate("political_activity_expense.schema.json", records)
    assert len(records) == 38
    totals = Counter()
    for record in records:
        assert record["fiscal_year"] == 2025
        assert record["recipient_type"] == "member"
        assert record["receipt_access"] == "online"
        assert record["granted_yen"] == 1_200_000
        assert [b["category"] for b in record["breakdown"]] == CATEGORIES
        assert sum(b["amount_yen"] for b in record["breakdown"]) == record["spent_yen"]
        assert record["returned_yen"] == record["granted_yen"] - record["spent_yen"]
        totals["granted"] += record["granted_yen"]
        totals["spent"] += record["spent_yen"]
        totals["returned"] += record["returned_yen"]
    # matches the published summary table totals
    assert totals == {"granted": 45_600_000, "spent": 37_700_763, "returned": 7_899_237}
    names = [r["recipient_name"] for r in records]
    assert len(set(names)) == 38


def test_inspection_trips():
    records = load("inspection_trips.json")
    validate("inspection_trip.schema.json", records)
    assert len(records) == 6
    assert [r["participant_count"] for r in records] == [4, 5, 7, 3, 4, 10]
    for record in records:
        assert record["trip_type"] == "domestic"
        assert record["cost_status"] == "not_published"
        assert record["total_cost_yen"] is None
        assert record["report_status"] == "published"
        assert len(record["participants"]) == record["participant_count"]


def test_disclosure_profile():
    records = load("disclosure_profiles.json")
    validate("disclosure_profile.schema.json", records)
    assert len(records) == 1
    items = records[0]["items"]
    assert [i["item"] for i in items] == DISCLOSURE_ITEMS
    by_item = {i["item"]: i for i in items}
    assert by_item["member_votes"]["availability"] == "published"
    assert by_item["member_votes"]["granularity"] == "member"
    assert by_item["political_activity_expense_receipts"]["availability"] == "published"
    assert by_item["session_broadcast"]["availability"] == "unknown"
    assert by_item["session_broadcast"]["source_url"] is None


def test_evidence_packets():
    validate("evidence_packet.schema.json", load("assembly_evidence_packets.json"))
    validate("evidence_packet.schema.json", load("proposal_vote_evidence_packets.json"))
    validate("evidence_packet.schema.json", load("expense_evidence_packets.json"))
    validate("evidence_packet.schema.json", load("inspection_evidence_packets.json"))
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    assert assembly_packets[0]["subject_id"] == ASM
    # minutes follow-up, pending settlements, member-proposal submission
    # dates and the broadcast check stay open under Issue #706
    assert len(assembly_packets[0]["open_questions"]) == 4
    assert len(load("proposal_vote_evidence_packets.json")) == 41
    assert len(load("expense_evidence_packets.json")) == 38
    assert len(load("inspection_evidence_packets.json")) == 6
    proposal_ids = {r["id"] for r in load("proposals.json")}
    packet_ids = {p["subject_id"] for p in load("proposal_vote_evidence_packets.json")}
    assert packet_ids == proposal_ids
