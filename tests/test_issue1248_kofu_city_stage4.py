"""Issue #1248: Kofu City assembly (cluster 28 stage 4) checks.

Pins the counts and cross-checks for the Kofu City Council data
taken from the Reiwa 8 September regular session
(令和8年9月定例会, 2026-09-04 to 2026-10-05).  The city publishes
a member vote table (議員別表決結果一覧) for the session, but the
table is laid out with faction-merged cells: one symbol per faction
block (〇 for, × against, △ abstention, 欠 absence, 議 for the
chair who does not take part).  In this session no faction split,
so the block symbols are expanded to every member of the faction
(except the chair, 山中和男, who is excluded following
the table's own format).  The two independents have their own
columns.  The vote method was cross-checked against the plenary
minutes (会議録第5号・第6号, DBSR): the nine split items were
decided by push-button recorded voting and every count in the
minutes (26-5, 26-5, 26-5, 6-25, 25-6/26-5) matches the expanded
table, so they are registered as method=recorded; the remaining
24 decided items were carried without objection and are
method=unanimous.  Proposal No. 114 (FY2025 settlements) was
voted in three parts in plenary; the table's against marks and
its footnotes (※1/※2) correspond to the general-account part
(25 for, 6 against), so it is registered as one vote with those
totals.  All eight FY2025 settlement items (Nos. 114-121) were
certified on 2026-10-05, so none of them is pending.  Seventeen
petitions left under continued review are registered as pending.
Requests (陳情) are not voted in plenary under Kofu's rules and
are not registered as proposals.  Political activity expenses
are granted to factions (including one-member factions) at
40,000 yen per member per month; only FY2024 figures are
published (FY2025 not yet published as of 2026-12-02), and all
eight recipient units were arithmetically verified against the
official faction summary.  Two members shown in the session-time
roster (鮫田光一 and 深澤健吾) resigned after the session to run
in the Yamanashi prefectural assembly by-election; the current
roster has 30 members.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "kofu-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "kofu_city_assembly_sources.json"
ASM = "jp-local-192015-assembly-2023"
SESSION = f"{ASM}-session-2026-09"
CHAIR = "山中和男"
FACTION_COUNTS = {
    "政和こうふ": 10,
    "こうふ明水会": 5,
    "公明党": 4,
    "こうふ未来": 4,
    "日本共産党": 3,
    "政友クラブ": 2,
    "市民クラブ": 2,
}
FACTION_MEMBERS = {
    "政和こうふ": {"金丸三郎", "輿石修", "岡政吉", "末木咲子", "小沢宏至",
                   "鮫田光一", "川崎靖", "鷹野弘貴", "中嶌寿", "山中和男"},
    "こうふ明水会": {"荻原隆宏", "坂本信康", "長沼達彦", "深澤健吾", "橘田大洋"},
    "公明党": {"兵道顕司", "長沢達也", "堀とめほ", "岡田真姫"},
    "こうふ未来": {"廣瀬集一", "神山玄太", "藤原伸一郎", "清水一成"},
    "日本共産党": {"内藤司朗", "清水英知", "木内直子"},
    "政友クラブ": {"鈴木篤", "小澤浩"},
    "市民クラブ": {"山田厚", "依田勝見"},
}
INDEPENDENTS = {"山田弘之", "村松裕美"}
# Official FY2024 expense figures: (granted, spent, returned).
EXPENSES = {
    "政和こうふ": (4800000, 4824989, 0),
    "政友クラブ": (3360000, 1655511, 1704489),
    "公明党": (1920000, 586261, 1333739),
    "こうふ未来": (1920000, 2025762, 0),
    "日本共産党": (1440000, 1184725, 255275),
    "市民クラブ": (960000, 972108, 0),
    "無所属（山田弘之）": (480000, 129518, 350482),
    "無所属（村松裕美）": (480000, 612226, 0),
}
RECORDED = {"議案第103号", "議案第105号", "議案第107号", "議案第108号", "議案第109号",
            "議案第110号", "議案第114号", "議案第125号", "請願第8-11号"}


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


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    assert catalog["version"] == "0.1.0"
    assert len(catalog["records"]) == 21
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "kofu-city" for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 32
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {**FACTION_COUNTS, "無所属": 2}
    assert sum(factions.values()) == 32
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    jsonschema.validate(session, load_schema("session.schema.json"))
    assert session["id"] == SESSION
    assert session["assembly_id"] == ASM
    assert session["start_date"] == "2026-09-04"
    assert session["end_date"] == "2026-10-05"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 50
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert proposal["session_id"] == SESSION
        assert set(proposal["sources"]) <= catalog_ids()
    by_number = {p["proposal_number"]: p for p in proposals}
    decided = [p for p in proposals if p["outcome"] != "pending"]
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert len(decided) == 33
    assert len(pending) == 17
    assert all(p["kind"] == "petition" and p["decided_at"] is None for p in pending)
    # FY2025 settlements were all certified on 2026-10-05.
    for n in range(114, 122):
        p = by_number[f"議案第{n}号"]
        assert p["kind"] == "settlement"
        assert p["outcome"] == "approved"
        assert p["decided_at"] == "2026-10-05"
    assert by_number["請願第8-11号"]["outcome"] == "rejected"
    assert by_number["請願第8-12号"]["outcome"] == "approved"
    assert by_number["甲議第9号"]["submitted_by"] == "member"
    assert by_number["甲議第9号"]["kind"] == "resolution"
    for n in (4, 5, 6):
        assert by_number[f"諮問第{n}号"]["kind"] == "personnel"
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {"budget": 4, "ordinance": 8, "settlement": 8, "other": 5,
                     "personnel": 5, "resolution": 1, "petition": 19}


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 33
    all_voters = set().union(*FACTION_MEMBERS.values()) | INDEPENDENTS
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        assert vote["member_vote_availability"] == "published"
        members = {m["member_name"]: m["position"] for m in vote["member_votes"]}
        # The chair is excluded, following the official table's format.
        assert CHAIR not in members
        assert set(members) == all_voters - {CHAIR}
        totals = vote["totals"]
        assert totals["for"] == sum(1 for v in members.values() if v == "for")
        assert totals["against"] == sum(1 for v in members.values() if v == "against")
        assert totals["for"] + totals["against"] == 31
        expected_method = "recorded" if proposal["proposal_number"] in RECORDED else "unanimous"
        assert vote["method"] == expected_method
    by_number = {proposals[v["proposal_id"]]["proposal_number"]: v for v in votes}
    # Minutes cross-check values (push-button votes).
    def totals_of(number):
        totals = by_number[number]["totals"]
        return totals["for"], totals["against"]

    assert totals_of("議案第103号") == (26, 5)
    assert totals_of("議案第125号") == (26, 5)
    assert totals_of("請願第8-11号") == (6, 25)
    assert totals_of("議案第114号") == (25, 6)
    # Faction blocks never split in this session.
    for vote in votes:
        members = {m["member_name"]: m["position"] for m in vote["member_votes"]}
        for names in FACTION_MEMBERS.values():
            positions = {members[n] for n in names if n != CHAIR}
            assert len(positions) == 1


def test_faction_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 33 * 7
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert fv["faction_name"] in FACTION_COUNTS
        assert fv["member_count"] == FACTION_COUNTS[fv["faction_name"]]
        assert set(fv["sources"]) <= catalog_ids()
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert set(by_vote) == set(votes)
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        members = {m["member_name"]: m["position"] for m in vote["member_votes"]}
        assert {r["faction_name"] for r in records} == set(FACTION_COUNTS)
        for r in records:
            names = FACTION_MEMBERS[r["faction_name"]] - {CHAIR}
            exp_for = sum(1 for n in names if members[n] == "for")
            exp_against = sum(1 for n in names if members[n] == "against")
            assert (r["for_count"], r["against_count"]) == (exp_for, exp_against)
            expected = "split" if exp_for and exp_against else ("for" if exp_for else "against")
            assert r["position"] == expected
        # Faction sums plus the two independents reconcile with the totals.
        ind_for = sum(1 for n in INDEPENDENTS if members[n] == "for")
        ind_against = sum(1 for n in INDEPENDENTS if members[n] == "against")
        assert sum(r["for_count"] for r in records) + ind_for == vote["totals"]["for"]
        assert sum(r["against_count"] for r in records) + ind_against == vote["totals"]["against"]
    assert proposals  # silence linter; proposals used via votes linkage above


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 8
    seen = {}
    for expense in expenses:
        jsonschema.validate(expense, load_schema("political_activity_expense.schema.json"))
        assert expense["fiscal_year"] == 2024
        assert expense["assembly_id"] == ASM
        assert expense["recipient_type"] == "faction"
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        granted, spent, returned = EXPENSES[expense["recipient_name"]]
        actual = (expense["granted_yen"], expense["spent_yen"], expense["returned_yen"])
        assert actual == (granted, spent, returned)
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == spent
        assert granted - min(spent, granted) == returned
        assert len(expense["breakdown"]) == 9
        seen[expense["recipient_name"]] = expense
    assert set(seen) == set(EXPENSES)
    assert sum(e["granted_yen"] for e in expenses) == 15360000
    assert sum(e["spent_yen"] for e in expenses) == 11991100
    assert sum(e["returned_yen"] for e in expenses) == 3643985


def test_inspection_trips():
    assert load("inspection_trips.json") == []


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    profile = profiles[0]
    jsonschema.validate(profile, load_schema("disclosure_profile.schema.json"))
    items = {i["item"]: i for i in profile["items"]}
    assert items["member_votes"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "published"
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
