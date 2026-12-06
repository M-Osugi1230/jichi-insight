"""Issue #1285: Otsu City assembly (cluster 30 stage 4) checks.

Pins the counts and cross-checks for the Otsu City Council data
taken from the Reiwa 8 February regular session (令和8年2月通常会議,
2026-02-19 to 2026-03-25, which decided the FY2026 initial budget)
and the Reiwa 8 September regular session (令和8年9月通常会議,
2026-09-01 to 2026-10-19, which certified the FY2025 settlements).
Otsu is a year-round-session council; the February and September
通常会議 are the meeting units inside the annual session.  The city
publishes a member-level vote table (賛否の公表) for the items where
the vote split: 27 items in February, one item (議案第30号) at the
May 18 convocation session, and 22 items in September.  For February
and May the minutes were cross-checked: plenary votes are taken by
electronic vote (電子採決, members press the for button), and the
published table presents those positions on the items themselves,
so split items are registered as method=recorded with the marks as
printed; items decided without objection are method=voice per the
minutes; the three personnel items were decided by electronic vote
37-0 per the minutes but are outside the published table, so only
their totals are registered.  議案第30号 was kept under committee
review on 2026-03-25 (the 20-17 vote on the continuation motion is
not a vote on the item itself and is not registered) and was
rejected 6-31 at the 2026-05-18 convocation session.  議案第16号
was approved as amended: the member-submitted amendment (全部修正)
was voted first (26-11) and the original item itself was not voted
separately, so its vote record carries totals=null.  For September
the minutes were not yet published on the minutes system as of
2026-12-06, so every September vote is method=unknown (the marks
are still registered from the published table) pending
confirmation once the minutes appear.  The chair is shown as "/"
in the tables and is excluded from member votes (草野聖地 in
February/May, 川口正徳 in September, after the chair resigned at
the May convocation session).  All thirteen FY2025 settlement
items were certified on 2026-10-19, so nothing is pending.
Political activity expenses are granted to factions at 70,000 yen
per member per month; all seven FY2025 recipient factions were
arithmetically verified against the official income/expense
reports (breakdown sum = spent, granted - spent = returned).  The
four factions that filed no grant application (清正会・立志会・
平和と市民自治・廉正会) have no expense record, as the official
index page states.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "otsu-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "otsu_city_assembly_sources.json"
ASM = "jp-local-252018-assembly-2023"
FEB_CHAIR = "草野聖地"
SEP_CHAIR = "川口正徳"
SEP_FACTION_COUNTS = {
    "新和会": 7, "湖誠会": 7, "市民ネット21": 6,
    "大津市議会公明党議員団": 5, "日本共産党大津市会議員団": 4,
    "大津維新の会": 2, "協生会": 1, "清正会": 1, "平和と市民自治": 1,
    "立志会": 1, "廉正会": 1,
}
FEB_FACTION_MEMBERS = {
    "新和会": {"幸光正嗣", "八田憲児", "笠谷洋佑", "田中康博", "井元潔",
               "桒野靖七", "細川俊行", "細川力男"},
    "湖誠会": {"竹内照夫", "川口正徳", "葉月陽", "草野聖地", "竹内基二",
               "寺田英幸", "福永英晶"},
    "市民ネット21": {"草川肇", "田中知久", "嘉田修平", "奥村功", "日隈慈", "船本力"},
    "大津市議会公明党議員団": {"佐藤弘", "浜奥修利", "改田勝彦", "中田一子", "森脇謙一"},
    "日本共産党大津市会議員団": {"杉浦智子", "林まり", "柏木敬友子", "小島義雄"},
    "大津維新の会": {"寺谷吉寛", "原田優太"},
    "協生会": {"出町明美"},
    "清正会": {"谷祐治"},
    "地域政党滋賀・大津党の会": {"森川えりな"},
    "平和と市民自治": {"中川哲也"},
    "立志会": {"青山三四郎"},
    "廉正会": {"伴孝昭"},
}
SEP_FACTION_MEMBERS = {
    "新和会": {"幸光正嗣", "八田憲児", "井元潔", "笠谷洋佑", "桒野靖七",
               "田中康博", "細川力男"},
    "湖誠会": {"竹内照夫", "竹内基二", "葉月陽", "川口正徳", "草野聖地",
               "寺田英幸", "福永英晶"},
    "市民ネット21": {"草川肇", "田中知久", "嘉田修平", "奥村功", "日隈慈", "船本力"},
    "大津市議会公明党議員団": {"佐藤弘", "浜奥修利", "改田勝彦", "中田一子", "森脇謙一"},
    "日本共産党大津市会議員団": {"杉浦智子", "林まり", "柏木敬友子", "小島義雄"},
    "大津維新の会": {"寺谷吉寛", "原田優太"},
    "協生会": {"出町明美"},
    "清正会": {"谷祐治"},
    "平和と市民自治": {"中川哲也"},
    "立志会": {"青山三四郎"},
    "廉正会": {"伴孝昭"},
}
FEB_ALL = set().union(*FEB_FACTION_MEMBERS.values())
SEP_ALL = set().union(*SEP_FACTION_MEMBERS.values())
# Official FY2025 expense figures: (granted, spent, returned).
EXPENSES = {
    "新和会": (7490000, 6915003, 574997),
    "湖誠会": (5880000, 3193845, 2686155),
    "市民ネット21": (5040000, 4979885, 60115),
    "大津市議会公明党議員団": (4200000, 1502952, 2697048),
    "日本共産党大津市会議員団": (3360000, 3115807, 244193),
    "大津維新の会": (1540000, 450, 1539550),
    "協生会": (840000, 778875, 61125),
}
DIVIDED_TOTALS = {
    ("2026-02", "議案第3号"): (32, 5), ("2026-02", "議案第4号"): (32, 5),
    ("2026-02", "議案第37号"): (32, 5),
    ("2026-02", "議案第8号"): (33, 4), ("2026-02", "議案第12号"): (33, 4),
    ("2026-02", "議案第22号"): (33, 4), ("2026-02", "議案第39号"): (33, 4),
    ("2026-02", "議案第40号"): (33, 4), ("2026-02", "議案第60号"): (33, 4),
    ("2026-02", "議案第65号"): (33, 4), ("2026-02", "議案第68号"): (33, 4),
    ("2026-02", "議案第13号"): (36, 1),
    ("2026-02", "議案第16号修正案"): (26, 11),
    ("2026-02", "議案第23号"): (28, 9), ("2026-02", "議案第24号"): (28, 9),
    ("2026-02", "議案第25号"): (28, 9), ("2026-02", "議案第26号"): (28, 9),
    ("2026-02", "議案第30号"): (6, 31),
    ("2026-02", "会議案第1号"): (24, 13),
    ("2026-02", "請願第1号"): (5, 32), ("2026-02", "請願第2号"): (5, 32),
    ("2026-02", "請願第3号"): (6, 31), ("2026-02", "請願第4号"): (18, 19),
    ("2026-02", "意見書案第1号"): (5, 32), ("2026-02", "意見書案第3号"): (5, 32),
    ("2026-02", "意見書案第4号"): (5, 32), ("2026-02", "意見書案第5号"): (5, 32),
    ("2026-02", "意見書案第2号"): (6, 31),
    ("2026-09", "議案第94号"): (30, 5), ("2026-09", "議案第95号"): (30, 5),
    ("2026-09", "議案第99号"): (31, 4), ("2026-09", "議案第103号"): (31, 4),
    ("2026-09", "議案第104号"): (34, 1),
    ("2026-09", "議案第108号"): (31, 4), ("2026-09", "議案第109号"): (31, 4),
    ("2026-09", "議案第110号"): (31, 4), ("2026-09", "議案第111号"): (31, 4),
    ("2026-09", "議案第112号"): (31, 4), ("2026-09", "議案第113号"): (31, 4),
    ("2026-09", "議案第114号"): (31, 4), ("2026-09", "議案第115号"): (31, 4),
    ("2026-09", "請願第5号"): (5, 30), ("2026-09", "請願第6号"): (16, 19),
    ("2026-09", "意見書案第16号"): (20, 15), ("2026-09", "意見書案第17号"): (20, 15),
    ("2026-09", "意見書案第18号"): (19, 16),
    ("2026-09", "意見書案第19号"): (5, 30), ("2026-09", "意見書案第20号"): (5, 30),
    ("2026-09", "意見書案第21号"): (18, 17), ("2026-09", "意見書案第22号"): (18, 17),
}
FEB_PERSONNEL = {("2026-02", "議案第71号"), ("2026-02", "議案第72号"),
                 ("2026-02", "議案第73号")}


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
    assert len(catalog["records"]) == 25
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "otsu-city" for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 38
    assert record["term_start"] == "2023-05-01"
    assert record["term_end"] == "2027-04-30"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == SEP_FACTION_COUNTS
    # Current membership is 36 of 38 seats (two seats vacant).
    assert sum(factions.values()) == 36
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {s["id"]: s for s in sessions}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
    feb = by_id[f"{ASM}-session-2026-02"]
    assert (feb["start_date"], feb["end_date"]) == ("2026-02-19", "2026-03-25")
    sept = by_id[f"{ASM}-session-2026-09"]
    assert (sept["start_date"], sept["end_date"]) == ("2026-09-01", "2026-10-19")


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 138
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    feb = [p for p in proposals if p["session_id"].endswith("2026-02")]
    sept = [p for p in proposals if p["session_id"].endswith("2026-09")]
    assert len(feb) == 86
    assert len(sept) == 52
    # Nothing is pending: all FY2025 settlements were certified.
    assert all(p["outcome"] != "pending" for p in proposals)
    outcomes = {}
    for p in proposals:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 124, "rejected": 14}
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {"budget": 32, "ordinance": 60, "settlement": 13,
                     "other": 10, "personnel": 4, "resolution": 12,
                     "petition": 6, "amendment": 1}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    settlements = [p for p in sept if p["kind"] == "settlement"]
    assert len(settlements) == 13
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-10-19"
               for p in settlements)
    amendment = by_number[("2026-02", "議案第16号修正案")]
    assert amendment["kind"] == "amendment"
    assert amendment["outcome"] == "approved"
    assert amendment["parent_proposal_id"] == \
        by_number[("2026-02", "議案第16号")]["id"]
    no30 = by_number[("2026-02", "議案第30号")]
    assert no30["outcome"] == "rejected"
    assert no30["decided_at"] == "2026-05-18"
    assert by_number[("2026-09", "議案第129号")]["decided_at"] == "2026-10-05"
    kaigian6 = by_number[("2026-09", "会議案第6号")]
    assert kaigian6["submitted_by"] == "committee"
    assert kaigian6["submitted_at"] == "2026-09-01"


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 138
    published = 0
    methods = {}
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        key = (session_key(proposal), proposal["proposal_number"])
        if key in DIVIDED_TOTALS:
            published += 1
            assert vote["member_vote_availability"] == "published"
            members = {m["member_name"]: m["position"]
                       for m in vote["member_votes"]}
            if key[0] == "2026-02":
                assert vote["method"] == "recorded"
                assert FEB_CHAIR not in members
                assert set(members) == FEB_ALL - {FEB_CHAIR}
            else:
                # September minutes not yet published: method unknown.
                assert vote["method"] == "unknown"
                assert SEP_CHAIR not in members
                assert set(members) == SEP_ALL - {SEP_CHAIR}
            totals = vote["totals"]
            assert (totals["for"], totals["against"]) == DIVIDED_TOTALS[key]
            assert totals["for"] == sum(
                1 for v in members.values() if v == "for")
            assert totals["against"] == sum(
                1 for v in members.values() if v == "against")
            assert totals["for"] + totals["against"] == len(members)
        else:
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            if key in FEB_PERSONNEL:
                assert vote["method"] == "recorded"
                assert vote["totals"] == {"for": 37, "against": 0,
                                          "abstained": 0, "absent": 0}
            elif key == ("2026-02", "議案第16号"):
                # Approved as amended; the original was never voted.
                assert vote["method"] == "recorded"
                assert vote["totals"] is None
            elif key[0] == "2026-02":
                assert vote["method"] == "voice"
                assert vote["totals"] is None
            else:
                assert vote["method"] == "unknown"
                assert vote["totals"] is None
    assert published == 50
    assert methods == {"recorded": 32, "voice": 54, "unknown": 52}


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 28 * 12 + 22 * 11
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 50
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        if session_key(proposal) == "2026-02":
            faction_members, chair = FEB_FACTION_MEMBERS, FEB_CHAIR
        else:
            faction_members, chair = SEP_FACTION_MEMBERS, SEP_CHAIR
        counts = {n: len(m) for n, m in faction_members.items()}
        members = {m["member_name"]: m["position"]
                   for m in vote["member_votes"]}
        assert {r["faction_name"] for r in records} == set(counts)
        for r in records:
            # member_count covers every faction member, chair included.
            assert r["member_count"] == counts[r["faction_name"]]
            names = faction_members[r["faction_name"]] - {chair}
            exp_for = sum(1 for n in names if members[n] == "for")
            exp_against = sum(1 for n in names if members[n] == "against")
            assert (r["for_count"], r["against_count"]) == (exp_for, exp_against)
            expected = "split" if exp_for and exp_against else \
                ("for" if exp_against == 0 else "against")
            assert r["position"] == expected
        assert sum(r["for_count"] for r in records) == vote["totals"]["for"]
        assert sum(r["against_count"] for r in records) == \
            vote["totals"]["against"]


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 7
    seen = {}
    for expense in expenses:
        jsonschema.validate(
            expense, load_schema("political_activity_expense.schema.json"))
        assert expense["fiscal_year"] == 2025
        assert expense["assembly_id"] == ASM
        assert expense["recipient_type"] == "faction"
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        granted, spent, returned = EXPENSES[expense["recipient_name"]]
        actual = (expense["granted_yen"], expense["spent_yen"],
                  expense["returned_yen"])
        assert actual == (granted, spent, returned)
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == spent
        assert len(expense["breakdown"]) == 7
        assert granted - spent == returned
        seen[expense["recipient_name"]] = expense
    assert set(seen) == set(EXPENSES)
    assert sum(e["granted_yen"] for e in expenses) == 28350000
    assert sum(e["spent_yen"] for e in expenses) == 20486817
    assert sum(e["returned_yen"] for e in expenses) == 7863183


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
    assert items["political_activity_expense_reports"]["availability"] == \
        "published"
    assert items["political_activity_expense_receipts"]["availability"] == \
        "published"
    assert items["petition_results"]["availability"] == "published"
    assert items["session_broadcast"]["availability"] == "published"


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
