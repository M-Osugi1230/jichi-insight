"""Issue #1347: Oita City assembly (cluster 34 stage 4) checks.

Pins the counts and cross-checks for the Oita City Council data
taken from the Reiwa 8 1st regular session (令和8年第1回定例会,
2026-03-05 to 2026-03-26, which decided the FY2026 initial budget)
and the Reiwa 8 3rd regular session (令和8年第3回定例会,
2026-09-01 to 2026-09-28, which certified the FY2025 settlements).
The council publishes member-level votes only for split items, in
the council newsletter (おおいた市議会だより) table "賛否一覧表"
(○ for, × against; the chair is shown with a slash because the
chair does not take part in the vote).  The plenary minutes for
2026-03-26 (第8号), 2026-09-15 (第5号) and 2026-09-28 (第6号) were
cross-checked against the newsletter tables: every split item was
decided in one batch by a standing vote (起立採決) and every other
item by the no-objection procedure (異議なし), so the 20 published
votes are method=standing and the remaining 72 votes are
method=voice with member_vote_availability=not_published (member
votes are not reconstructed).  In the 3rd session the ordinary
items were decided on 2026-09-15 and only the FY2025 settlements
(議第101-103号) on the closing day 2026-09-28; all three
settlements were certified, so no settlement is pending.  Two
petitions newly submitted in the 3rd session remain under
continuing review (pending) and have no vote records.  Political
activity expenses are granted to factions at 100,000 yen per
member per month; the city publishes only an assembly-wide FY2025
aggregate online (granted 51,800,000 yen, spent 38,378,848 yen,
returned 13,421,152 yen, cross-checked against the published
category breakdown), while per-faction reports are viewable only
in person at the council secretariat, so no per-faction amount
records are registered (tracked in #706).  Committee inspection
reports are not published independently, so inspection_trips is
empty.
"""

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "oita-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "oita_city_assembly_sources.json"
ASM = "jp-local-442011-assembly-2025"
CHAIR = "田島寛信"
FACTION_MEMBERS = {
    "自由民主党": {"大津將嘉", "平本泉", "牧貴宏", "進義和", "長野辰生",
                   "倉掛賢裕", "田島寛信", "二宮博", "藤田敬治", "永松弘基",
                   "板倉永紀", "仲道俊寿", "秦野恭義"},
    "地域政党おおいた": {"直野里子", "衛藤延洋"},
    "日本共産党": {"斉藤由美子", "岩崎貴博"},
    "無所属": {"高松大樹"},
    "ネットワークみらい": {"成迫研太", "野上恵子", "うつのみや陽子", "馬見塚剛",
                           "甲斐高之", "スカルリーパー・エイジ", "帆秋誠悟",
                           "宮邉和弘", "髙野博幸", "日小田良二"},
    "Oita市民クラブ": {"岩川義枝", "野尻哲雄"},
    "新市民クラブ": {"吉川直樹", "阿部邦彦", "堤英貴", "堀嘉徳", "大石祥一",
                     "仲家孝治", "高橋弘巳"},
    "公明党": {"安東美奈子", "平田友章", "橋本敬広", "川邉浩子", "国宗浩",
               "今山裕之"},
}
ALL_MEMBERS = set().union(*FACTION_MEMBERS.values())
FACTION_OF = {m: f for f, ms in FACTION_MEMBERS.items() for m in ms}
# Published per-member totals: (session, number) -> (for, against, absent)
SPLIT_TOTALS = {
    ("2026-03", "議第1号"): (40, 2, 0),
    ("2026-03", "議第2号"): (40, 2, 0),
    ("2026-03", "議第5号"): (40, 2, 0),
    ("2026-03", "議第8号"): (40, 2, 0),
    ("2026-03", "議第10号"): (40, 2, 0),
    ("2026-03", "議第11号"): (40, 2, 0),
    ("2026-03", "議第12号"): (40, 2, 0),
    ("2026-03", "議第16号"): (40, 2, 0),
    ("2026-03", "議第25号"): (40, 2, 0),
    ("2026-03", "議第26号"): (40, 2, 0),
    ("2026-03", "議第27号"): (40, 2, 0),
    ("2026-03", "議第29号"): (40, 2, 0),
    ("2026-03", "議第37号"): (40, 2, 0),
    ("2026-09", "議第79号"): (40, 2, 0),
    ("2026-09", "議第85号"): (40, 2, 0),
    ("2026-09", "議第86号"): (40, 2, 0),
    ("2026-09", "議第101号"): (40, 2, 0),
    ("2026-09", "議第102号"): (40, 2, 0),
    ("2026-09", "議第103号"): (40, 2, 0),
    ("2026-09", "令和8年請願第2号"): (2, 40, 0),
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
    assert len(catalog["records"]) == 16
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "oita-city" for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 44
    assert record["term_start"] == "2025-03-10"
    assert record["term_end"] == "2029-03-09"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {n: len(m) for n, m in FACTION_MEMBERS.items()}
    # One seat (no. 3) is vacant: 43 sitting members for 44 seats.
    assert sum(factions.values()) == 43
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
        by_id[session["id"]] = session
    first = by_id[f"{ASM}-session-2026-03"]
    assert (first["start_date"], first["end_date"]) == ("2026-03-05", "2026-03-26")
    assert first["name"] == "令和8年第1回定例会"
    third = by_id[f"{ASM}-session-2026-09"]
    assert (third["start_date"], third["end_date"]) == ("2026-09-01", "2026-09-28")
    assert third["name"] == "令和8年第3回定例会"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 94
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    first = [p for p in proposals if session_key(p) == "2026-03"]
    third = [p for p in proposals if session_key(p) == "2026-09"]
    assert len(first) == 63
    assert len(third) == 31
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 84, "rejected": 4, "withdrawn": 4,
                        "pending": 2}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {"budget": 15, "ordinance": 29, "other": 32,
                     "settlement": 3, "personnel": 4, "petition": 11}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    # FY2025 settlements: all 3 certified on 2026-09-28, none pending.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 3
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-09-28"
               for p in settlements)
    # FY2026 initial budget passed as proposed on the closing day.
    budget = by_number[("2026-03", "議第1号")]
    assert budget["kind"] == "budget" and budget["outcome"] == "approved"
    assert budget["title"] == "令和8年度大分市一般会計予算"
    assert budget["decided_at"] == "2026-03-26"
    # Ordinary 3rd-session items were decided on 2026-09-15, not 09-28.
    p79 = by_number[("2026-09", "議第79号")]
    assert p79["decided_at"] == "2026-09-15"
    p104 = by_number[("2026-09", "議第104号")]
    assert p104["kind"] == "personnel" and p104["submitted_at"] == "2026-09-15"
    assert p104["decided_at"] == "2026-09-15"
    # The two pending items are the petitions newly submitted in the
    # 3rd session and kept under continuing review.
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert {p["proposal_number"] for p in pending} == \
        {"令和8年請願第3号", "令和8年陳情第5号"}
    assert all(p["decided_at"] is None for p in pending)
    # Petitions and reports (陳情 included) use resident_petition /
    # executive submitters respectively.
    petitions = [p for p in proposals if p["kind"] == "petition"]
    assert all(p["submitted_by"] == "resident_petition" for p in petitions)
    report = by_number[("2026-03", "報第1号")]
    assert report["submitted_by"] == "executive"
    assert report["outcome"] == "approved"


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 92
    decided = {pid for pid, p in proposals.items()
               if p["outcome"] != "pending"}
    assert {v["proposal_id"] for v in votes} == decided
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        # Withdrawn petitions were closed by approving the withdrawal,
        # so their vote outcome is "approved" (cf. Matsuyama City).
        expected = "approved" if proposal["outcome"] == "withdrawn" \
            else proposal["outcome"]
        assert vote["outcome"] == expected
        assert vote["vote_date"] == proposal["decided_at"]
        key = (session_key(proposal), proposal["proposal_number"])
        if key in SPLIT_TOTALS:
            assert vote["method"] == "standing"
            assert vote["member_vote_availability"] == "published"
            members = [mv["member_name"] for mv in vote["member_votes"]]
            assert CHAIR not in members
            assert set(members) == ALL_MEMBERS - {CHAIR}
            totals = vote["totals"]
            assert totals["for"] == sum(
                1 for mv in vote["member_votes"] if mv["position"] == "for")
            assert totals["against"] == sum(
                1 for mv in vote["member_votes"] if mv["position"] == "against")
            assert totals["absent"] == sum(
                1 for mv in vote["member_votes"] if mv["position"] == "absent")
            assert totals["abstained"] == 0
            assert (totals["for"], totals["against"], totals["absent"]) == \
                SPLIT_TOTALS[key], key
        else:
            assert vote["method"] == "voice"
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
    published = [v for v in votes
                 if v["member_vote_availability"] == "published"]
    assert len(published) == 20
    # Every split bill was opposed only by the two JCP members.
    for vote in published:
        proposal = proposals[vote["proposal_id"]]
        if proposal["kind"] != "petition":
            against = {mv["member_name"] for mv in vote["member_votes"]
                       if mv["position"] == "against"}
            assert against == {"斉藤由美子", "岩崎貴博"}
    # The rejected petition was supported only by 地域政党おおいた.
    petition_vote = next(
        v for v in votes
        if proposals[v["proposal_id"]]["proposal_number"] == "令和8年請願第2号")
    supporters = {mv["member_name"] for mv in petition_vote["member_votes"]
                  if mv["position"] == "for"}
    assert supporters == {"直野里子", "衛藤延洋"}
    assert petition_vote["outcome"] == "rejected"


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 20 * 8
    by_vote = {}
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 20
    sizes = {n: len(m) for n, m in FACTION_MEMBERS.items()}
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        assert vote["member_vote_availability"] == "published"
        assert {r["faction_name"] for r in records} == set(FACTION_MEMBERS)
        for r in records:
            # member_count includes the chair for 自由民主党.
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


def test_expenses_and_trips_empty():
    # Only an assembly-wide FY2025 aggregate is published online;
    # per-faction reports are viewable in person only, so no
    # per-faction amount records are made.
    assert load("political_activity_expenses.json") == []
    # No independent committee inspection reports are published.
    assert load("inspection_trips.json") == []


def test_packets_and_profile():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 94
    for packet in packets:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 1
    assert expense_packets[0]["open_questions"]
    trip_packets = load("inspection_evidence_packets.json")
    assert len(trip_packets) == 1
    profile = load("disclosure_profiles.json")
    assert len(profile) == 1
    jsonschema.validate(profile[0], load_schema("disclosure_profile.schema.json"))
    items = {i["item"]: i for i in profile[0]["items"]}
    assert items["member_votes"]["availability"] == "published"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_reports"]["availability"] == \
        "published"
    assert "月額10万円" in items["political_activity_expense_reports"]["note"]
    assert "51,800,000円" in items["political_activity_expense_reports"]["note"]
    assert items["inspection_trip_reports"]["availability"] == "not_published"
