"""Issue #1138: Matsuyama City assembly (cluster 22 stage 4) checks.

Pins the counts and cross-checks for the Matsuyama City Council data
taken from the Reiwa 8 4th regular session (令和8年第4回定例会,
2026-09-04 to 2026-09-30), the first September session of the
assembly elected in April 2026 (43 seats), and the FY2025 political
activity expense summary published by the council.  The published
vote table (議案等議員別表決結果一覧表) gives every voting member's
mark (○/×/退/欠) for all 23 items; the chair does not vote.  The
minutes cross-check for the vote table's nature could not be
completed (the Reiwa 8 4th session minutes are published roughly
two months after the session), so every vote method is pinned as
unknown with the follow-up tracked under Issue #706.  The two
FY2025 settlements were continued (継続審査) in this session, so
their proposals and votes are pinned as pending.  FY2025 expenses
were granted to the previous term's members; every row's arithmetic
and the printed column totals were verified against the official
summary PDF before registration.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "matsuyama-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "matsuyama_city_assembly_sources.json"
ASM = "jp-local-382019-assembly-2026"
SESSION = f"{ASM}-session-2026-09"
CATEGORIES = ["調査研究費", "研修費", "広報費", "広聴費", "要請・陳情等活動費",
              "会議費", "資料作成費", "資料購入費", "人件費", "事務所費"]
FACTION_COUNTS = {
    "自由民主党議員団": 12,
    "公明党議員団": 7,
    "新政まつやま": 7,
    "新風まつやまチェンジアクション": 5,
    "参政・保守の会": 3,
    "日本共産党議員団": 2,
    "国民・民社クラブ": 2,
    "キズナ松山": 1,
    "非武装中立ともに社会党": 1,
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
    ids = [entry["id"] for entry in records]
    assert len(ids) == len(set(ids))
    assert all(
        entry["municipality_key"] == "matsuyama-city" for entry in records
    )
    assert len(records) == 6


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-382019"
    assert record["name"] == "松山市議会"
    # Current seat count is 43; the reduction to 41 applies from
    # the 2030 general election.
    assert record["seat_count"] == 43
    assert record["term_start"] == "2026-05-25"
    assert record["term_end"] == "2030-05-24"
    by_name = {f["name"]: f["member_count"] for f in record["factions"]}
    assert by_name == FACTION_COUNTS
    # 40 voting members; the chair (大塚啓史) is not counted in any
    # faction and does not vote, and two seats were vacant at the
    # September session.
    assert sum(by_name.values()) == 40
    assert len(record["committees"]) == 6


def test_sessions():
    sessions = load("sessions.json")
    validate("session.schema.json", sessions)
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION
    assert session["name"] == "令和8年第4回定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-04"
    assert session["end_date"] == "2026-09-30"


def test_proposals():
    proposals = load("proposals.json")
    validate("proposal.schema.json", proposals)
    assert len(proposals) == 23
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "settlement": 2,
        "budget": 1,
        "ordinance": 1,
        "other": 11,
        "personnel": 4,
        "petition": 4,
    }
    assert sum(1 for p in proposals if p["submitted_by"] == "executive") == 19
    assert (
        sum(1 for p in proposals if p["submitted_by"] == "resident_petition")
        == 4
    )
    assert all(p["session_id"] == SESSION for p in proposals)
    assert sum(1 for p in proposals if p["outcome"] == "approved") == 19
    assert sum(1 for p in proposals if p["outcome"] == "pending") == 2
    assert sum(1 for p in proposals if p["outcome"] == "withdrawn") == 1
    assert sum(1 for p in proposals if p["outcome"] == "rejected") == 1
    by_number = {p["proposal_number"]: p for p in proposals}
    # Both FY2025 settlements were continued, not certified.
    for number in ("認定第1号", "認定第2号"):
        assert by_number[number]["outcome"] == "pending"
        assert by_number[number]["decided_at"] is None
    # Petition 3's withdrawal was approved on 2026-09-10; the other
    # items were decided on 2026-09-30.
    assert by_number["請願第3号"]["outcome"] == "withdrawn"
    assert by_number["請願第3号"]["decided_at"] == "2026-09-10"
    assert by_number["請願第5号"]["outcome"] == "rejected"
    assert by_number["議案第96号"]["kind"] == "budget"
    assert by_number["議案第96号"]["decided_at"] == "2026-09-30"


def test_votes():
    votes = load("votes.json")
    validate("vote.schema.json", votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 23
    assert {v["proposal_id"] for v in votes} == set(proposals)
    for vote in votes:
        prop = proposals[vote["proposal_id"]]
        assert vote["member_vote_availability"] == "published"
        # The minutes cross-check is unfinished, so the nature of
        # the vote table is not asserted: method unknown.
        assert vote["method"] == "unknown"
        # Every item publishes all 40 voting members' marks.
        assert len(vote["member_votes"]) == 40
        counts = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for m in vote["member_votes"]:
            counts[m["position"]] += 1
        assert vote["totals"] == counts
        # The chair (大塚啓史) never appears in the member votes.
        assert all(
            m["member_name"] != "大塚啓史" for m in vote["member_votes"]
        )
        if prop["outcome"] == "pending":
            assert vote["outcome"] == "pending"
            assert vote["vote_date"] == "2026-09-30"
        elif prop["outcome"] == "withdrawn":
            # Approving the withdrawal is itself an approval.
            assert vote["outcome"] == "approved"
            assert vote["vote_date"] == prop["decided_at"]
        else:
            assert vote["outcome"] == prop["outcome"]
            assert vote["vote_date"] == prop["decided_at"]


def test_divided_votes():
    proposals = {p["proposal_number"]: p for p in load("proposals.json")}
    votes = {v["proposal_id"]: v for v in load("votes.json")}

    def vote_of(number):
        return votes[proposals[number]["id"]]

    def names(number, position):
        return {
            m["member_name"] for m in vote_of(number)["member_votes"]
            if m["position"] == position
        }

    # The supplementary budget passed 37-3; the two JCP members and
    # 梶原時義 (非武装中立ともに社会党) opposed.
    assert vote_of("議案第96号")["totals"] == {
        "for": 37, "against": 3, "abstained": 0, "absent": 0,
    }
    assert names("議案第96号", "against") == {"小崎愛子", "杉村千栄", "梶原時義"}
    # Bills 97 and 98 passed 38-2 with only the JCP members opposed.
    for number in ("議案第97号", "議案第98号"):
        assert vote_of(number)["totals"] == {
            "for": 38, "against": 2, "abstained": 0, "absent": 0,
        }
        assert names(number, "against") == {"小崎愛子", "杉村千栄"}
    # Petition 3's withdrawal was approved 39-0 with 渡部克彦 absent.
    assert vote_of("請願第3号")["totals"] == {
        "for": 39, "against": 0, "abstained": 0, "absent": 1,
    }
    assert names("請願第3号", "absent") == {"渡部克彦"}
    # Petition 5 was rejected 2-35; only 土井田学 and 武田陽介 of
    # 新風まつやまチェンジアクション supported it, and the faction's
    # other three members left their seats (退席).
    assert vote_of("請願第5号")["totals"] == {
        "for": 2, "against": 35, "abstained": 3, "absent": 0,
    }
    assert names("請願第5号", "for") == {"土井田学", "武田陽介"}
    assert names("請願第5号", "abstained") == {"渡邉啓之", "清水義郎", "田中エリナ"}
    # The continued settlements show all 40 members in favour of
    # continuation in the published table.
    for number in ("認定第1号", "認定第2号"):
        assert vote_of(number)["totals"] == {
            "for": 40, "against": 0, "abstained": 0, "absent": 0,
        }


def test_faction_votes():
    faction_votes = load("faction_votes.json")
    validate("faction_vote.schema.json", faction_votes)
    votes = {v["id"]: v for v in load("votes.json")}
    assert len(faction_votes) == 23 * 9
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert set(by_vote) == set(votes)
    for vote in votes.values():
        groups = by_vote[vote["id"]]
        assert {g["faction_name"] for g in groups} == set(FACTION_COUNTS)
        for g in groups:
            assert g["member_count"] == FACTION_COUNTS[g["faction_name"]]
        assert sum(g["for_count"] for g in groups) == vote["totals"]["for"]
        assert (
            sum(g["against_count"] for g in groups)
            == vote["totals"]["against"]
        )


def test_expenses():
    expenses = load("political_activity_expenses.json")
    validate("political_activity_expense.schema.json", expenses)
    # All 43 members of the previous term received individual
    # grants of 1,224,000 yen (102,000 yen per month).
    assert len(expenses) == 43
    assert all(r["fiscal_year"] == 2025 for r in expenses)
    assert all(r["receipt_access"] == "online" for r in expenses)
    assert all(r["report_status"] == "published" for r in expenses)
    assert all(r["recipient_type"] == "member" for r in expenses)
    assert all(r["granted_yen"] == 1224000 for r in expenses)
    for record in expenses:
        assert [i["category"] for i in record["breakdown"]] == CATEGORIES
        assert (
            sum(i["amount_yen"] for i in record["breakdown"])
            == record["spent_yen"]
        ), record["recipient_name"]
        assert record["returned_yen"] >= 0
    by_name = {r["recipient_name"]: r for r in expenses}
    # Spot checks against the printed summary, including interest:
    # 田中エリナ's balance of 42,556 yen includes 685 yen interest.
    assert by_name["田中エリナ"]["spent_yen"] == 1182129
    assert by_name["田中エリナ"]["returned_yen"] == 42556
    # The largest overspend is 土井田学's; returns are printed as 0
    # whenever spending exceeds the grant plus interest.
    assert by_name["土井田学"]["spent_yen"] == 1916617
    assert by_name["土井田学"]["returned_yen"] == 0
    over = [r for r in expenses if r["returned_yen"] == 0]
    assert len(over) == 18
    assert by_name["田坂信一"]["spent_yen"] == 385212
    assert by_name["田坂信一"]["returned_yen"] == 839759
    # Printed totals across all 43 recipients.
    assert sum(r["granted_yen"] for r in expenses) == 52632000
    assert sum(r["spent_yen"] for r in expenses) == 46131083
    assert sum(r["returned_yen"] for r in expenses) == 8474800


def test_inspection_trips():
    trips = load("inspection_trips.json")
    validate("inspection_trip.schema.json", trips)
    # No official publication of the council's own committee
    # inspection reports could be confirmed; the gap is recorded
    # in the disclosure profile and the inspection evidence packet.
    assert trips == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    assert packets[0]["subject_id"] == ASM


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    validate("disclosure_profile.schema.json", profiles)
    assert len(profiles) == 1
    assert profiles[0]["as_of"] == "2026-11-29"
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["committee_composition"]["availability"] == "unknown"
    assert (
        items["political_activity_expense_reports"]["granularity"]
        == "member"
    )
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "published"
    )
    assert items["meeting_minutes"]["availability"] == "published"
    assert items["inspection_trip_reports"]["availability"] == "unknown"
    assert items["petition_results"]["availability"] == "published"


def test_evidence_packets():
    packets = []
    for name in (
        "assembly_evidence_packets.json",
        "proposal_vote_evidence_packets.json",
        "expense_evidence_packets.json",
        "inspection_evidence_packets.json",
    ):
        packets.extend(load(name))
    validate("evidence_packet.schema.json", packets)
    assert len(packets) == 68
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 23
    assert all(p["subject_type"] == "proposal" for p in vote_packets)
    # Only the two pending settlements keep an open question (the
    # December session conclusion, tracked under Issue #706).
    pending = [p for p in vote_packets if p["open_questions"]]
    assert len(pending) == 2
    # The assembly packet keeps the open questions the primary
    # sources could not settle (the minutes cross-check, the
    # December settlement conclusions, the two vacant seats, and
    # the committee roster).
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    assert len(assembly_packets[0]["open_questions"]) == 4
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 43
    assert all(p["open_questions"] == [] for p in expense_packets)
