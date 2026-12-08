"""Issue #1317: Tottori City assembly (cluster 32 stage 4) checks.

Pins the counts and cross-checks for the Tottori City Council data
taken from the Reiwa 8 February regular session (令和8年2月定例会,
2026-02-18 to 2026-03-19, which decided the FY2026 initial budget)
and the Reiwa 8 September regular session (令和8年9月定例会,
2026-09-01 to 2026-10-05, which certified the FY2025 settlements).
The council publishes a member-level vote table for every voted
item (○ for, × against; the chair 星見健蔵 is shown as 議長 and
does not vote).  The February table is an image-only PDF, so the
marks were read by deterministic ink-cluster analysis (circle
glyphs are ~14-15 px wide, crosses ~8-9 px at 300 dpi) and the
split rows were cross-checked visually; the September table has a
text layer and was coordinate-parsed, with the member-bill page
verified visually.  The plenary minutes are published only through
the dbsr minutes search system, whose text could not be fetched
for this work, so the nature of each vote (standing / voice / ...)
could not be cross-checked against the minutes: every vote is
registered method=unknown with the marks as printed, tracked in
Issue #706 (the same treatment as Wakayama City in cluster 31).

The voting membership differs between the sessions.  The February
table has 30 columns (29 voting members): 柳大地 resigned on
2026-01-31.  The September table has 32 columns (31 voting
members), adding 大谷達也 and 加藤貴志.  Faction composition:
新生 11, 公明党 5, 未来ネット 4 (including 長坂則翁, who is in
both tables but no longer in the roster updated 2026-12-02),
共産党 3, 開政 2, 無所属 5 in February and 7 in September.
All five FY2025 settlements were certified on 2026-10-05, so no
settlement is pending.  Political activity expenses for FY2025
are granted per faction (5 factions) and per independent member
(6 members) at 360,000 yen per member per year (柳大地 received
300,000 yen for ten months up to his resignation); all 11 units
were verified arithmetically against the official summary table
(breakdown sum = spent; granted - spent = returned).
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "tottori-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "tottori_city_assembly_sources.json"
ASM = "jp-local-312011-assembly-2022"
CHAIR = "星見健蔵"
FEB_FACTION_MEMBERS = {
    "新生": {"西尾彰仁", "中山明保", "加藤茂樹", "吉野恭介", "星見健蔵",
             "魚﨑勇", "西村紳一郎", "岡田信俊", "寺坂寛夫", "砂田典男",
             "上杉栄一"},
    "公明党": {"水口誠", "谷口明子", "浅野博文", "石田憲太郎", "平野真理子"},
    "未来ネット": {"勝田鮮二", "米村京子", "秋山智博", "長坂則翁"},
    "共産党": {"金田靖典", "岩永安子", "伊藤幾子"},
    "開政": {"加嶋辰史", "吉田博幸"},
    "無所属": {"岡田実", "坂根政代", "雲坂衛", "足立考史", "太田縁"},
}
SEP_FACTION_MEMBERS = dict(FEB_FACTION_MEMBERS)
SEP_FACTION_MEMBERS["無所属"] = {
    "大谷達也", "加藤貴志", "岡田実", "坂根政代", "雲坂衛", "足立考史",
    "太田縁",
}
# Published per-member totals: (session, number) -> (for, against)
PUBLISHED_TOTALS = {
    ("2026-02", "議案第6号"): (26, 3),
    ("2026-02", "議案第48号"): (28, 1),
    ("2026-02", "議員提出議案第2号"): (28, 1),
    ("2026-02", "請願第1号"): (11, 18),
    ("2026-09", "議案第117号"): (27, 4),
    ("2026-09", "議案第121号"): (28, 3),
    ("2026-09", "議案第126号"): (27, 4),
    ("2026-09", "議員提出議案第7号"): (30, 1),
    ("2026-09", "議員提出議案第8号"): (4, 27),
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
    assert len(catalog["records"]) == 33
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "tottori-city"
               for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 32
    assert record["term_start"] == "2022-12-17"
    assert record["term_end"] == "2026-12-16"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {n: len(m) for n, m in SEP_FACTION_MEMBERS.items()}
    assert sum(factions.values()) == 32
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {s["id"]: s for s in sessions}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
    feb = by_id[f"{ASM}-session-2026-02"]
    assert (feb["start_date"], feb["end_date"]) == ("2026-02-18", "2026-03-19")
    assert feb["name"] == "令和8年2月定例会"
    sept = by_id[f"{ASM}-session-2026-09"]
    assert (sept["start_date"], sept["end_date"]) == ("2026-09-01", "2026-10-05")
    assert sept["name"] == "令和8年9月定例会"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 116
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    feb = [p for p in proposals if p["session_id"].endswith("2026-02")]
    sept = [p for p in proposals if p["session_id"].endswith("2026-09")]
    assert len(feb) == 74
    assert len(sept) == 42
    # No settlement is pending: all five FY2025 settlements certified.
    assert all(p["outcome"] != "pending" for p in proposals)
    outcomes = {}
    for p in proposals:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 98, "rejected": 4, "not_assessable": 14}
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {"budget": 38, "ordinance": 25, "settlement": 5,
                     "personnel": 9, "other": 30, "resolution": 5,
                     "petition": 4}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    settlements = [p for p in sept if p["kind"] == "settlement"]
    assert len(settlements) == 5
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-10-05"
               for p in settlements)
    # The February initial budgets were decided on the closing day,
    # the prior-year supplementary budgets (先議) on 2026-03-02.
    gen = by_number[("2026-02", "議案第6号")]
    assert gen["decided_at"] == "2026-03-19"
    supp = by_number[("2026-02", "議案第23号")]
    assert supp["decided_at"] == "2026-03-02"
    # The rejected items: one petition, two appeals, one member bill.
    rejected = {(session_key(p), p["proposal_number"])
                for p in proposals if p["outcome"] == "rejected"}
    assert rejected == {("2026-02", "請願第1号"), ("2026-02", "陳情第1号"),
                        ("2026-09", "陳情第6号"), ("2026-09", "議員提出議案第8号")}


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 99
    published = 0
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        assert vote["member_vote_availability"] == "published"
        # Minutes cross-check was not possible (dbsr text not
        # fetched), so every vote stays method=unknown (#706).
        assert vote["method"] == "unknown"
        key = (session_key(proposal), proposal["proposal_number"])
        members_map = FEB_FACTION_MEMBERS if key[0] == "2026-02" \
            else SEP_FACTION_MEMBERS
        all_members = set().union(*members_map.values())
        members = {m["member_name"]: m["position"]
                   for m in vote["member_votes"]}
        assert CHAIR not in members
        assert set(members) == all_members - {CHAIR}
        totals = vote["totals"]
        assert totals["for"] == sum(
            1 for v in members.values() if v == "for")
        assert totals["against"] == sum(
            1 for v in members.values() if v == "against")
        assert totals["absent"] == 0 and totals["abstained"] == 0
        if key in PUBLISHED_TOTALS:
            published += 1
            exp = PUBLISHED_TOTALS[key]
            assert (totals["for"], totals["against"]) == exp
    assert published == len(PUBLISHED_TOTALS)
    # Reports and committee-only appeals carry no vote record.
    voted = {v["proposal_id"] for v in votes}
    reports = [p for p in proposals.values()
               if p["proposal_number"].startswith("報告")]
    assert len(reports) == 14
    assert all(p["id"] not in voted for p in reports)
    appeals = [p for p in proposals.values()
               if p["proposal_number"].startswith("陳情")]
    assert len(appeals) == 3
    assert all(p["id"] not in voted for p in appeals)


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 99 * 6
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 99
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        members_map = FEB_FACTION_MEMBERS \
            if session_key(proposal) == "2026-02" else SEP_FACTION_MEMBERS
        members = {m["member_name"]: m["position"]
                   for m in vote["member_votes"]}
        assert {r["faction_name"] for r in records} == set(members_map)
        for r in records:
            # member_count covers every faction member, chair included.
            assert r["member_count"] == len(members_map[r["faction_name"]])
            names = members_map[r["faction_name"]] - {CHAIR}
            exp_for = sum(1 for n in names if members[n] == "for")
            exp_against = sum(1 for n in names if members[n] == "against")
            assert (r["for_count"], r["against_count"]) == \
                (exp_for, exp_against)
            expected = "split" if exp_for and exp_against else \
                ("for" if exp_against == 0 else "against")
            assert r["position"] == expected
        assert sum(r["for_count"] for r in records) == vote["totals"]["for"]
        assert sum(r["against_count"] for r in records) == \
            vote["totals"]["against"]


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 11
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
        assert expense["granted_yen"] - expense["spent_yen"] == \
            expense["returned_yen"]
        total_granted += expense["granted_yen"]
        total_spent += expense["spent_yen"]
        total_returned += expense["returned_yen"]
    # Official summary-table totals (grants include 柳大地's
    # ten-month 300,000 yen; interest is settled separately).
    assert (total_granted, total_spent, total_returned) == \
        (11100000, 9458704, 1641296)
    by_type = {}
    for e in expenses:
        by_type[e["recipient_type"]] = by_type.get(e["recipient_type"], 0) + 1
    assert by_type == {"faction": 5, "member": 6}
    yanagi = [e for e in expenses if e["recipient_name"] == "柳大地"][0]
    assert yanagi["granted_yen"] == 300000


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
