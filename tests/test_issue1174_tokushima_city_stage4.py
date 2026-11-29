"""Issue #1174: Tokushima City assembly (cluster 23 stage 4) checks.

Pins the counts and cross-checks for the Tokushima City Council data
taken from the Reiwa 8 3rd regular session (令和8年第3回定例会,
2026-09-03 to 2026-09-18) and the FY2025 political activity expenses
published per member and per delivery period.  The published vote
table (議決結果一覧) gives every member's mark (○/×/欠/退/除/／) for
all 34 decided items; the chair (佐々木昌也) is marked ／ throughout
and does not vote.  The minutes cross-check for the vote table's
nature could not be completed (the session's minutes are not yet in
the VOICES search system as of 2026-11-29), so every vote method is
pinned as unknown with the follow-up tracked under Issue #706.  The
14 FY2025 settlements were referred to settlement review committees
and continued (閉会中継続審査), so they are pinned as pending with
no vote records (the table publishes no marks for them); their bill
numbers are bracketed by the table's printed neighbours (97/98 and
105-107) and the mayor's press-release ordering, to be confirmed
against the December session's table under Issue #706.  FY2025
expenses were granted to individual members in two delivery periods
(630,000 yen for Apr-Dec and 210,000 yen for Jan-Mar); every row's
arithmetic (grant + interest - spending = printed balance) was
verified against the official reports before registration.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "tokushima-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "tokushima_city_assembly_sources.json"
ASM = "jp-local-362018-assembly-2023"
SESSION = f"{ASM}-session-2026-09"
CATEGORIES = ["調査研究費", "研修費", "広報費", "広聴費", "要請・陳情活動費",
              "会議費", "資料作成費", "資料購入費", "人件費", "事務所費"]
FACTION_COUNTS = {
    "公明党徳島市議団": 5,
    "日本共産党徳島市議団": 4,
    "朋友会": 3,
    "自由民主党徳島市議団": 3,
    "誠和会": 2,
    "徳島活性会議": 2,
    "新未来とくしま": 2,
    "自由民主党市民の会": 2,
    "新政会": 2,
    "無所属の会": 2,
    "無所属": 3,
}
# Printed deposit interest per expense record id suffix, in yen; the
# schema has no interest field, so the amounts live in the evidence
# packets and are pinned here for the balance identity check.
INTEREST = {
    1: 612, 2: 510, 3: 448, 4: 395, 5: 1393, 6: 1371, 7: 465, 8: 397,
    9: 433, 10: 765, 11: 91, 12: 417, 13: 436, 14: 0, 15: 407, 16: 0,
    17: 35, 18: 86, 19: 466, 20: 352, 21: 867, 22: 0, 23: 324, 24: 245,
    25: 305, 26: 417, 27: 0, 28: 53, 29: 211, 30: 479,
    31: 654, 32: 552, 33: 507, 34: 447, 35: 1579, 36: 560, 37: 204,
    38: 572, 39: 118, 40: 818, 41: 130, 42: 430, 43: 551, 44: 0,
    45: 452, 46: 0, 47: 33, 48: 47, 49: 463, 50: 216, 51: 962, 52: 0,
    53: 0, 54: 386, 55: 348, 56: 552, 57: 0, 58: 20, 59: 39, 60: 552,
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
        entry["municipality_key"] == "tokushima-city" for entry in records
    )
    assert len(records) == 12


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-362018"
    assert record["name"] == "徳島市議会"
    assert record["seat_count"] == 30
    assert record["term_start"] == "2023-05-02"
    assert record["term_end"] == "2027-05-01"
    by_name = {f["name"]: f["member_count"] for f in record["factions"]}
    assert by_name == FACTION_COUNTS
    # Session-time composition per council newsletter No. 193; the
    # chair is counted inside his faction (徳島活性会議), and the
    # post-session change (本田泰広 to unaffiliated, per the
    # 2026-10-19 officer roster) is not reflected here.
    assert sum(by_name.values()) == 30
    assert len(record["committees"]) == 5


def test_sessions():
    sessions = load("sessions.json")
    validate("session.schema.json", sessions)
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION
    assert session["name"] == "令和8年第3回定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-03"
    assert session["end_date"] == "2026-09-18"


def test_proposals():
    proposals = load("proposals.json")
    validate("proposal.schema.json", proposals)
    assert len(proposals) == 48
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 4,
        "ordinance": 20,
        "settlement": 14,
        "other": 6,
        "personnel": 3,
        "resolution": 1,
    }
    assert sum(1 for p in proposals if p["submitted_by"] == "executive") == 46
    assert sum(1 for p in proposals if p["submitted_by"] == "member") == 1
    assert sum(1 for p in proposals if p["submitted_by"] == "other") == 1
    assert all(p["session_id"] == SESSION for p in proposals)
    assert sum(1 for p in proposals if p["outcome"] == "approved") == 25
    assert sum(1 for p in proposals if p["outcome"] == "rejected") == 9
    assert sum(1 for p in proposals if p["outcome"] == "pending") == 14
    by_number = {p["proposal_number"]: p for p in proposals}
    # The nine facility-fee ordinance bills were all rejected.
    for n in (81, 82, 85, 86, 87, 91, 92, 93, 94):
        assert by_number[f"議案第{n}号"]["outcome"] == "rejected"
        assert by_number[f"議案第{n}号"]["decided_at"] == "2026-09-18"
    # All 14 FY2025 settlements are pending (continued review); the
    # enterprise accounts are 99-104 and the general/special
    # accounts 108-115 by the bracketing recorded in the packets.
    for n in list(range(99, 105)) + list(range(108, 116)):
        assert by_number[f"議案第{n}号"]["outcome"] == "pending"
        assert by_number[f"議案第{n}号"]["decided_at"] is None
        assert by_number[f"議案第{n}号"]["kind"] == "settlement"
    # The three personnel consultations were added and approved on
    # the final day, as was the member-submitted censure resolution.
    for n in ("諮問第4号", "諮問第5号", "諮問第6号", "議員提出議案第7号"):
        assert by_number[n]["submitted_at"] == "2026-09-18"
        assert by_number[n]["outcome"] == "approved"
    # The Reiwa 6 reconsideration item was already under committee
    # review; only its continued closed-session review was decided,
    # and its original submission date is not published.
    assert by_number["令和6年再議第1号"]["submitted_at"] is None
    assert by_number["令和6年再議第1号"]["outcome"] == "approved"


def test_votes():
    votes = load("votes.json")
    validate("vote.schema.json", votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 34
    # Votes exist exactly for the decided proposals; the pending
    # settlements have none (no marks are published for them).
    decided = {pid for pid, p in proposals.items() if p["outcome"] != "pending"}
    assert {v["proposal_id"] for v in votes} == decided
    for vote in votes:
        prop = proposals[vote["proposal_id"]]
        assert vote["member_vote_availability"] == "published"
        # The minutes cross-check is unfinished, so the nature of
        # the vote table is not asserted: method unknown.
        assert vote["method"] == "unknown"
        # Every item publishes all 29 voting members' marks (the
        # chair is marked ／ and never appears in the member votes).
        assert len(vote["member_votes"]) == 29
        counts = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for m in vote["member_votes"]:
            counts[m["position"]] += 1
        assert vote["totals"] == counts
        assert all(m["member_name"] != "佐々木昌也" for m in vote["member_votes"])
        assert vote["outcome"] == prop["outcome"]
        assert vote["vote_date"] == "2026-09-18"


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

    # The censure resolution passed 17-12 by recorded vote (council
    # newsletter No. 193); the continued review of the Reiwa 6
    # reconsideration item passed by the same split.
    for number in ("議員提出議案第7号", "令和6年再議第1号"):
        assert vote_of(number)["totals"] == {
            "for": 17, "against": 12, "abstained": 0, "absent": 0,
        }
    # Eight of the nine rejected fee bills fell 12-17; the zoo bill
    # (議案第87号) fell 8-21.
    for n in (81, 82, 85, 86, 91, 92, 93, 94):
        assert vote_of(f"議案第{n}号")["totals"] == {
            "for": 12, "against": 17, "abstained": 0, "absent": 0,
        }
    assert vote_of("議案第87号")["totals"] == {
        "for": 8, "against": 21, "abstained": 0, "absent": 0,
    }
    # The four JCP members opposed the censure; on 議案第81号 the
    # against side is the same 17 members recorded in the
    # newsletter's faction table cross-check.
    assert {"船越智子", "古田美知代", "平岡保人", "加戸真実子"} <= names(
        "議員提出議案第7号", "against"
    )
    # All other decided items were unanimous among voting members.
    divided = {"議員提出議案第7号", "令和6年再議第1号"} | {
        f"議案第{n}号" for n in (81, 82, 85, 86, 87, 91, 92, 93, 94)
    }
    for number, prop in proposals.items():
        if prop["outcome"] == "pending" or number in divided:
            continue
        assert vote_of(number)["totals"] == {
            "for": 29, "against": 0, "abstained": 0, "absent": 0,
        }, number


def test_faction_votes():
    faction_votes = load("faction_votes.json")
    validate("faction_vote.schema.json", faction_votes)
    votes = {v["id"]: v for v in load("votes.json")}
    assert len(faction_votes) == 34 * 11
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
    # 徳島活性会議 has two members including the chair, so only one
    # of them ever votes; on the censure he voted for.
    proposals = {p["proposal_number"]: p for p in load("proposals.json")}
    by_proposal = {v["proposal_id"]: v for v in load("votes.json")}
    censure = by_proposal[proposals["議員提出議案第7号"]["id"]]
    group = next(
        g for g in by_vote[censure["id"]] if g["faction_name"] == "徳島活性会議"
    )
    assert group["member_count"] == 2
    assert group["for_count"] == 1
    assert group["position"] == "for"


def test_expenses():
    expenses = load("political_activity_expenses.json")
    validate("political_activity_expense.schema.json", expenses)
    # 30 members x 2 delivery periods, matching the official
    # publication unit (one report PDF per member per period).
    assert len(expenses) == 60
    assert all(r["fiscal_year"] == 2025 for r in expenses)
    assert all(r["receipt_access"] == "not_published" for r in expenses)
    assert all(r["report_status"] == "published" for r in expenses)
    assert all(r["recipient_type"] == "member" for r in expenses)
    for record in expenses:
        seq = int(record["id"].rsplit("-", 1)[1])
        grant = 630000 if seq <= 30 else 210000
        assert record["granted_yen"] == grant
        assert [i["category"] for i in record["breakdown"]] == CATEGORIES
        assert (
            sum(i["amount_yen"] for i in record["breakdown"])
            == record["spent_yen"]
        ), record["recipient_name"]
        # Printed balance = grant + deposit interest - spending,
        # floored at zero (one overspend; see below).
        assert record["returned_yen"] == max(
            grant + INTEREST[seq] - record["spent_yen"], 0
        ), record["recipient_name"]
    by_key = {(r["recipient_name"], r["granted_yen"]): r for r in expenses}
    # 美馬秀夫's first-period spending (684,542 yen) exceeds the
    # grant with no interest, and the printed balance is 0 yen.
    assert by_key[("美馬秀夫", 630000)]["spent_yen"] == 684542
    assert by_key[("美馬秀夫", 630000)]["returned_yen"] == 0
    # Zero-spending reports return the grant plus interest in full.
    assert by_key[("須見矩明", 630000)]["spent_yen"] == 0
    assert by_key[("須見矩明", 630000)]["returned_yen"] == 630436
    assert by_key[("多田秀", 210000)]["returned_yen"] == 210962
    # Printed totals across all 60 reports.  The spending total
    # matches the independently compiled FY2025 aggregate for the
    # council (7,776,008 yen); the balance total exceeds a naive
    # grant-minus-spending figure by the deposit interest
    # (23,172 yen) and the floored overspend (54,542 yen).
    assert sum(r["granted_yen"] for r in expenses) == 25200000
    assert sum(r["spent_yen"] for r in expenses) == 7776008
    assert sum(r["returned_yen"] for r in expenses) == 17501706
    assert sum(INTEREST.values()) == 23172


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
    assert items["committee_composition"]["availability"] == "published"
    assert items["committee_composition"]["granularity"] == "member"
    assert (
        items["political_activity_expense_reports"]["granularity"]
        == "member"
    )
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "not_published"
    )
    assert items["meeting_minutes"]["availability"] == "published"
    assert items["inspection_trip_reports"]["availability"] == "unknown"
    assert items["petition_results"]["availability"] == "unknown"
    assert items["session_broadcast"]["availability"] == "published"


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
    assert len(packets) == 110
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 48
    assert all(p["subject_type"] == "proposal" for p in vote_packets)
    # Only the 14 pending settlements keep open questions (the
    # December session conclusion and the bill-number confirmation,
    # tracked under Issue #706).
    pending = [p for p in vote_packets if p["open_questions"]]
    assert len(pending) == 14
    assert all(len(p["open_questions"]) == 2 for p in pending)
    # The assembly packet keeps the open questions the primary
    # sources could not settle (the minutes cross-check, the
    # December settlement conclusions, the settlement bill numbers,
    # and the timing of the post-session faction change).
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    assert len(assembly_packets[0]["open_questions"]) == 4
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 60
    assert all(p["open_questions"] == [] for p in expense_packets)
