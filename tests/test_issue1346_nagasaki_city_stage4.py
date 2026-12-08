"""Issue #1346: Nagasaki City assembly (cluster 34 stage 4) checks.

Pins the counts and cross-checks for the Nagasaki City Council data
taken from the Reiwa 8 February regular session (令和8年2月定例会,
2026-02-18 to 2026-03-12, which decided the FY2026 initial budget)
and the Reiwa 8 September regular session (令和8年9月定例会,
2026-09-01 to 2026-09-18).  The council publishes member-level
votes for every item in the "賛否の状況" table (〇 for, × against,
欠 absent, 除 recused, － left seat; the chair does not take part in
the vote, so the chair column is normally blank).  All 73 decided
items in the two sessions carry a published member-level table, so
every vote is member_vote_availability=published.  The voting
method could not be cross-checked against the plenary minutes
(the minutes search system rate-limited the check with HTTP 429),
so every vote is method=unknown, tracked in #706.  The two FY2025
enterprise settlements (第87号・第88号議案) were submitted in the
September session, continued, and certified on 2026-12-07, the
opening day of the December session; they are registered under
the September session with no vote record (their member-level
votes appear in the December session table, outside this stage's
scope).  Political activity expenses are granted to each member
at 150,000 yen per month, and the FY2025 reports are published
per member online (receipts included), so all 39 members are
registered and arithmetically verified.  Committee inspection
reports are not published independently, so inspection_trips
is empty.
"""

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "nagasaki-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "nagasaki_city_assembly_sources.json"
ASM = "jp-local-422010-assembly-2023"
CHAIR = "岩永敏博"
FACTION_MEMBERS = {
    "市民クラブ": {"池田章子", "五輪清隆", "井上重久", "梅原和喜", "木森俊也",
                   "中里泰則", "中山大", "野口達也", "山口たかゆき", "山谷よしひろ"},
    "自民創生": {"相川和彦", "浅田真五", "岩永敏博", "梅元建治", "柿田正",
                 "澤㔟みずき", "竹田雄亮", "山﨑猛", "山下巌記", "吉原孝"},
    "新政ミライ": {"阿部のぞみ", "平たけし", "高橋佳子", "武次良治", "都留かすみ",
                   "平野剛", "毎熊政直", "森きょうへい", "山口まさよし"},
    "公明党": {"永尾春文", "林広文", "久八寸志", "福澤照充", "向山宗子", "山本信幸"},
    "日本共産党": {"大石ふみき", "中西敦信"},
    "ながさき次世代の党": {"梅本けいすけ"},
    "明政クラブ": {"筒井正興"},
}
ALL_MEMBERS = set().union(*FACTION_MEMBERS.values())
FACTION_OF = {m: f for f, ms in FACTION_MEMBERS.items() for m in ms}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def catalog_ids():
    ids = set()
    for path in (ROOT / "data" / "catalog").glob("*.json"):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for record in doc.get("records", []):
            if isinstance(record, dict) and record.get("id"):
                ids.add(record["id"])
    return ids


def session_key(proposal):
    parts = proposal["session_id"].rsplit("-", 2)
    return parts[-2] + "-" + parts[-1]


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    assert catalog["version"] == "0.1.0"
    assert len(catalog["records"]) == 53
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "nagasaki-city" for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 40
    assert record["term_start"] == "2023-05-02"
    assert record["term_end"] == "2027-05-01"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {n: len(m) for n, m in FACTION_MEMBERS.items()}
    # 39 sitting members against 40 seats (one vacancy).
    assert sum(factions.values()) == 39
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
        by_id[session["id"]] = session
    feb = by_id[f"{ASM}-session-2026-02"]
    assert (feb["start_date"], feb["end_date"]) == ("2026-02-18", "2026-03-12")
    assert feb["name"] == "令和8年2月定例会"
    sep = by_id[f"{ASM}-session-2026-09"]
    assert (sep["start_date"], sep["end_date"]) == ("2026-09-01", "2026-09-18")
    assert sep["name"] == "令和8年9月定例会"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 75
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    feb = [p for p in proposals if session_key(p) == "2026-02"]
    sep = [p for p in proposals if session_key(p) == "2026-09"]
    assert len(feb) == 50
    assert len(sep) == 25
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 75}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {"budget": 28, "ordinance": 23, "other": 18,
                     "personnel": 4, "settlement": 2}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    # FY2025 enterprise settlements: submitted in September, continued,
    # and certified on 2026-12-07 in the December session.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 2
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-12-07"
               for p in settlements)
    assert {p["proposal_number"] for p in settlements} == {"第87号議案", "第88号議案"}
    # FY2026 initial budget.
    budget = by_number[("2026-02", "第13号議案")]
    assert budget["kind"] == "budget" and budget["outcome"] == "approved"
    assert budget["title"] == "令和8年度長崎市一般会計予算"
    assert budget["decided_at"] == "2026-03-12"
    # The one early decision: 第6号議案 on 2026-02-24.
    early = by_number[("2026-02", "第6号議案")]
    assert early["decided_at"] == "2026-02-24"
    # Additional submissions carry no fabricated submission date.
    for key in [("2026-02", "第48号議案"), ("2026-02", "第51号議案"),
                ("2026-09", "第104号議案"), ("2026-09", "第105号議案")]:
        assert by_number[key]["submitted_at"] is None
    # The report requiring approval is registered as a proposal.
    report = by_number[("2026-02", "第2号報告")]
    assert report["kind"] == "other" and report["outcome"] == "approved"
    assert all(p["submitted_by"] == "executive" for p in proposals)


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 73
    # Every proposal except the two continued settlements has a vote.
    voted = {v["proposal_id"] for v in votes}
    unvoted = set(proposals) - voted
    assert {proposals[i]["proposal_number"] for i in unvoted} == \
        {"第87号議案", "第88号議案"}
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        # Minutes could not be cross-checked (HTTP 429), so the
        # method stays unknown for every vote.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "published"
        members = [mv["member_name"] for mv in vote["member_votes"]]
        key = (session_key(proposal), proposal["proposal_number"])
        if key == ("2026-02", "第34号議案"):
            # The chair's column carries a printed 〇 only for this
            # item; it is registered exactly as published.
            assert set(members) == ALL_MEMBERS
        else:
            assert CHAIR not in members
            assert set(members) == ALL_MEMBERS - {CHAIR}
        totals = vote["totals"]
        for position in ("for", "against", "abstained", "absent"):
            assert totals[position] == sum(
                1 for mv in vote["member_votes"] if mv["position"] == position)
    by_number = {(session_key(proposals[v["proposal_id"]]),
                  proposals[v["proposal_id"]]["proposal_number"]): v
                 for v in votes}
    # FY2026 general-account budget: 32 for, 5 against, 1 absent.
    budget_vote = by_number[("2026-02", "第13号議案")]
    assert budget_vote["totals"] == {"for": 32, "against": 5,
                                     "abstained": 0, "absent": 1}
    # All 23 September votes were unanimous among the 38 voting members.
    sep_votes = [v for k, v in by_number.items() if k[0] == "2026-09"]
    assert len(sep_votes) == 23
    assert all(v["totals"] == {"for": 38, "against": 0,
                                "abstained": 0, "absent": 0}
               for v in sep_votes)
    # All six absences in February belong to 相川和彦.
    absent = [mv["member_name"] for v in votes for mv in v["member_votes"]
              if mv["position"] == "absent"]
    assert len(absent) == 6 and set(absent) == {"相川和彦"}


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 73 * 7
    by_vote = {}
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 73
    sizes = {n: len(m) for n, m in FACTION_MEMBERS.items()}
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        assert vote["member_vote_availability"] == "published"
        assert {r["faction_name"] for r in records} == set(FACTION_MEMBERS)
        for r in records:
            # member_count includes the chair for 自民創生.
            assert r["member_count"] == sizes[r["faction_name"]]
            exp_for = sum(1 for mv in vote["member_votes"]
                          if FACTION_OF[mv["member_name"]] == r["faction_name"]
                          and mv["position"] == "for")
            exp_against = sum(1 for mv in vote["member_votes"]
                              if FACTION_OF[mv["member_name"]] == r["faction_name"]
                              and mv["position"] == "against")
            assert (r["for_count"], r["against_count"]) == (exp_for, exp_against)
            if exp_for > 0 and exp_against > 0:
                position = "split"
            elif exp_against == 0:
                position = "for"
            else:
                position = "against"
            assert r["position"] == position
        assert sum(r["for_count"] for r in records) == vote["totals"]["for"]
        assert sum(r["against_count"] for r in records) == vote["totals"]["against"]


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 39
    assert {e["recipient_name"] for e in expenses} == ALL_MEMBERS
    total_granted = 0
    total_spent = 0
    for e in expenses:
        jsonschema.validate(e, load_schema("political_activity_expense.schema.json"))
        assert e["fiscal_year"] == 2025
        assert e["recipient_type"] == "member"
        assert e["report_status"] == "published"
        assert e["receipt_access"] == "online"
        assert set(e["sources"]) <= catalog_ids()
        breakdown_sum = sum(b["amount_yen"] for b in e["breakdown"])
        assert breakdown_sum == e["spent_yen"], e["recipient_name"]
        assert e["granted_yen"] - e["spent_yen"] == e["returned_yen"], \
            e["recipient_name"]
        total_granted += e["granted_yen"]
        total_spent += e["spent_yen"]
    # 150,000 yen per member per month, 39 members, 12 months.
    assert total_granted == 39 * 150000 * 12
    assert 0 < total_spent < total_granted


def test_trips_empty():
    # No independent committee inspection reports are published.
    assert load("inspection_trips.json") == []


def test_packets_and_profile():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 73
    for packet in packets:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    assert len(assembly_packets[0]["open_questions"]) == 3
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 39
    expense_ids = {e["id"] for e in load("political_activity_expenses.json")}
    assert {p["subject_id"] for p in expense_packets} == expense_ids
    for packet in expense_packets:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
        assert packet["subject_type"] == "political_activity_expense"
    trip_packets = load("inspection_evidence_packets.json")
    assert len(trip_packets) == 1
    assert trip_packets[0]["open_questions"]
    profile = load("disclosure_profiles.json")
    assert len(profile) == 1
    jsonschema.validate(profile[0], load_schema("disclosure_profile.schema.json"))
    items = {i["item"]: i for i in profile[0]["items"]}
    assert items["member_votes"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_reports"]["availability"] == \
        "published"
    assert "月額15万円" in items["political_activity_expense_reports"]["note"]
    assert items["political_activity_expense_receipts"]["availability"] == \
        "published"
    assert items["inspection_trip_reports"]["availability"] == "not_published"
