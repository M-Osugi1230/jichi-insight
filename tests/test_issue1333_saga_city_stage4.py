"""Issue #1333: Saga City assembly (cluster 33 stage 4) checks.

Pins the counts and cross-checks for the Saga City Council data
taken from the Reiwa 8 February regular session (令和8年2月定例会,
2026-02-26 to 2026-03-24, which decided the FY2026 initial budget)
and the Reiwa 8 September regular session (令和8年9月定例会,
2026-09-01 to 2026-09-29, which certified the FY2025 settlements).
The council publishes member-level votes only for split items, in
the council newsletter (さが市議会だより) table "賛否が分かれた
議案等の採決結果" (○ for, ● against, 退 left seat, 欠 absent; the
chair does not take part in the vote).  The plenary minutes for
2026-03-03, 2026-03-24 and 2026-09-29 were cross-checked: every
split item was decided by a standing vote (起立採決) and every
other item by the no-objection procedure (異議なし), so the 14
published votes are method=standing and the remaining 73 votes are
method=voice with member_vote_availability=not_published (member
votes are not reconstructed).  All 9 FY2025 settlements were
certified on 2026-09-29, so no settlement is pending.  Political
activity expenses are granted to factions at 50,000 yen per member
per month and the FY2025 reports were put on voluntary public
disclosure on 2026-07-13, but the expenses page is temporarily
suspended, so no amount records are registered (tracked in #706).
Committee inspection reports are not published independently, so
inspection_trips is empty.
"""

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "saga-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "saga_city_assembly_sources.json"
ASM = "jp-local-412015-assembly-2025"
CHAIR = "松永幹哉"
FACTION_MEMBERS = {
    "自民さが": {"松永幹哉", "中尾和幸", "稲葉嵩広", "川﨑健二", "宮﨑健",
                 "江原新子", "川副龍之介", "江頭弘美", "千綿正明", "西岡義広"},
    "自民市政会": {"山田宏一郎", "山崎純", "岡山香織", "藤井英貴", "永渕史孝",
                   "諸冨八千代", "山口弘展", "重田音彦", "黒田利人"},
    "ネットワーク佐賀": {"江口由里子", "草場健次", "德永文子", "藤田佳典", "山田誠一郎"},
    "公明党": {"吉川正剛", "中島妙子", "村岡卓", "野中宣明"},
    "自民清流": {"御厨洋行", "西岡真一", "重松徹", "平原嘉德"},
    "市民共同": {"山下明子"},
    "日本共産党": {"山本愛"},
    "STEP-UP FOR SAGA": {"南里朱美"},
    "参政党": {"山下勝也"},
}
ALL_MEMBERS = set().union(*FACTION_MEMBERS.values())
FACTION_OF = {m: f for f, ms in FACTION_MEMBERS.items() for m in ms}
# Published per-member totals: (session, number) -> (for, against, absent)
SPLIT_TOTALS = {
    ("2026-02", "第1号議案修正案"): (8, 27, 0),
    ("2026-02", "第1号議案"): (28, 7, 0),
    ("2026-02", "第2号議案"): (33, 2, 0),
    ("2026-02", "第4号議案"): (33, 2, 0),
    ("2026-02", "第21号議案"): (33, 1, 1),
    ("2026-02", "第22号議案"): (33, 2, 0),
    ("2026-02", "第27号議案"): (33, 2, 0),
    ("2026-02", "第31号議案"): (33, 2, 0),
    ("2026-02", "意見書第1号"): (3, 32, 0),
    ("2026-09", "第64号議案"): (34, 1, 0),
    ("2026-09", "第65号議案"): (34, 1, 0),
    ("2026-09", "第67号議案"): (34, 1, 0),
    ("2026-09", "第73号議案"): (34, 1, 0),
    ("2026-09", "第79号議案"): (34, 1, 0),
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
    assert len(catalog["records"]) == 14
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "saga-city" for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 36
    assert record["term_start"] == "2025-10-23"
    assert record["term_end"] == "2029-10-22"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {n: len(m) for n, m in FACTION_MEMBERS.items()}
    assert sum(factions.values()) == 36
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
    assert (feb["start_date"], feb["end_date"]) == ("2026-02-26", "2026-03-24")
    assert feb["name"] == "令和8年2月定例会"
    sep = by_id[f"{ASM}-session-2026-09"]
    assert (sep["start_date"], sep["end_date"]) == ("2026-09-01", "2026-09-29")
    assert sep["name"] == "令和8年9月定例会"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 87
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    feb = [p for p in proposals if session_key(p) == "2026-02"]
    sep = [p for p in proposals if session_key(p) == "2026-09"]
    assert len(feb) == 46
    assert len(sep) == 41
    assert all(p["outcome"] != "pending" for p in proposals)
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 85, "rejected": 2}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {"budget": 23, "ordinance": 19, "settlement": 9,
                     "other": 15, "personnel": 19, "resolution": 1,
                     "amendment": 1}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    # FY2025 settlements: all 9 certified on 2026-09-29, none pending.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 9
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-09-29"
               for p in settlements)
    # FY2026 initial budget passed as proposed; its amendment rejected.
    budget = by_number[("2026-02", "第1号議案")]
    assert budget["kind"] == "budget" and budget["outcome"] == "approved"
    assert budget["title"] == "令和8年度佐賀市一般会計予算"
    amendment = by_number[("2026-02", "第1号議案修正案")]
    assert amendment["kind"] == "amendment" and amendment["outcome"] == "rejected"
    assert amendment["parent_proposal_id"] == budget["id"]
    assert amendment["submitted_by"] == "member"
    # The only other rejection is the opinion paper.
    opinion = by_number[("2026-02", "意見書第1号")]
    assert opinion["kind"] == "resolution" and opinion["outcome"] == "rejected"
    # Consultations are registered as personnel with approval (決定).
    consultations = [p for p in proposals
                     if p["proposal_number"].endswith("号諮問")]
    assert len(consultations) == 8
    assert all(p["kind"] == "personnel" and p["outcome"] == "approved"
               for p in consultations)
    # Assembly-submitted items come from the steering committee.
    p40 = by_number[("2026-02", "第40号議案")]
    p41 = by_number[("2026-02", "第41号議案")]
    assert p40["submitted_by"] == "committee"
    assert p41["submitted_by"] == "committee"


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 87
    assert {v["proposal_id"] for v in votes} == set(proposals)
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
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
    assert len(published) == 14
    # In September all five split items were opposed only by 山下明子.
    for vote in published:
        proposal = proposals[vote["proposal_id"]]
        if session_key(proposal) == "2026-09":
            against = [mv["member_name"] for mv in vote["member_votes"]
                       if mv["position"] == "against"]
            assert against == ["山下明子"]
    # The one absence: 山田誠一郎 on 第21号議案 (2026-03-03).
    v21 = next(v for v in votes
               if proposals[v["proposal_id"]]["proposal_number"] == "第21号議案")
    absent = [mv["member_name"] for mv in v21["member_votes"]
              if mv["position"] == "absent"]
    assert absent == ["山田誠一郎"]


def test_faction_votes():
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 14 * 9
    by_vote = {}
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 14
    sizes = {n: len(m) for n, m in FACTION_MEMBERS.items()}
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        assert vote["member_vote_availability"] == "published"
        assert {r["faction_name"] for r in records} == set(FACTION_MEMBERS)
        for r in records:
            # member_count includes the chair for 自民さが.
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
    # FY2025 expense amounts cannot be retrieved online while the
    # expenses page is suspended, so no amount records are made.
    assert load("political_activity_expenses.json") == []
    # No independent committee inspection reports are published.
    assert load("inspection_trips.json") == []


def test_packets_and_profile():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 87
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
        "not_published"
    assert "月額5万円" in items["political_activity_expense_reports"]["note"]
    assert items["inspection_trip_reports"]["availability"] == "not_published"
