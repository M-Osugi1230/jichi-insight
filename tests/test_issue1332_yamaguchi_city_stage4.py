"""Issue #1332: Yamaguchi City assembly (cluster 33 stage 4) checks.

Pins the counts and cross-checks for the Yamaguchi City Council data
taken from the Reiwa 8 1st regular session (令和8年第1回定例会,
2026-02-16 to 2026-03-13, which decided the FY2026 initial budget)
and the Reiwa 8 4th regular session (令和8年第4回定例会, 2026-09-07
to 2026-10-09, which certified the FY2025 settlements).  The two
sessions were deliberated by two different terms: the February
session by the 2022-2026 term (34 seats, 31 serving, chair 入江幸江)
and the September session by the 2026-2030 term elected on
2026-04-26 (32 seats after a reduction from 34, chair 伊藤斉), so
two assembly records are registered, one per deliberating term.

The council publishes a member-level vote table (議案等の賛否一覧):
marks are ○ for, × against, 議 for the chair (who does not vote),
退 for walked out, 除 for recused and 欠 for absent.  The nature of
the vote (electronic vs standing) could not be cross-checked
against the plenary minutes because the minutes search system
(dbsr) returned HTTP 429 on 2026-12-07, so every vote is registered
as method=unknown and the cross-check is tracked in Issue #706 --
the same situation as Tottori, Shimane and Gifu.  Decision dates
follow the official session schedules: in session 1 the personnel
bill 議案第50号 and 諮問第1-7号 were decided on 2026-02-27 and all
other bills on 2026-03-13; in session 4 the 諮問第1-8号 were decided
on 2026-09-17 and all other bills on 2026-10-09.  All 14 FY2025
settlements (議案第33-46号) were certified on 2026-10-09, so no
settlement is pending.  Political activity expenses for FY2025 are
published per faction (360,000 yen per member per year); all 8
factions were verified arithmetically (breakdown sum = spent;
granted - spent = returned).  Receipts are viewable only at the
assembly secretariat counter, so receipt_access is in_person_only.
Committee inspection reports for FY2025 are published for 5
committees and carry no cost totals (cost_status=not_published).
"""

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "yamaguchi-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "yamaguchi_city_assembly_sources.json"
ASM_OLD = "jp-local-352039-assembly-2022"
ASM_NEW = "jp-local-352039-assembly-2026"
CHAIRS = {ASM_OLD: "入江幸江", ASM_NEW: "伊藤斉"}
S1_FACTION_MEMBERS = {
    "未来志行山口": {"原真也", "入江幸江", "大來尚順", "坂井芳浩", "椙山俊哉",
                     "鳥養祐矢", "馬越帝介", "安河内淳朗", "米本太郎"},
    "やまぐち有隣会": {"山本浩二", "植野伸一", "冨田正朗", "中野光昭",
                       "野村雄太郎", "宮川英之"},
    "県都創生山口": {"野島義正", "倉増賢治", "瀧川勉", "野村幹男"},
    "公明党": {"其原義信", "栗林正", "村上満典", "山本敏昭"},
    "高志会": {"伊藤斉", "有田敦", "伊藤青波"},
    "市民クラブ": {"山見敏雄", "部谷翔大"},
    "日本共産党": {"大田たける", "尾上頼子"},
    "地域政党やまぐちの風": {"竹中一郎"},
}
S4_FACTION_MEMBERS = {
    "未来志行山口": {"椙山俊哉", "大來尚順", "岡田純子", "河村芳郎", "倉増賢治",
                     "立花和江", "鳥養祐矢", "原真也", "安河内淳朗", "吉冨久悦",
                     "米本太郎"},
    "やまぐち有隣会": {"山本浩二", "柿沼瑞穂", "冨田正朗", "中野光昭",
                       "西崎孝哉", "宮川英之"},
    "公明党": {"村上満典", "其原義信", "田坂修司", "山本敏昭"},
    "高志会": {"瀧川勉", "伊藤斉", "植野伸一"},
    "市民クラブ": {"山見敏雄", "関谷拓馬", "野村雄太郎"},
    "誠和会": {"澤田誠", "有田敦"},
    "日本共産党": {"大田たける", "尾上頼子"},
    "地域政党やまぐちの風": {"竹中一郎"},
}
FACTION_MEMBERS = {ASM_OLD: S1_FACTION_MEMBERS, ASM_NEW: S4_FACTION_MEMBERS}
# Spot-checked totals: (session month, proposal number) ->
# (for, against, abstained, absent)
SPOT_TOTALS = {
    ("2026-02", "議案第1号"): (26, 2, 2, 0),
    ("2026-02", "議案第2号"): (28, 2, 0, 0),
    ("2026-02", "議案第33号"): (28, 2, 0, 0),
    ("2026-09", "議案第1号"): (30, 0, 0, 1),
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
    assert len(catalog["records"]) == 22
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "yamaguchi-city"
               for r in catalog["records"])


def test_assembly_records():
    records = load("assembly_records.json")
    assert len(records) == 2
    by_id = {}
    for record in records:
        jsonschema.validate(record, load_schema("assembly.schema.json"))
        assert record["municipality_id"] == "jp-local-352039"
        assert set(record["sources"]) <= catalog_ids()
        by_id[record["id"]] = record
    old = by_id[ASM_OLD]
    assert old["seat_count"] == 34
    assert (old["term_start"], old["term_end"]) == ("2022-05-01", "2026-04-30")
    factions = {f["name"]: f["member_count"] for f in old["factions"]}
    assert factions == {n: len(m) for n, m in S1_FACTION_MEMBERS.items()}
    assert sum(factions.values()) == 31  # 31 serving, 3 vacant of 34 seats
    new = by_id[ASM_NEW]
    assert new["seat_count"] == 32
    assert (new["term_start"], new["term_end"]) == ("2026-05-01", "2030-04-30")
    factions = {f["name"]: f["member_count"] for f in new["factions"]}
    assert factions == {n: len(m) for n, m in S4_FACTION_MEMBERS.items()}
    assert sum(factions.values()) == 32
    for record in records:
        assert set(record["committees"]) == {
            "総務委員会", "教育民生委員会", "生活環境委員会", "農林建設委員会",
            "予算決算委員会", "議会運営委員会"}


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        by_id[session["id"]] = session
    s1 = by_id[f"{ASM_OLD}-session-2026-02"]
    assert s1["assembly_id"] == ASM_OLD
    assert (s1["start_date"], s1["end_date"]) == ("2026-02-16", "2026-03-13")
    assert s1["name"] == "令和8年第1回定例会"
    s4 = by_id[f"{ASM_NEW}-session-2026-09"]
    assert s4["assembly_id"] == ASM_NEW
    assert (s4["start_date"], s4["end_date"]) == ("2026-09-07", "2026-10-09")
    assert s4["name"] == "令和8年第4回定例会"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 122
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert set(proposal["sources"]) <= catalog_ids()
    s1 = [p for p in proposals if session_key(p) == "2026-02"]
    s4 = [p for p in proposals if session_key(p) == "2026-09"]
    assert len(s1) == 65
    assert len(s4) == 57
    assert all(p["assembly_id"] == ASM_OLD for p in s1)
    assert all(p["assembly_id"] == ASM_NEW for p in s4)
    assert all(p["outcome"] != "pending" for p in proposals)
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 117, "not_assessable": 5}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {"budget": 26, "ordinance": 46, "settlement": 14,
                     "other": 18, "personnel": 17, "resolution": 1}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    # FY2025 settlements: all 14 certified on 2026-10-09, none pending.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 14
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-10-09"
               for p in settlements)
    assert {p["proposal_number"] for p in settlements} == \
        {f"議案第{n}号" for n in range(33, 47)}
    # FY2026 initial budget.
    budget1 = by_number[("2026-02", "議案第1号")]
    assert budget1["kind"] == "budget" and budget1["outcome"] == "approved"
    assert budget1["title"] == "令和８年度山口市一般会計予算"
    assert budget1["decided_at"] == "2026-03-13"
    # Personnel bill decided early, on 2026-02-27.
    personnel50 = by_number[("2026-02", "議案第50号")]
    assert personnel50["kind"] == "personnel"
    assert personnel50["decided_at"] == "2026-02-27"
    # Consultations decided on the interim plenary days.
    assert by_number[("2026-02", "諮問第1号")]["decided_at"] == "2026-02-27"
    assert by_number[("2026-09", "諮問第1号")]["decided_at"] == "2026-09-17"
    # Settlement bills added on 2026-09-17.
    assert by_number[("2026-09", "議案第38号")]["submitted_at"] == "2026-09-17"
    # Committee bills.
    committee1 = by_number[("2026-02", "委員会提出議案第1号")]
    assert committee1["submitted_by"] == "committee"
    assert committee1["kind"] == "ordinance"
    committee4 = by_number[("2026-09", "委員会提出議案第1号")]
    assert committee4["submitted_by"] == "committee"
    assert committee4["kind"] == "resolution"


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 117
    voted = set()
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        voted.add(vote["proposal_id"])
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        # Minutes cross-check blocked (dbsr HTTP 429): method unknown.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "published"
        chair = CHAIRS[proposal["assembly_id"]]
        members = [mv["member_name"] for mv in vote["member_votes"]]
        assert chair not in members
        all_members = set().union(
            *FACTION_MEMBERS[proposal["assembly_id"]].values())
        assert set(members) == all_members - {chair}
        totals = vote["totals"]
        for position in ("for", "against", "abstained", "absent"):
            assert totals[position] == sum(
                1 for mv in vote["member_votes"]
                if mv["position"] == position)
        assert sum(totals.values()) + sum(
            1 for mv in vote["member_votes"]
            if mv["position"] == "excused") == len(members)
        key = (session_key(proposal), proposal["proposal_number"])
        if key in SPOT_TOTALS:
            assert (totals["for"], totals["against"], totals["abstained"],
                    totals["absent"]) == SPOT_TOTALS[key], key
    # Reports carry no vote record.
    reports = [p for p in proposals.values()
               if p["outcome"] == "not_assessable"]
    assert len(reports) == 5
    assert all(p["id"] not in voted for p in reports)


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 117 * 8
    by_vote = {}
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 117
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        faction_members = FACTION_MEMBERS[proposal["assembly_id"]]
        faction_of = {m: f for f, ms in faction_members.items() for m in ms}
        assert {r["faction_name"] for r in records} == set(faction_members)
        for r in records:
            assert r["member_count"] == len(faction_members[r["faction_name"]])
            exp_for = sum(1 for mv in vote["member_votes"]
                          if faction_of[mv["member_name"]] == r["faction_name"]
                          and mv["position"] == "for")
            exp_against = sum(
                1 for mv in vote["member_votes"]
                if faction_of[mv["member_name"]] == r["faction_name"]
                and mv["position"] == "against")
            assert (r["for_count"], r["against_count"]) == \
                (exp_for, exp_against)
            if exp_for > 0 and exp_against > 0:
                position = "split"
            elif exp_against == 0:
                position = "for"
            else:
                position = "against"
            assert r["position"] == position
        assert sum(r["for_count"] for r in records) == vote["totals"]["for"]
        assert sum(r["against_count"] for r in records) == \
            vote["totals"]["against"]


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 8
    for expense in expenses:
        jsonschema.validate(
            expense, load_schema("political_activity_expense.schema.json"))
        assert expense["fiscal_year"] == 2025
        assert expense["assembly_id"] == ASM_OLD
        assert expense["recipient_type"] == "faction"
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "in_person_only"
        assert len(expense["breakdown"]) == 10
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == \
            expense["spent_yen"]
        assert expense["granted_yen"] - expense["spent_yen"] == \
            expense["returned_yen"]
        assert set(expense["sources"]) <= catalog_ids()
    assert {e["recipient_name"] for e in expenses} == \
        set(S1_FACTION_MEMBERS)
    # Grant is 360,000 yen per serving member.
    for expense in expenses:
        size = len(S1_FACTION_MEMBERS[expense["recipient_name"]])
        assert expense["granted_yen"] == 360000 * size
    assert sum(e["granted_yen"] for e in expenses) == 11160000
    assert sum(e["spent_yen"] for e in expenses) == 6269314
    assert sum(e["returned_yen"] for e in expenses) == 4890686


def test_inspection_trips():
    trips = load("inspection_trips.json")
    assert len(trips) == 5
    for trip in trips:
        jsonschema.validate(trip, load_schema("inspection_trip.schema.json"))
        assert trip["assembly_id"] == ASM_OLD
        assert trip["report_status"] == "published"
        assert trip["cost_status"] == "not_published"
        assert trip["participant_count"] == len(trip["participants"])
        assert set(trip["sources"]) <= catalog_ids()
    by_id = {t["id"]: t for t in trips}
    soumu = by_id["jp-local-352039-inspection-2025-soumu"]
    assert (soumu["start_date"], soumu["end_date"]) == \
        ("2025-05-13", "2025-05-14")
    assert soumu["destinations"] == ["茨城県常総市", "埼玉県深谷市"]
    assert soumu["participant_count"] == 8
    unei = by_id["jp-local-352039-inspection-2025-gikai-unei"]
    assert unei["participant_count"] == 11
    assert (unei["start_date"], unei["end_date"]) == \
        ("2025-08-19", "2025-08-20")


def test_packets_and_profiles():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 122
    for packet in packets:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
    proposal_ids = {p["id"] for p in load("proposals.json")}
    assert {p["subject_id"] for p in packets} == proposal_ids
    # Every voted proposal's packet records the #706 minutes follow-up.
    voted_packets = [p for p in packets
                     if p["subject_id"] in
                     {v["proposal_id"] for v in load("votes.json")}]
    assert len(voted_packets) == 117
    assert all(p["open_questions"] and "#706" in p["open_questions"][0]
               for p in voted_packets)
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 2
    assert {p["subject_id"] for p in assembly_packets} == {ASM_OLD, ASM_NEW}
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 8
    trip_packets = load("inspection_evidence_packets.json")
    assert len(trip_packets) == 5
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 2
    for profile in profiles:
        jsonschema.validate(
            profile, load_schema("disclosure_profile.schema.json"))
        items = {i["item"]: i for i in profile["items"]}
        assert items["member_votes"]["availability"] == "published"
        assert items["faction_votes"]["availability"] == "not_published"
        assert items["political_activity_expense_receipts"][
            "availability"] == "restricted"
        assert items["inspection_trip_reports"][
            "availability"] == "published"
    assert {p["assembly_id"] for p in profiles} == {ASM_OLD, ASM_NEW}
