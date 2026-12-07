"""Issue #1318: Matsue City assembly (cluster 32 stage 4) checks.

Pins the counts and cross-checks for the Matsue City Council data
taken from the Reiwa 8 1st regular session (令和8年第1回定例会,
2026-02-25 to 2026-03-26, which decided the FY2026 initial budget)
and the Reiwa 8 3rd regular session (令和8年第3回定例会, 2026-09-02
to 2026-10-01, which certified the FY2025 settlements).  The council
publishes a member-level vote table (議員別表決結果) built from the
electronic voting system aggregation: marks are ○ for, ● against,
議 for the chair (who does not vote, Local Autonomy Act art. 116),
除 for recused and blank for absent.  The plenary minutes were
cross-checked for every voting day: on 2026-03-26 the chair declared
"表決は電子表決で行います", 13 split items were voted individually
and the remaining 55 mayoral bills plus the 2 approvals were decided
in a single collective electronic ballot (26 electronic ballots in
total that day); on 2026-10-01 the 18 mayoral bills were decided in
one collective ballot, the 6 split settlements individually, the
remaining 8 settlements in one collective ballot, and the 2 member
bills and 1 consultation individually (11 electronic ballots).  All
118 votes are therefore registered as method=recorded with the marks
as printed.  In the session-1 tables the last two members (舟木一真
and 錦織伸行) are headed 無会派 because their faction 地方財政勉強会
filed its registration on 2026-03-27, after the session closed; the
session-3 table heads them 地方財政勉強会, and the faction votes
follow each table's own headings.  All 14 FY2025 settlements were
certified on 2026-10-01, so no settlement is pending.  陳情第7号 was
referred to committee on 2026-03-24 and withdrawn with the
withdrawal approved without objection on 2026-03-26; it appears in
neither the proposal list nor the vote tables, so it is registered
as withdrawn with no vote record.  Political activity expenses for
FY2025 are published per unit under a mixed system: 5 factions and
31 individual members (275,000 yen per member for the 11 months
after the term started).  The 地方財政勉強会 received no faction
grant in FY2025 because it registered on 2026-03-27.  All 36
published units were verified arithmetically (breakdown sum =
spent; granted - spent = returned).  Committee inspection reports
for FY2025 are published independently for 6 committees.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "matsue-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "matsue_city_assembly_sources.json"
ASM = "jp-local-322016-assembly-2025"
CHAIR = "野々内誠"
FACTION_MEMBERS = {
    "誠政松江": {"わたなべ良平", "岩田幸子", "長谷川浩司", "佐藤和彦", "小澤一竜",
                 "三島明", "原田守", "細木明美", "米田ときこ", "柳原治", "野々内誠",
                 "森脇勇人"},
    "志翔の会": {"中村ひかり", "村松りえ", "岩本雅之", "川島光雅", "石倉徳章", "石倉茂美"},
    "民主ネットワーク": {"石倉聡之", "山根宏", "森本秀歳", "津森良治"},
    "公明クラブ": {"吉岡麻美", "佐々田慎吾", "海德邦彦", "太田哲"},
    "日本共産党松江市議団": {"樋野伸一", "佐野みどり", "たちばなふみ"},
    "地方財政勉強会": {"舟木一真", "錦織伸行"},
}
ALL_MEMBERS = set().union(*FACTION_MEMBERS.values())
# Faction grouping as printed in the session-1 tables.
S1_FACTION_OF = {}
for faction, members in FACTION_MEMBERS.items():
    for m in members:
        S1_FACTION_OF[m] = "無会派" if faction == "地方財政勉強会" else faction
S1_FACTIONS = {"誠政松江", "志翔の会", "民主ネットワーク", "公明クラブ",
               "日本共産党松江市議団", "無会派"}
# Published per-member totals: (session, number) -> (for, against)
SPLIT_TOTALS = {
    ("2026-03", "議第1号"): (27, 3), ("2026-03", "議第5号"): (27, 3),
    ("2026-03", "議第6号"): (27, 3), ("2026-03", "議第14号"): (27, 3),
    ("2026-03", "議第16号"): (26, 4), ("2026-03", "議第20号"): (27, 3),
    ("2026-03", "議第56号"): (27, 3), ("2026-03", "議第57号"): (27, 3),
    ("2026-03", "議第59号"): (27, 3), ("2026-03", "議第60号"): (27, 3),
    ("2026-03", "議第65号"): (27, 3), ("2026-03", "議第67号"): (27, 3),
    ("2026-03", "議第68号"): (27, 3),
    ("2026-03", "議員提出議案第2号"): (4, 26),
    ("2026-09", "決算第1号"): (27, 3), ("2026-09", "決算第2号"): (27, 3),
    ("2026-09", "決算第4号"): (27, 3), ("2026-09", "決算第5号"): (27, 3),
    ("2026-09", "決算第10号"): (27, 3), ("2026-09", "決算第14号"): (27, 3),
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
    assert len(catalog["records"]) == 64
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "matsue-city" for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 31
    assert record["term_start"] == "2025-04-24"
    assert record["term_end"] == "2029-04-23"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {n: len(m) for n, m in FACTION_MEMBERS.items()}
    assert sum(factions.values()) == 31
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
        by_id[session["id"]] = session
    s1 = by_id[f"{ASM}-session-2026-03"]
    assert (s1["start_date"], s1["end_date"]) == ("2026-02-25", "2026-03-26")
    assert s1["name"] == "令和8年第1回定例会"
    s3 = by_id[f"{ASM}-session-2026-09"]
    assert (s3["start_date"], s3["end_date"]) == ("2026-09-02", "2026-10-01")
    assert s3["name"] == "令和8年第3回定例会"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 140
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    s1 = [p for p in proposals if session_key(p) == "2026-03"]
    s3 = [p for p in proposals if session_key(p) == "2026-09"]
    assert len(s1) == 91
    assert len(s3) == 49
    assert all(p["outcome"] != "pending" for p in proposals)
    from collections import Counter
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 117, "rejected": 1,
                        "not_assessable": 21, "withdrawn": 1}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {"budget": 33, "ordinance": 33, "settlement": 14,
                     "other": 46, "resolution": 4, "personnel": 9, "petition": 1}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    # FY2025 settlements: all 14 certified on 2026-10-01, none pending.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 14
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-10-01"
               for p in settlements)
    # FY2026 initial budget.
    budget56 = by_number[("2026-03", "議第56号")]
    assert budget56["kind"] == "budget" and budget56["outcome"] == "approved"
    assert budget56["title"] == "令和8年度松江市一般会計予算"
    # The only rejection.
    rejected = by_number[("2026-03", "議員提出議案第2号")]
    assert rejected["outcome"] == "rejected"
    assert rejected["decided_at"] == "2026-03-26"
    # The withdrawn petition.
    petition = by_number[("2026-03", "陳情第7号")]
    assert petition["kind"] == "petition" and petition["outcome"] == "withdrawn"
    assert petition["submitted_by"] == "resident_petition"


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 118
    voted = set()
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        voted.add(vote["proposal_id"])
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        assert vote["method"] == "recorded"
        assert vote["member_vote_availability"] == "published"
        members = [mv["member_name"] for mv in vote["member_votes"]]
        assert CHAIR not in members
        assert set(members) == ALL_MEMBERS - {CHAIR}
        totals = vote["totals"]
        assert totals["for"] == sum(
            1 for mv in vote["member_votes"] if mv["position"] == "for")
        assert totals["against"] == sum(
            1 for mv in vote["member_votes"] if mv["position"] == "against")
        assert totals["absent"] == 0 and totals["abstained"] == 0
        key = (session_key(proposal), proposal["proposal_number"])
        exp = SPLIT_TOTALS.get(key, (30, 0))
        assert (totals["for"], totals["against"]) == exp, key
    # Reports and the withdrawn petition carry no vote record.
    reports = [p for p in proposals.values()
               if p["outcome"] in ("not_assessable", "withdrawn")]
    assert all(p["id"] not in voted for p in reports)
    assert len(reports) == 22


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 118 * 6
    by_vote = {}
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 118
    sizes = {n: len(m) for n, m in FACTION_MEMBERS.items()}
    sizes["無会派"] = 2
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        skey = session_key(proposal)
        if skey == "2026-03":
            expected = S1_FACTIONS
            faction_of = S1_FACTION_OF
        else:
            expected = set(FACTION_MEMBERS)
            faction_of = {m: f for f, ms in FACTION_MEMBERS.items() for m in ms}
        assert {r["faction_name"] for r in records} == expected
        for r in records:
            assert r["member_count"] == sizes[r["faction_name"]]
            exp_for = sum(1 for mv in vote["member_votes"]
                          if faction_of[mv["member_name"]] == r["faction_name"]
                          and mv["position"] == "for")
            exp_against = sum(1 for mv in vote["member_votes"]
                              if faction_of[mv["member_name"]] == r["faction_name"]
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
    assert len(expenses) == 36
    for expense in expenses:
        jsonschema.validate(
            expense, load_schema("political_activity_expense.schema.json"))
        assert expense["fiscal_year"] == 2025
        assert expense["assembly_id"] == ASM
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == \
            expense["spent_yen"]
        # Overspends are printed with a zero remainder (borne by the
        # recipient); every other unit balances exactly.
        assert expense["granted_yen"] - expense["spent_yen"] == \
            expense["returned_yen"] or (
                expense["spent_yen"] > expense["granted_yen"]
                and expense["returned_yen"] == 0)
        assert set(expense["sources"]) <= catalog_ids()
    overspend = [e for e in expenses if e["spent_yen"] > e["granted_yen"]]
    assert len(overspend) == 8
    assert all(e["returned_yen"] == 0 for e in overspend)
    for expense in expenses:
        if expense["recipient_type"] == "faction":
            assert len(expense["breakdown"]) == 7
        elif expense["recipient_name"] == "森本秀歳":
            assert len(expense["breakdown"]) == 3
        else:
            assert len(expense["breakdown"]) == 4
    from collections import Counter
    by_type = Counter(e["recipient_type"] for e in expenses)
    assert by_type == {"faction": 5, "member": 31}
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert {e["recipient_name"] for e in members} == ALL_MEMBERS
    assert all(e["granted_yen"] == 275000 for e in members)
    factions = {e["recipient_name"] for e in expenses
                if e["recipient_type"] == "faction"}
    assert factions == {"誠政松江", "志翔の会", "民主ネットワーク", "公明クラブ",
                        "日本共産党松江市議団"}


def test_inspection_trips():
    trips = load("inspection_trips.json")
    assert len(trips) == 6
    for trip in trips:
        jsonschema.validate(trip, load_schema("inspection_trip.schema.json"))
        assert trip["assembly_id"] == ASM
        assert trip["report_status"] == "published"
        assert trip["cost_status"] == "not_published"
        assert set(trip["sources"]) <= catalog_ids()
    by_id = {t["id"]: t for t in trips}
    soumu = by_id["jp-local-322016-inspection-2025-soumu"]
    assert (soumu["start_date"], soumu["end_date"]) == ("2025-10-29", "2025-10-31")
    assert soumu["destinations"] == ["福島県福島市", "栃木県栃木市", "埼玉県行田市"]
    giun = by_id["jp-local-322016-inspection-2025-giun"]
    assert giun["participant_count"] == 11
    keizai = by_id["jp-local-322016-inspection-2025-keizai"]
    assert keizai["participant_count"] is None


def test_packets_and_profile():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 140
    for packet in packets:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 36
    trip_packets = load("inspection_evidence_packets.json")
    assert len(trip_packets) == 6
    profile = load("disclosure_profiles.json")
    assert len(profile) == 1
    jsonschema.validate(profile[0], load_schema("disclosure_profile.schema.json"))
    items = {i["item"]: i for i in profile[0]["items"]}
    assert items["member_votes"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert "無会派" in items["faction_votes"]["note"]
    assert items["inspection_trip_reports"]["availability"] == "published"
