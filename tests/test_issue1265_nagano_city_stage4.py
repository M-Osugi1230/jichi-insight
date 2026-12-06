"""Issue #1265: Nagano City assembly (cluster 29 stage 4) checks.

Pins the counts and cross-checks for the Nagano City Council data
taken from the Reiwa 8 March regular session (令和8年3月定例会,
2026-02-25 to 2026-03-23, which decided the FY2026 initial budget)
and the Reiwa 8 September regular session (令和8年9月定例会,
2026-09-03 to 2026-10-01, which handled the FY2025 settlements).
The city publishes a member-level vote table (議員別賛否一覧) only
for the items where the vote split: 15 items in March and 7 in
September.  The minutes (会議録, ssp.kaigiroku.net tenant 189) were
cross-checked for every decided item: plenary votes are taken by
push-button (賛成・反対ボタン), and the published table presents
the resulting positions on the items themselves (for petitions,
〇 means in favour of adoption even though the committees had
reported non-adoption), so split items are registered as
method=recorded with the marks as printed.  Items decided without
objection (the reconsideration of Reiwa 7 proposal No. 158, the
settlement special committee setup, the vice-chair resignation and
similar) are method=voice per the minutes; the three union/council
elections were held by nomination (指名推選) and the vice-chair
election by secret ballot (26-9, published in the minutes), so
those four are method=other with outcome not_assessable.  The
chair (若林祥) is shown as "/" in the table and is excluded from
member votes.  Both FY2025 settlement items (認定第1号・第2号)
were certified on 2026-09-30, so nothing is pending.  Requests
(陳情) are only reported, never voted, and are not registered.
Political activity expenses are granted to factions (including
one-member factions) at 85,000 yen per member per month; all nine
FY2025 recipient units were arithmetically verified against the
official income/expense reports (granted + interest - spent =
balance).  小泉一真's report is a half-year report submitted on
2025-09-30 whose spending exceeds his income by 76,325 yen; it is
registered as printed with returned_yen 0.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "nagano-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "nagano_city_assembly_sources.json"
ASM = "jp-local-202011-assembly-2023"
CHAIR = "若林祥"
FACTION_COUNTS = {
    "長野市議会新友会": 18,
    "公明党長野市議員団": 5,
    "日本共産党長野市会議員団": 4,
    "改革ながの市民ネット": 3,
    "次世代長野": 3,
    "無所属": 3,
}
FACTION_MEMBERS = {
    "長野市議会新友会": {
        "小泉栄正", "寺沢さゆり", "西沢利一", "若林祥", "市川和彦", "松田光平",
        "和田一成", "加藤英夫", "桜井篤", "青木敏明", "宮崎治夫", "北沢哲也",
        "手塚秀樹", "金沢敦志", "箱山正一", "西脇かおる", "本木晋", "山岸晃",
    },
    "公明党長野市議員団": {"堀内伸悟", "松井英雄", "清水美加子", "藤澤紀子", "浅川徹"},
    "日本共産党長野市会議員団": {"滝沢真一", "黒沢清一", "阿出川希", "佐藤高志"},
    "改革ながの市民ネット": {"鈴木洋一", "東方みゆき", "原ようこ"},
    "次世代長野": {"和田凌弥", "内藤武道", "木村けいた"},
    "無所属": {"倉野立人", "山﨑裕子", "山﨑昭夫"},
}
ALL_MEMBERS = set().union(*FACTION_MEMBERS.values())
# Official FY2025 expense figures: (granted, interest, spent, returned).
EXPENSES = {
    "長野市議会新友会": (17765000, 13472, 14288991, 3489481),
    "公明党長野市議員団": (5100000, 2811, 4144411, 958400),
    "日本共産党長野市会議員団": (4675000, 2494, 4328481, 349013),
    "改革ながの市民ネット": (3060000, 1556, 3058625, 2931),
    "次世代長野": (2465000, 2201, 1756131, 711070),
    "倉野立人": (1020000, 1081, 602229, 418852),
    "小泉一真": (510000, 623, 586948, 0),
    "山﨑裕子": (1020000, 1356, 285073, 736283),
    "山﨑昭夫": (1020000, 2668, 679747, 342921),
}
DIVIDED_TOTALS = {
    ("2026-03", "議案第1号"): (30, 5), ("2026-03", "議案第2号"): (30, 5),
    ("2026-03", "議案第12号"): (30, 5), ("2026-03", "議案第21号"): (34, 1),
    ("2026-03", "議案第29号"): (30, 5), ("2026-03", "議案第30号"): (30, 5),
    ("2026-03", "議案第31号"): (30, 5), ("2026-03", "議案第33号"): (30, 5),
    ("2026-03", "議案第45号"): (30, 5), ("2026-03", "議案第52号"): (34, 1),
    ("2026-03", "議案第53号"): (34, 1), ("2026-03", "議案第54号"): (34, 1),
    ("2026-03", "議案第1号修正案"): (5, 30),
    ("2026-03", "請願第1号"): (6, 29), ("2026-03", "請願第2号"): (6, 29),
    ("2026-09", "議案第79号"): (30, 5), ("2026-09", "議案第87号"): (34, 1),
    ("2026-09", "議案第96号"): (30, 5), ("2026-09", "議案第103号"): (27, 5),
    ("2026-09", "認定第1号"): (30, 5),
    ("2026-09", "請願第6号"): (9, 26), ("2026-09", "請願第7号"): (8, 27),
}
VOICE = {("2026-03", "令和7年議案第158号"), ("2026-09", "議会第5号"),
         ("2026-09", "議会第7号"), ("2026-09", "議会第8号"),
         ("2026-09", "議会第12号"), ("2026-09", "議会第13号")}
ELECTIONS = {("2026-09", "議会第9号"), ("2026-09", "議会第10号"),
             ("2026-09", "議会第11号"), ("2026-09", "議会第14号")}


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
    assert len(catalog["records"]) == 23
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "nagano-city" for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 36
    assert record["term_start"] == "2023-10-01"
    assert record["term_end"] == "2027-09-30"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == FACTION_COUNTS
    assert sum(factions.values()) == 36
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {s["id"]: s for s in sessions}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
    march = by_id[f"{ASM}-session-2026-03"]
    assert (march["start_date"], march["end_date"]) == ("2026-02-25", "2026-03-23")
    sept = by_id[f"{ASM}-session-2026-09"]
    assert (sept["start_date"], sept["end_date"]) == ("2026-09-03", "2026-10-01")


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 109
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    march = [p for p in proposals if p["session_id"].endswith("2026-03")]
    sept = [p for p in proposals if p["session_id"].endswith("2026-09")]
    assert len(march) == 67
    assert len(sept) == 42
    # Nothing is pending: both FY2025 settlement items were certified.
    assert all(p["outcome"] != "pending" for p in proposals)
    outcomes = {}
    for p in proposals:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 100, "rejected": 5, "not_assessable": 4}
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {"budget": 28, "ordinance": 28, "other": 35, "personnel": 7,
                     "resolution": 2, "amendment": 1, "petition": 6, "settlement": 2}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    for n in ("認定第1号", "認定第2号"):
        p = by_number[("2026-09", n)]
        assert p["kind"] == "settlement"
        assert p["outcome"] == "approved"
        assert p["decided_at"] == "2026-09-30"
    amendment = by_number[("2026-03", "議案第1号修正案")]
    assert amendment["outcome"] == "rejected"
    assert amendment["parent_proposal_id"] == by_number[("2026-03", "議案第1号")]["id"]
    assert by_number[("2026-03", "令和7年議案第158号")]["decided_at"] == "2026-02-25"
    assert by_number[("2026-09", "議案第103号")]["decided_at"] == "2026-10-01"


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 109
    published = 0
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        key = (session_key(proposal), proposal["proposal_number"])
        if key in DIVIDED_TOTALS:
            published += 1
            assert vote["member_vote_availability"] == "published"
            assert vote["method"] == "recorded"
            members = {m["member_name"]: m["position"] for m in vote["member_votes"]}
            assert CHAIR not in members
            assert set(members) == ALL_MEMBERS - {CHAIR}
            totals = vote["totals"]
            assert (totals["for"], totals["against"]) == DIVIDED_TOTALS[key]
            assert totals["for"] == sum(1 for v in members.values() if v == "for")
            assert totals["against"] == sum(1 for v in members.values() if v == "against")
            # Excused members are excluded from the totals.
            excused = sum(1 for v in members.values() if v == "excused")
            assert totals["for"] + totals["against"] + totals["abstained"] \
                + totals["absent"] + excused == 35
        else:
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
            if key in VOICE:
                assert vote["method"] == "voice"
            elif key in ELECTIONS:
                assert vote["method"] == "other"
                assert vote["outcome"] == "not_assessable"
            else:
                assert vote["method"] == "recorded"
    assert published == 22
    # Proposal No. 103 (auditor appointment): two excused, one absent.
    p103 = next(p for p in proposals.values()
                if p["proposal_number"] == "議案第103号")
    v103 = next(v for v in votes if v["proposal_id"] == p103["id"])
    members = {m["member_name"]: m["position"] for m in v103["member_votes"]}
    assert members["宮崎治夫"] == "excused"
    assert members["堀内伸悟"] == "excused"
    assert members["木村けいた"] == "absent"
    assert v103["totals"] == {"for": 27, "against": 5, "abstained": 0, "absent": 1}


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 22 * 6
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert fv["faction_name"] in FACTION_COUNTS
        # member_count covers every faction member, chair included.
        assert fv["member_count"] == FACTION_COUNTS[fv["faction_name"]]
        assert set(fv["sources"]) <= catalog_ids()
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 22
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        members = {m["member_name"]: m["position"] for m in vote["member_votes"]}
        assert {r["faction_name"] for r in records} == set(FACTION_COUNTS)
        for r in records:
            names = FACTION_MEMBERS[r["faction_name"]] - {CHAIR}
            exp_for = sum(1 for n in names if members[n] == "for")
            exp_against = sum(1 for n in names if members[n] == "against")
            assert (r["for_count"], r["against_count"]) == (exp_for, exp_against)
            expected = "split" if exp_for and exp_against else \
                ("for" if exp_against == 0 else "against")
            assert r["position"] == expected
        assert sum(r["for_count"] for r in records) == vote["totals"]["for"]
        assert sum(r["against_count"] for r in records) == vote["totals"]["against"]


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 9
    seen = {}
    for expense in expenses:
        jsonschema.validate(expense, load_schema("political_activity_expense.schema.json"))
        assert expense["fiscal_year"] == 2025
        assert expense["assembly_id"] == ASM
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        granted, interest, spent, returned = EXPENSES[expense["recipient_name"]]
        actual = (expense["granted_yen"], expense["spent_yen"], expense["returned_yen"])
        assert actual == (granted, spent, returned)
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == spent
        assert len(expense["breakdown"]) == 8
        if expense["recipient_name"] == "小泉一真":
            # Half-year report; spending exceeds income by 76,325 yen.
            assert spent - (granted + interest) == 76325
            assert expense["recipient_type"] == "member"
        else:
            assert granted + interest - spent == returned
        seen[expense["recipient_name"]] = expense
    assert set(seen) == set(EXPENSES)
    assert sum(e["granted_yen"] for e in expenses) == 36635000
    assert sum(e["spent_yen"] for e in expenses) == 29730636
    assert sum(e["returned_yen"] for e in expenses) == 7008951
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert len(members) == 4


def test_inspection_trips():
    assert load("inspection_trips.json") == []


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    profile = profiles[0]
    jsonschema.validate(profile, load_schema("disclosure_profile.schema.json"))
    items = {i["item"]: i for i in profile["items"]}
    assert items["member_votes"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_reports"]["availability"] == "published"
    assert items["political_activity_expense_receipts"]["availability"] == "published"
    assert items["petition_results"]["availability"] == "published"
    assert items["session_broadcast"]["availability"] == "unknown"


def test_evidence_packets():
    proposals = load("proposals.json")
    expenses = load("political_activity_expenses.json")
    pv = load("proposal_vote_evidence_packets.json")
    assert {p["subject_id"] for p in pv} == {p["id"] for p in proposals}
    ep = load("expense_evidence_packets.json")
    assert {p["subject_id"] for p in ep} == {e["id"] for e in expenses}
    ap = load("assembly_evidence_packets.json")
    assert len(ap) == 1 and ap[0]["subject_id"] == ASM
    ip = load("inspection_evidence_packets.json")
    assert len(ip) == 1 and ip[0]["subject_id"] == ASM
    known = catalog_ids()
    for packet in pv + ep + ap + ip:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= known
