"""Issue #1304: Wakayama City assembly (cluster 31 stage 4) checks.

Pins the counts and cross-checks for the Wakayama City Council
data taken from the Reiwa 8 February regular session
(令和8年2月定例会, 2026-02-19 to 2026-03-13, which decided the
FY2026 initial budget), the Reiwa 8 September extraordinary
session (令和8年9月臨時会, 2026-09-07, held after the August
by-election) and the Reiwa 8 September regular session
(令和8年9月定例会, 2026-09-18 to 2026-10-09).  The current
council term runs 2023-05-02 to 2027-05-01 with 38 seats; the
February roster has 36 members (seats 6 and 36 vacant) and the
September roster 37 (seat 6 vacant), after the 2026-08-09
by-election (held together with the mayoral election that
replaced the mayor) seated three new members.  The chair
(芝本和己 in February) lost his seat on 2026-08-02 when he ran
for mayor, so the September chair is 中谷謙二; in the published
member-vote tables the chair is shown as "/" and is excluded
from member votes.  The city publishes a member-level vote table
(議員別採決状況: 賛成○・反対×・退席―・欠席欠) for every decided
item except 議員派遣の件, which does not appear in the table.
議案第48号 (職員給与条例の一部改正) was sent to continued
committee review in February and was still under review in the
June and September sessions, so it is registered as pending.
All seventeen FY2025 settlement items (認第1号-第17号) were sent
to continued review during recess at the September session (the
vote table itself carries that footnote), so they are pending
too; their conclusion is expected at the December session.
Minutes are published through a JavaScript-driven search system
whose text could not be retrieved in this environment, so the
nature of the published vote tables could not be cross-checked
against the minutes and every vote is method=unknown, to be
updated once the minutes can be read.  Political activity
expenses are granted to factions at 100,000 yen per member per
month; all eight FY2025 recipient factions (including two
one-member factions) were arithmetically verified against the
official income/expense reports (breakdown sum = spent,
granted - spent = returned; deposit interest shown separately in
the reports is not part of the returned amount).
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "wakayama-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "wakayama_city_assembly_sources.json"
ASM = "jp-local-302015-assembly-2023"
FEB_CHAIR = "芝本和己"
SEP_CHAIR = "中谷謙二"
FEB_FACTION_MEMBERS = {
    "創和クラブ": {"辻本太一", "林元光広", "志賀弘明", "浜田真輔", "山本宏一",
                   "中村元彦", "中谷謙二", "丹羽直子", "芝本和己", "戸田正人",
                   "古川祐典", "北野均", "遠藤富士雄"},
    "公明党議員団": {"堀登美子", "木野十三", "堀良子", "西風章世", "園内浩樹",
                     "薮浩昭", "奥山昭博", "松本哲郎"},
    "民主クラブ": {"山路恭世", "清末博善", "山中敏生", "川端康史", "山本忠相"},
    "和歌山興志クラブ": {"赤松良寛", "𠮷本昌純", "尾﨑方哉"},
    "日本共産党和歌山市会議員団": {"坂口多美子", "南畑幸代", "森下佐知子"},
    "日本維新の会": {"中庄谷孝次郎", "山野麻衣子"},
    "無所属": {"井上直樹"},
    "無所属（国民民主クラブ）": {"永野裕久"},
}
SEP_FACTION_MEMBERS = {
    "創和クラブ": {"森川佳紀", "末吉亜矢", "辻本太一", "林元光広", "山本宏一",
                   "志賀弘明", "中村元彦", "中谷謙二", "丹羽直子", "戸田正人",
                   "古川祐典", "北野均", "遠藤富士雄"},
    "公明党議員団": {"堀登美子", "木野十三", "堀良子", "西風章世", "園内浩樹",
                     "薮浩昭", "奥山昭博", "松本哲郎"},
    "民主クラブ": {"山路恭世", "清末博善", "山中敏生", "川端康史", "山本忠相"},
    "和歌山興志クラブ": {"赤松良寛", "𠮷本昌純", "尾﨑方哉"},
    "日本共産党和歌山市会議員団": {"坂口多美子", "南畑幸代", "森下佐知子"},
    "日本維新の会": {"加勢田城豪", "中庄谷孝次郎", "山野麻衣子"},
    "無所属（自由民主クラブ）": {"井上直樹"},
    "無所属（国民民主クラブ）": {"永野裕久"},
}
FEB_ALL = set().union(*FEB_FACTION_MEMBERS.values())
SEP_ALL = set().union(*SEP_FACTION_MEMBERS.values())
# Official FY2025 expense figures: (granted, spent, returned).
EXPENSES = {
    "創和クラブ": (15600000, 11415004, 4184996),
    "公明党議員団": (9600000, 7001444, 2598556),
    "民主クラブ": (6000000, 4355942, 1644058),
    "和歌山興志クラブ": (3900000, 1833757, 2066243),
    "日本共産党和歌山市会議員団": (3600000, 3112120, 487880),
    "日本維新の会": (2400000, 2306876, 93124),
    "無所属（井上直樹）": (1200000, 1199695, 305),
    "無所属（国民民主クラブ）": (900000, 900000, 0),
}
DIVIDED_TOTALS = {
    ("2026-02", "議案第1号"): (32, 3),
    ("2026-02", "議案第31号"): (32, 3),
    ("2026-02", "動議"): (3, 32),
    ("2026-09", "議案第1号"): (33, 3),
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
    sid = proposal["session_id"]
    if sid.endswith("2026-09-extra"):
        return "2026-09-extra"
    if sid.endswith("2026-02"):
        return "2026-02"
    return "2026-09"


def roster_for(key):
    if key == "2026-02":
        return FEB_FACTION_MEMBERS, FEB_CHAIR
    return SEP_FACTION_MEMBERS, SEP_CHAIR


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    assert catalog["version"] == "0.1.0"
    assert len(catalog["records"]) == 22
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "wakayama-city"
               for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 38
    assert record["term_start"] == "2023-05-02"
    assert record["term_end"] == "2027-05-01"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {n: len(m) for n, m in SEP_FACTION_MEMBERS.items()}
    # Current membership is 37 of 38 seats (seat 6 vacant).
    assert sum(factions.values()) == 37
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 3
    by_id = {s["id"]: s for s in sessions}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
    feb = by_id[f"{ASM}-session-2026-02"]
    assert (feb["start_date"], feb["end_date"]) == ("2026-02-19", "2026-03-13")
    assert feb["session_type"] == "regular"
    extra = by_id[f"{ASM}-session-2026-09-extra"]
    assert (extra["start_date"], extra["end_date"]) == \
        ("2026-09-07", "2026-09-07")
    assert extra["session_type"] == "extraordinary"
    sept = by_id[f"{ASM}-session-2026-09"]
    assert (sept["start_date"], sept["end_date"]) == ("2026-09-18", "2026-10-09")
    assert sept["session_type"] == "regular"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 107
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    by_session = {}
    for p in proposals:
        by_session[session_key(p)] = by_session.get(session_key(p), 0) + 1
    assert by_session == {"2026-02": 68, "2026-09": 36, "2026-09-extra": 3}
    outcomes = {}
    for p in proposals:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 88, "pending": 18, "rejected": 1}
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {"budget": 47, "other": 22, "settlement": 17,
                     "ordinance": 14, "resolution": 4, "personnel": 3}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    # The only rejected item is the budget-recomposition motion,
    # which hangs off 議案第31号 (the FY2026 general account budget).
    motion = by_number[("2026-02", "動議")]
    assert motion["outcome"] == "rejected"
    assert motion["kind"] == "other"
    assert motion["parent_proposal_id"] == \
        by_number[("2026-02", "議案第31号")]["id"]
    # 議案第48号 is still under continued committee review.
    no48 = by_number[("2026-02", "議案第48号")]
    assert no48["outcome"] == "pending"
    assert no48["decided_at"] is None
    # All seventeen FY2025 settlements are pending continued review.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 17
    assert all(p["outcome"] == "pending" and p["decided_at"] is None
               and session_key(p) == "2026-09" for p in settlements)
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert len(pending) == 18


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 107
    published = 0
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        # Minutes could not be cross-checked: every method unknown.
        assert vote["method"] == "unknown"
        key = (session_key(proposal), proposal["proposal_number"])
        faction_members, chair = roster_for(key[0])
        roster_all = set().union(*faction_members.values())
        if proposal["outcome"] == "pending":
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
            assert proposal["decided_at"] is None
            expected_date = "2026-03-13" if key[0] == "2026-02" \
                else "2026-10-09"
            assert vote["vote_date"] == expected_date
            continue
        assert vote["vote_date"] == proposal["decided_at"]
        if key == ("2026-02", "議員派遣の件"):
            # Decided but not listed in the member-vote table.
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
            continue
        published += 1
        assert vote["member_vote_availability"] == "published"
        members = {m["member_name"]: m["position"]
                   for m in vote["member_votes"]}
        assert chair not in members
        assert set(members) == roster_all - {chair}
        totals = vote["totals"]
        for pos in ("for", "against", "abstained", "absent"):
            assert totals[pos] == sum(
                1 for v in members.values() if v == pos)
        assert sum(totals.values()) == len(members)
        if key in DIVIDED_TOTALS:
            assert (totals["for"], totals["against"]) == DIVIDED_TOTALS[key]
    assert published == 88


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 88 * 8
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 88
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        faction_members, chair = roster_for(session_key(proposal))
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
    assert len(expenses) == 8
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
        assert len(expense["breakdown"]) == 10
        assert granted - spent == returned
        seen[expense["recipient_name"]] = expense
    assert set(seen) == set(EXPENSES)
    assert sum(e["granted_yen"] for e in expenses) == 43200000
    assert sum(e["spent_yen"] for e in expenses) == 32124838
    assert sum(e["returned_yen"] for e in expenses) == 11075162


def test_inspection_trips():
    assert load("inspection_trips.json") == []


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    profile = profiles[0]
    jsonschema.validate(profile, load_schema("disclosure_profile.schema.json"))
    assert set(profile["sources"]) <= catalog_ids()
    items = {i["item"]: i for i in profile["items"]}
    assert items["member_votes"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["inspection_trip_reports"]["availability"] == \
        "not_published"
    assert items["political_activity_expense_reports"]["availability"] == \
        "published"
    assert items["political_activity_expense_receipts"]["availability"] == \
        "published"
    assert items["petition_results"]["availability"] == "published"
    assert items["session_broadcast"]["availability"] == "published"
    assert items["meeting_minutes"]["availability"] == "published"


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
