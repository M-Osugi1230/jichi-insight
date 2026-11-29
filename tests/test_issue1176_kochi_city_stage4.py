"""Issue #1176: Kochi City assembly (cluster 24 stage 4) checks.

Pins the counts and cross-checks for the Kochi City Council data taken
from the Reiwa 8 514th regular session (令和8年第514回定例会,
2026-09-08 to 2026-09-30) and the FY2025 political activity expense
summary published by the council.  The official vote-results PDF
(議決結果及び賛否一覧表) publishes member-level marks (〇/×/／) only
for items where both support and opposition existed; nine of the 38
items are divided.  The remaining 29 items are pinned as
member_vote_availability=not_published with null totals - unpublished
votes are never reconstructed.  The chair (清水おさむ) does not vote,
so member_votes cover the other 31 members.  The minutes for the 514th
session are not yet published (the minutes search system covers
sessions up to June 2026; the next update is planned for early
December 2026), so the vote table's nature could not be cross-checked
against the minutes and every vote method is pinned as unknown, with
the follow-up tracked under Issue #706.  The three FY2025 settlements
(市第128号〜市第130号) were certified unanimously in this session and
are pinned as approved; their fiscal records are registered later
under the Issue #706 update cycle.  FY2025 expenses were granted to
factions only (100,000 yen per member per month); every row's
breakdown sum and balance arithmetic was verified against the official
summary PDF before registration, including the Japanese Communist
Party faction, whose printed spending exceeds its grant plus interest
and whose printed returned amount is 0.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "kochi-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "kochi_city_assembly_sources.json"
ASM = "jp-local-392014-assembly-2023"
SESSION = f"{ASM}-session-2026-09"
CATEGORIES = ["調査研究費", "研修費", "要請・陳情活動費", "会議費", "資料作成費",
              "資料購入費", "広報広聴費", "人件費", "事務諸費"]
FACTION_COUNTS = {
    "自由民主党・無所属の会": 13,
    "高知市議会公明党": 6,
    "市民クラブ": 6,
    "日本共産党高知市議団": 5,
    "参政党": 1,
    "さきがけ高知": 1,
}
# proposal_number -> (for, against) for the nine divided items
DIVIDED = {
    "市第107号": (25, 6),
    "市第109号": (25, 6),
    "市議第19号": (19, 12),
    "市議第20号": (19, 12),
    "市議第21号": (19, 12),
    "市議第22号": (18, 13),
    "市議第23号": (13, 18),
    "市議第24号": (12, 19),
    "市議第25号": (13, 18),
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def validate(schema_name, records):
    schema = load_schema(schema_name)
    for record in records:
        jsonschema.validate(record, schema)


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    records = catalog["records"]
    assert len(records) == 7
    ids = [r["id"] for r in records]
    assert len(set(ids)) == len(ids)
    for record in records:
        assert record["municipality_key"] == "kochi-city"
        assert record["url"].startswith("https://www.city.kochi.kochi.jp/")


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    validate("assembly.schema.json", records)
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-392014"
    assert record["name"] == "高知市議会"
    assert record["seat_count"] == 34
    assert record["term_start"] == "2023-05-02"
    assert record["term_end"] == "2027-05-01"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == FACTION_COUNTS
    # 32 sitting members (two seats vacant) including the chair
    assert sum(factions.values()) == 32


def test_session():
    records = load("sessions.json")
    assert len(records) == 1
    validate("session.schema.json", records)
    record = records[0]
    assert record["id"] == SESSION
    assert record["assembly_id"] == ASM
    assert record["name"] == "令和8年第514回定例会"
    assert record["start_date"] == "2026-09-08"
    assert record["end_date"] == "2026-09-30"
    assert record["session_type"] == "regular"


def test_proposals():
    records = load("proposals.json")
    assert len(records) == 38
    validate("proposal.schema.json", records)
    by_number = {r["proposal_number"]: r for r in records}
    assert len(by_number) == 38
    kinds = {}
    for r in records:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
        assert r["assembly_id"] == ASM
        assert r["session_id"] == SESSION
    assert kinds == {"budget": 5, "ordinance": 17, "other": 4,
                     "settlement": 3, "personnel": 2, "resolution": 7}
    assert sum(1 for r in records if r["submitted_by"] == "executive") == 29
    assert sum(1 for r in records if r["submitted_by"] == "member") == 9
    outcomes = {}
    for r in records:
        outcomes[r["outcome"]] = outcomes.get(r["outcome"], 0) + 1
    assert outcomes == {"approved": 35, "rejected": 3}
    for number in ("市議第23号", "市議第24号", "市議第25号"):
        assert by_number[number]["outcome"] == "rejected"
    # The three FY2025 settlements were certified in this session.
    for number in ("市第128号", "市第129号", "市第130号"):
        assert by_number[number]["kind"] == "settlement"
        assert by_number[number]["outcome"] == "approved"
        assert by_number[number]["related_fiscal_record_ids"] == []
    # Submitted/decided dates pinned from the official session pages.
    assert by_number["市第105号"]["submitted_at"] == "2026-09-08"
    assert by_number["市第131号"]["submitted_at"] == "2026-09-11"
    assert by_number["市第131号"]["decided_at"] == "2026-09-11"
    assert by_number["市議第17号"]["submitted_at"] == "2026-09-11"
    assert by_number["市議第17号"]["decided_at"] == "2026-09-11"
    assert by_number["市議第18号"]["submitted_at"] == "2026-09-17"
    assert by_number["市第132号"]["submitted_at"] == "2026-09-30"
    for number in ("市議第19号", "市議第20号", "市議第21号", "市議第22号",
                   "市議第23号", "市議第24号", "市議第25号"):
        assert by_number[number]["submitted_at"] is None
    decided = {r["decided_at"] for r in records}
    assert decided == {"2026-09-11", "2026-09-30"}


def test_votes_all_items_method_unknown():
    proposals = {r["id"]: r for r in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 38
    validate("vote.schema.json", votes)
    for vote in votes:
        proposal = proposals[vote["proposal_id"]]
        # Minutes cross-check is pending (minutes not yet published),
        # so the table's nature is not asserted and method stays unknown.
        assert vote["method"] == "unknown"
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]


def test_divided_votes_member_level():
    proposals = {r["proposal_number"]: r for r in load("proposals.json")}
    votes = {v["proposal_id"]: v for v in load("votes.json")}
    divided_ids = set()
    for number, (for_count, against_count) in DIVIDED.items():
        vote = votes[proposals[number]["id"]]
        divided_ids.add(vote["id"])
        assert vote["member_vote_availability"] == "published"
        assert vote["totals"] == {"for": for_count, "against": against_count,
                                  "abstained": 0, "absent": 0}
        assert len(vote["member_votes"]) == 31
        counted_for = sum(1 for m in vote["member_votes"] if m["position"] == "for")
        counted_against = sum(
            1 for m in vote["member_votes"] if m["position"] == "against")
        assert (counted_for, counted_against) == (for_count, against_count)
        names = {m["member_name"] for m in vote["member_votes"]}
        # The chair does not vote and is excluded from member_votes.
        assert "清水おさむ" not in names
        assert len(names) == 31
    others = [v for v in votes.values() if v["id"] not in divided_ids]
    assert len(others) == 29
    for vote in others:
        # Unanimous items are not in the published table; never restored.
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None


def test_divided_vote_spot_checks():
    proposals = {r["proposal_number"]: r for r in load("proposals.json")}
    votes = {v["proposal_id"]: v for v in load("votes.json")}

    def positions(number):
        vote = votes[proposals[number]["id"]]
        return {m["member_name"]: m["position"] for m in vote["member_votes"]}

    p107 = positions("市第107号")
    assert p107["浜口佳寿子"] == "against"  # Japanese Communist Party
    assert p107["伴武澄"] == "against"  # さきがけ高知
    assert p107["野村栄一"] == "for"  # 参政党
    assert p107["竹村邦夫"] == "for"
    p19 = positions("市議第19号")
    assert p19["竹村邦夫"] == "against"  # LDP bloc opposed the opinion paper
    assert p19["山根堂宏"] == "for"
    assert p19["伴武澄"] == "for"
    p22 = positions("市議第22号")
    assert p22["野村栄一"] == "against"
    assert p22["伴武澄"] == "for"
    p24 = positions("市議第24号")
    assert p24["岡﨑豊"] == "for"  # 市民クラブ sponsored the opinion paper
    assert p24["岡田はるか"] == "for"
    assert p24["高木妙"] == "against"


def test_faction_votes_derived_from_member_votes():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 54  # 9 divided items x 6 factions
    validate("faction_vote.schema.json", faction_votes)
    votes = {v["id"]: v for v in load("votes.json")}
    grouped = {}
    for fv in faction_votes:
        grouped.setdefault(fv["vote_id"], []).append(fv)
    assert len(grouped) == 9
    for vote_id, rows in grouped.items():
        vote = votes[vote_id]
        assert vote["member_vote_availability"] == "published"
        assert len(rows) == 6
        assert sum(r["for_count"] for r in rows) == vote["totals"]["for"]
        assert sum(r["against_count"] for r in rows) == vote["totals"]["against"]
        # member_count excludes the chair for the LDP bloc only
        assert sum(r["member_count"] for r in rows) == 31
        for row in rows:
            assert row["for_count"] + row["against_count"] == row["member_count"]
            expected = "for" if row["against_count"] == 0 else "against"
            assert row["position"] == expected


def test_expenses():
    records = load("political_activity_expenses.json")
    assert len(records) == 6
    validate("political_activity_expense.schema.json", records)
    total_granted = total_spent = total_returned = 0
    for record in records:
        assert record["assembly_id"] == ASM
        assert record["fiscal_year"] == 2025
        assert record["recipient_type"] == "faction"
        assert record["receipt_access"] == "online"
        assert [b["category"] for b in record["breakdown"]] == CATEGORIES
        assert sum(b["amount_yen"] for b in record["breakdown"]) == record["spent_yen"]
        total_granted += record["granted_yen"]
        total_spent += record["spent_yen"]
        total_returned += record["returned_yen"]
    # Printed column totals of the official summary.
    assert total_granted == 40400000
    assert total_spent == 28747674
    assert total_returned == 12239932
    by_name = {r["recipient_name"]: r for r in records}
    jimin = by_name["自由民主党・無所属の会"]
    assert jimin["granted_yen"] == 16600000  # 14 members x 10 months + 13 x 2
    assert jimin["granted_yen"] + 6281 - jimin["spent_yen"] == jimin["returned_yen"]
    kyosan = by_name["日本共産党高知市議団"]
    assert kyosan["granted_yen"] == 7000000  # 6 members x 10 months + 5 x 2
    # Spending exceeds grant + interest; the printed return is 0.
    assert kyosan["spent_yen"] == 7573793
    assert kyosan["returned_yen"] == 0
    for name in ("市民クラブ", "高知市議会公明党"):
        assert by_name[name]["granted_yen"] == 7200000  # 6 members x 12 months
    for name in ("さきがけ高知", "参政党高知市議団"):
        assert by_name[name]["granted_yen"] == 1200000  # 1 member x 12 months


def test_inspection_trips_empty():
    assert load("inspection_trips.json") == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    validate("evidence_packet.schema.json", packets)


def test_disclosure_profile():
    records = load("disclosure_profiles.json")
    assert len(records) == 1
    validate("disclosure_profile.schema.json", records)
    items = {i["item"]: i for i in records[0]["items"]}
    assert len(items) == 12
    assert items["member_roster"]["availability"] == "published"
    assert items["faction_composition"]["availability"] == "published"
    assert items["committee_composition"]["availability"] == "unknown"
    assert items["proposals_and_results"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["member_votes"]["availability"] == "published"
    assert "9件" in items["member_votes"]["note"]
    assert items["political_activity_expense_reports"]["availability"] == "published"
    assert items["political_activity_expense_receipts"]["availability"] == "published"
    assert items["inspection_trip_reports"]["availability"] == "unknown"
    assert items["meeting_minutes"]["availability"] == "published"
    assert "未公表" in items["meeting_minutes"]["note"]
    assert items["session_broadcast"]["availability"] == "published"
    assert items["petition_results"]["availability"] == "published"


def test_evidence_packets():
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    validate("evidence_packet.schema.json", assembly_packets)
    packet = assembly_packets[0]
    assert packet["subject_id"] == ASM
    assert any("#706" in q for q in packet["open_questions"])

    pv_packets = load("proposal_vote_evidence_packets.json")
    assert len(pv_packets) == 38
    validate("evidence_packet.schema.json", pv_packets)
    proposals = load("proposals.json")
    assert {p["subject_id"] for p in pv_packets} == {p["id"] for p in proposals}

    exp_packets = load("expense_evidence_packets.json")
    assert len(exp_packets) == 6
    validate("evidence_packet.schema.json", exp_packets)
    expenses = load("political_activity_expenses.json")
    assert {p["subject_id"] for p in exp_packets} == {e["id"] for e in expenses}
