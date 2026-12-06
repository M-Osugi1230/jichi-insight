"""Issue #1303: Nara City assembly (cluster 31 stage 4) checks.

Pins the counts and cross-checks for the Nara City Council data
taken from the Reiwa 8 March regular session (令和8年3月定例会,
2026-02-27 to 2026-03-26, which decided the FY2026 initial budget)
and the Reiwa 8 September regular session (令和8年9月定例会,
2026-09-03 to 2026-09-30, which decided the FY2025 settlements).
The council publishes a member-level vote table (議決結果・賛否
一覧表): items with a split vote carry per-member marks (○ for,
× against, 欠 absent), unanimous items are shown as 全会一致,
and the chair is shown with a diagonal line because the chair
does not vote.  The plenary minutes were cross-checked for every
voting day: items put to a button vote (賛成または反対のボタン
を押す電子表決) are registered as method=recorded with the marks
as printed; items decided by the chair asking for objections
(異議なし) are method=voice.  議案第48・49号 and 諮問第1〜4号
were decided without objection on 2026-02-27 yet the published
table prints marks for them (all for, one absent), so the marks
are registered as printed with method=voice.  議案第16号 and
議案第23号 were approved as amended: the committee amendment
was button-voted and the remainder of the original was approved
without objection, so each carries two vote records distinguished
by item_scope.  議案第94号 was likewise approved as amended on
2026-02-27 with a single button vote on the committee amendment
(item_scope=委員会による修正案).  報告第27号 (FY2025 general
account settlement) was REJECTED (不認定) on 2026-09-30 by a
15-23 button vote after the committee reported non-certification;
the other nine FY2025 settlements were certified, so no
settlement is pending.  The chair changed between the sessions:
大西淳文 in March, 八尾俊宏 in September; the chair is excluded
from member votes in both.  Political activity expenses for
FY2025 are published in two parts because of the July 2025
election: April-July (previous council) and August-March
(current council).  Delivery is mixed: 公明党奈良市議会議員団
and 日本共産党奈良市会議員団 are granted as factions, every
other faction's members and the independents are granted
individually at 70,000 yen per member per month.  All 58
published units were verified arithmetically (breakdown sum =
spent; granted - spent = returned, with overspends absorbed by
the recipient printed as returned=0 where the original report
so states).
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "nara-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "nara_city_assembly_sources.json"
ASM = "jp-local-292010-assembly-2025"
MAR_CHAIR = "大西淳文"
SEP_CHAIR = "八尾俊宏"
FACTION_MEMBERS = {
    "自由民主党": {"森田一成", "井久保裕也", "植村佳史", "八尾俊宏", "太田晃司", "道端孝治"},
    "公明党奈良市議会議員団": {
        "九里雄二", "宮池明", "山口寛", "田畑日佐恵", "真鍋弘美", "早田哲朗"
    },
    "日本維新の会奈良市議団": {
        "栁田昌孝", "北邨翔平", "中川康", "木下修平", "佐野和則", "大西淳文"
    },
    "日本共産党奈良市会議員団": {"山口裕司", "白川健太郎", "山本直子", "北村拓哉"},
    "自民党・無所属の会": {"横井雄一", "榎本博一", "鍵田美智子", "塚本勝"},
    "市民ひろば": {"阪本美知子", "柿本元気", "樋口清二郎"},
    "未来の会": {"岡本誠至", "下村千恵", "階戸幸一"},
    "無所属": {
        "尾崎暢子", "松尾浩司", "江川友梨", "内藤智司", "松下幸治", "へずまりゅう", "松石聖一"
    },
}
ALL_MEMBERS = set().union(*FACTION_MEMBERS.values())
# Published per-member totals: (session, number, scope) -> (for, against, absent)
PUBLISHED_TOTALS = {
    ("2026-03", "議案第94号", "委員会による修正案"): (23, 14, 1),
    ("2026-03", "議案第16号", "委員会による修正部分"): (29, 9, 0),
    ("2026-03", "議案第23号", "委員会による修正部分"): (32, 6, 0),
    ("2026-03", "議案第17号", None): (34, 4, 0),
    ("2026-03", "議案第19号", None): (34, 4, 0),
    ("2026-03", "議案第21号", None): (34, 4, 0),
    ("2026-03", "議案第28号", None): (34, 4, 0),
    ("2026-03", "議案第31号", None): (34, 4, 0),
    ("2026-03", "議案第36号", None): (34, 4, 0),
    ("2026-03", "議会議案第2号", None): (29, 9, 0),
    ("2026-03", "議会議案第4号", None): (31, 7, 0),
    ("2026-03", "請願第1号", None): (29, 8, 1),
    ("2026-03", "請願第2号", None): (23, 14, 1),
    ("2026-03", "議案第48号", None): (37, 0, 1),
    ("2026-03", "議案第49号", None): (37, 0, 1),
    ("2026-03", "諮問第1号", None): (37, 0, 1),
    ("2026-03", "諮問第2号", None): (37, 0, 1),
    ("2026-03", "諮問第3号", None): (37, 0, 1),
    ("2026-03", "諮問第4号", None): (37, 0, 1),
    ("2026-09", "報告第27号", None): (15, 23, 0),
    ("2026-09", "報告第28号", None): (34, 4, 0),
    ("2026-09", "報告第30号", None): (34, 4, 0),
    ("2026-09", "報告第32号", None): (34, 4, 0),
    ("2026-09", "議案第89号", None): (34, 4, 0),
    ("2026-09", "議案第93号", None): (23, 15, 0),
    ("2026-09", "議案第95号", None): (34, 4, 0),
    ("2026-09", "議案第113号", None): (36, 2, 0),
    ("2026-09", "議会議案第6号", None): (21, 17, 0),
}
RECORDED_KEYS = {
    ("2026-03", "議案第94号", "委員会による修正案"),
    ("2026-03", "議案第16号", "委員会による修正部分"),
    ("2026-03", "議案第23号", "委員会による修正部分"),
    ("2026-03", "議案第17号", None), ("2026-03", "議案第19号", None),
    ("2026-03", "議案第21号", None), ("2026-03", "議案第28号", None),
    ("2026-03", "議案第31号", None), ("2026-03", "議案第36号", None),
    ("2026-03", "議会議案第2号", None), ("2026-03", "議会議案第4号", None),
    ("2026-03", "請願第1号", None), ("2026-03", "請願第2号", None),
    ("2026-09", "報告第27号", None), ("2026-09", "報告第28号", None),
    ("2026-09", "報告第30号", None), ("2026-09", "報告第32号", None),
    ("2026-09", "議案第89号", None), ("2026-09", "議案第93号", None),
    ("2026-09", "議案第95号", None), ("2026-09", "議案第113号", None),
    ("2026-09", "議会議案第6号", None),
}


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
    assert len(catalog["records"]) == 80
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "nara-city" for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 39
    assert record["term_start"] == "2025-07-31"
    assert record["term_end"] == "2029-07-30"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {n: len(m) for n, m in FACTION_MEMBERS.items()}
    assert sum(factions.values()) == 39
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {s["id"]: s for s in sessions}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
    mar = by_id[f"{ASM}-session-2026-03"]
    assert (mar["start_date"], mar["end_date"]) == ("2026-02-27", "2026-03-26")
    assert mar["name"] == "令和8年3月定例会"
    sept = by_id[f"{ASM}-session-2026-09"]
    assert (sept["start_date"], sept["end_date"]) == ("2026-09-03", "2026-09-30")
    assert sept["name"] == "令和8年9月定例会"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 133
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    mar = [p for p in proposals if p["session_id"].endswith("2026-03")]
    sept = [p for p in proposals if p["session_id"].endswith("2026-09")]
    assert len(mar) == 74
    assert len(sept) == 59
    # No settlement is pending: nine certified, one rejected.
    assert all(p["outcome"] != "pending" for p in proposals)
    outcomes = {}
    for p in proposals:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 102, "approved_with_amendment": 3,
                        "rejected": 1, "not_assessable": 27}
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {"budget": 24, "ordinance": 25, "settlement": 10,
                     "other": 54, "personnel": 13, "resolution": 5,
                     "petition": 2}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    settlements = [p for p in sept if p["kind"] == "settlement"]
    assert len(settlements) == 10
    gen = by_number[("2026-09", "報告第27号")]
    assert gen["outcome"] == "rejected"
    assert gen["decided_at"] == "2026-09-30"
    others = [p for p in settlements if p["proposal_number"] != "報告第27号"]
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-09-30"
               for p in others)
    # 議案第47号 does not exist in either official table (missing number).
    assert ("2026-03", "議案第47号") not in by_number
    for key in [("2026-03", "議案第16号"), ("2026-03", "議案第23号"),
                ("2026-03", "議案第94号")]:
        assert by_number[key]["outcome"] == "approved_with_amendment"


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 108
    methods = {}
    published = 0
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        expected = proposal["outcome"]
        if expected == "approved_with_amendment":
            expected = "approved"
        assert vote["outcome"] == expected
        assert vote["vote_date"] == proposal["decided_at"]
        methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        key = (session_key(proposal), proposal["proposal_number"],
               vote["item_scope"])
        chair = MAR_CHAIR if key[0] == "2026-03" else SEP_CHAIR
        if key in PUBLISHED_TOTALS:
            published += 1
            assert vote["member_vote_availability"] == "published"
            assert vote["method"] == \
                ("recorded" if key in RECORDED_KEYS else "voice")
            members = {m["member_name"]: m["position"]
                       for m in vote["member_votes"]}
            assert chair not in members
            assert set(members) == ALL_MEMBERS - {chair}
            totals = vote["totals"]
            exp = PUBLISHED_TOTALS[key]
            assert (totals["for"], totals["against"], totals["absent"]) == exp
            assert totals["for"] == sum(
                1 for v in members.values() if v == "for")
            assert totals["against"] == sum(
                1 for v in members.values() if v == "against")
            assert totals["absent"] == sum(
                1 for v in members.values() if v == "absent")
            assert totals["abstained"] == 0
        else:
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
            assert vote["method"] == "voice"
    assert published == 28
    assert methods == {"recorded": 22, "voice": 86}
    # Reports (報告) carry no vote record.
    voted = {v["proposal_id"] for v in votes}
    reports = [p for p in proposals.values()
               if p["proposal_number"].startswith("報告")
               and p["kind"] != "settlement"]
    assert all(p["id"] not in voted for p in reports)
    assert len(reports) == 27


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 28 * 8
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 28
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        chair = MAR_CHAIR if session_key(proposal) == "2026-03" else SEP_CHAIR
        members = {m["member_name"]: m["position"]
                   for m in vote["member_votes"]}
        assert {r["faction_name"] for r in records} == set(FACTION_MEMBERS)
        for r in records:
            # member_count covers every faction member, chair included.
            assert r["member_count"] == len(FACTION_MEMBERS[r["faction_name"]])
            names = FACTION_MEMBERS[r["faction_name"]] - {chair}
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
    assert len(expenses) == 58
    total_granted = total_spent = total_returned = 0
    for expense in expenses:
        jsonschema.validate(
            expense, load_schema("political_activity_expense.schema.json"))
        assert expense["fiscal_year"] == 2025
        assert expense["assembly_id"] == ASM
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        assert len(expense["breakdown"]) == 10
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == \
            expense["spent_yen"]
        if expense["granted_yen"] >= expense["spent_yen"]:
            assert expense["granted_yen"] - expense["spent_yen"] == \
                expense["returned_yen"]
        else:
            # Overspend absorbed by the recipient; the printed
            # balance (returned) is 0 in the original report.
            assert expense["returned_yen"] == 0
        total_granted += expense["granted_yen"]
        total_spent += expense["spent_yen"]
        total_returned += expense["returned_yen"]
    by_type = {}
    for e in expenses:
        by_type[e["recipient_type"]] = by_type.get(e["recipient_type"], 0) + 1
    assert by_type == {"faction": 4, "member": 54}
    print("expense totals:", total_granted, total_spent, total_returned)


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
