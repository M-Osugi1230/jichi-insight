"""Issue #1209: Shinjuku City assembly (cluster 26 stage 4) checks.

Pins the counts and cross-checks for the Shinjuku City Council data
taken from two sessions of the Reiwa 8 calendar: the 1st regular
session (令和8年第1回定例会, 2026-02-17 to 2026-03-24, 48 items),
which decided the FY2026 initial budgets on 2026-03-24 (the vote date
carried over from stage 1 for confirmation against the plenary
minutes), and the 3rd regular session (令和8年第3回定例会,
2026-09-16 to 2026-10-15, 30 items), the most recent completed
session, which certified all four FY2025 settlements.  The ward
publishes only faction-level for/against marks in the official
「議案の概要と審議結果」 PDF; member-level votes are not published,
so every vote is pinned with member_vote_availability=not_published,
member_votes=[] and totals=None.  The minutes search system is
JavaScript-driven and its full text could not be retrieved, so the
vote table's nature could not be cross-checked against the minutes
and every method is pinned as unknown, with the follow-up tracked
under Issue #706.  In the 1st session, bill No. 41 (国民健康保険条例)
carries a printed "1人反対" note inside the 立憲民主党・無所属クラブ
column, pinned as a split faction position with null counts.  The
faction composition changed mid-term: on 2026-07-08 れいわ新選組
新宿 renamed itself いのちの党 新宿 and 大門さちえ left 自民・参政
クラブ to form アップデート新宿, so the 3rd session has nine
factions (38 members) against eight in the 1st session.  FY2025
political activity expenses were granted to factions only (150,000
yen per member per month); every row's breakdown sum and balance
arithmetic was verified against the official summary PDF, whose
printed totals (granted 68,400,000 yen / spent 54,631,434 yen)
match the stage-0 figures.  Petitions and 陳情 results are published
only in the ward assembly newsletter; the issues covering these two
sessions could not be obtained, so no petition records are
registered yet (tracked under Issue #706).
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "shinjuku-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "shinjuku_city_assembly_sources.json"
ASM = "jp-local-131040-assembly-2023"
S1 = f"{ASM}-session-2026-02"
S3 = f"{ASM}-session-2026-09"
CATEGORIES = ["調査研究費", "研修費", "広報費", "広聴費", "要請・陳情活動費",
              "会議費", "資料費", "人件費", "事務費"]
FACTIONS_S1 = {
    "自民・参政クラブ": 9, "新宿区議会公明党": 8,
    "日本共産党新宿区議会議員団": 7, "新宿未来の会": 6,
    "立憲民主党・無所属クラブ": 3, "日本維新の会・新宿区議団": 2,
    "現役世代に優しい新宿・減税の会": 2, "れいわ新選組 新宿": 1,
}
FACTIONS_S3 = {
    "自民・参政クラブ": 8, "新宿区議会公明党": 8,
    "日本共産党新宿区議会議員団": 7, "新宿未来の会": 6,
    "立憲民主党・無所属クラブ": 3, "日本維新の会・新宿区議団": 2,
    "現役世代に優しい新宿・減税の会": 2, "いのちの党 新宿": 1,
    "アップデート新宿": 1,
}
# faction expense pins: name -> (granted, spent)
EXPENSE_PINS = {
    "自民・参政クラブ": (16050000, 15296611),
    "新宿区議会公明党": (14400000, 5845812),
    "日本共産党新宿区議会議員団": (12600000, 12135127),
    "新宿未来の会": (10800000, 8994117),
    "立憲民主党・無所属クラブ": (5400000, 5374240),
    "日本維新の会・新宿区議団": (3600000, 3502907),
    "現役世代に優しい新宿・減税の会": (3600000, 1737452),
    "れいわ新選組 新宿": (1800000, 1745168),
    "参政党新宿まなびとまもりの会": (150000, 0),
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def validate(schema_name, records):
    schema = load_schema(schema_name)
    for record in records:
        jsonschema.validate(record, schema)


def proposal(session_id, number):
    for record in load("proposals.json"):
        if record["session_id"] == session_id and record["proposal_number"] == number:
            return record
    raise AssertionError(number)


def faction_positions(session_id, number):
    pid = proposal(session_id, number)["id"]
    vote = next(v for v in load("votes.json") if v["proposal_id"] == pid)
    return {r["faction_name"]: r for r in load("faction_votes.json")
            if r["vote_id"] == vote["id"]}


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    records = catalog["records"]
    assert len(records) == 9
    ids = [r["id"] for r in records]
    assert len(set(ids)) == len(ids)
    for record in records:
        assert record["municipality_key"] == "shinjuku-city"
        assert record["url"].startswith(
            ("https://www.city.shinjuku.lg.jp/", "https://ssp.kaigiroku.net/"))


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    validate("assembly.schema.json", records)
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-131040"
    assert record["name"] == "新宿区議会"
    assert record["seat_count"] == 38
    assert record["term_start"] == "2023-05-01"
    assert record["term_end"] == "2027-04-30"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    # composition as of the Reiwa 8 1st regular session
    assert factions == FACTIONS_S1
    assert sum(factions.values()) == 38
    assert len(record["committees"]) == 5


def test_sessions():
    records = load("sessions.json")
    assert len(records) == 2
    validate("session.schema.json", records)
    by_id = {r["id"]: r for r in records}
    assert by_id[S1]["name"] == "令和8年第1回定例会"
    assert by_id[S1]["start_date"] == "2026-02-17"
    assert by_id[S1]["end_date"] == "2026-03-24"
    assert by_id[S3]["name"] == "令和8年第3回定例会"
    assert by_id[S3]["start_date"] == "2026-09-16"
    assert by_id[S3]["end_date"] == "2026-10-15"
    for record in records:
        assert record["session_type"] == "regular"


def test_proposals():
    records = load("proposals.json")
    assert len(records) == 78
    validate("proposal.schema.json", records)
    kinds = {}
    outcomes = {}
    per_session = {}
    for record in records:
        assert record["assembly_id"] == ASM
        kinds[record["kind"]] = kinds.get(record["kind"], 0) + 1
        outcomes[record["outcome"]] = outcomes.get(record["outcome"], 0) + 1
        per_session[record["session_id"]] = per_session.get(record["session_id"], 0) + 1
    assert per_session == {S1: 48, S3: 30}
    assert kinds == {"budget": 17, "ordinance": 40, "settlement": 4,
                     "personnel": 4, "resolution": 3, "other": 10}
    assert outcomes == {"approved": 71, "rejected": 7}
    # FY2026 initial budgets were passed in the 1st session on 2026-03-24
    for number in ("第1号議案", "第2号議案", "第3号議案", "第4号議案"):
        record = proposal(S1, number)
        assert record["kind"] == "budget"
        assert record["outcome"] == "approved"
        assert record["decided_at"] == "2026-03-24"
    # FY2025 settlements were all certified in the 3rd session
    for number in ("認定第1号", "認定第2号", "認定第3号", "認定第4号"):
        record = proposal(S3, number)
        assert record["kind"] == "settlement"
        assert record["outcome"] == "approved"
        assert record["decided_at"] == "2026-10-15"
    # member ordinance bills were voted down in both sessions
    for number in ("議員提出議案第1号", "議員提出議案第5号"):
        assert proposal(S1, number)["outcome"] == "rejected"
    for number in ("議員提出議案第11号", "議員提出議案第12号"):
        assert proposal(S3, number)["outcome"] == "rejected"


def test_votes_all_items_method_unknown():
    records = load("votes.json")
    assert len(records) == 78
    validate("vote.schema.json", records)
    proposal_ids = {p["id"] for p in load("proposals.json")}
    assert {v["proposal_id"] for v in records} == proposal_ids
    proposals = {p["id"]: p for p in load("proposals.json")}
    for vote in records:
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["outcome"] == proposals[vote["proposal_id"]]["outcome"]
        assert vote["vote_date"] == proposals[vote["proposal_id"]]["decided_at"]


def test_faction_votes_match_printed_marks():
    records = load("faction_votes.json")
    assert len(records) == 48 * 8 + 30 * 9
    validate("faction_vote.schema.json", records)
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    by_vote = {}
    for record in records:
        by_vote.setdefault(record["vote_id"], []).append(record)
    assert set(by_vote) == set(votes)
    for vote_id, faction_records in by_vote.items():
        session_id = proposals[votes[vote_id]["proposal_id"]]["session_id"]
        expected = FACTIONS_S1 if session_id == S1 else FACTIONS_S3
        assert {r["faction_name"]: r["member_count"] for r in faction_records} == expected
        assert sum(r["member_count"] for r in faction_records) == 38
        for record in faction_records:
            # the ward prints positions only, never faction counts
            assert record["for_count"] is None
            assert record["against_count"] is None
    # FY2026 general account budget: JCP and Reiwa against
    pos = faction_positions(S1, "第1号議案")
    assert pos["日本共産党新宿区議会議員団"]["position"] == "against"
    assert pos["れいわ新選組 新宿"]["position"] == "against"
    assert pos["自民・参政クラブ"]["position"] == "for"
    # bill No. 41: the printed "1人反対" note makes 民無ク a split
    pos = faction_positions(S1, "第41号議案")
    assert pos["立憲民主党・無所属クラブ"]["position"] == "split"
    assert pos["日本共産党新宿区議会議員団"]["position"] == "against"
    # FY2025 settlement: JCP and いのちの党 against, アップデート for
    pos = faction_positions(S3, "認定第1号")
    assert pos["日本共産党新宿区議会議員団"]["position"] == "against"
    assert pos["いのちの党 新宿"]["position"] == "against"
    assert pos["アップデート新宿"]["position"] == "for"
    # member bill No. 11 in the 3rd session: only JCP and いのち for
    pos = faction_positions(S3, "議員提出議案第11号")
    assert pos["日本共産党新宿区議会議員団"]["position"] == "for"
    assert pos["いのちの党 新宿"]["position"] == "for"
    assert pos["新宿区議会公明党"]["position"] == "against"


def test_expenses():
    records = load("political_activity_expenses.json")
    assert len(records) == 9
    validate("political_activity_expense.schema.json", records)
    total_granted = 0
    total_spent = 0
    for record in records:
        assert record["fiscal_year"] == 2025
        assert record["recipient_type"] == "faction"
        assert record["report_status"] == "published"
        granted, spent = EXPENSE_PINS[record["recipient_name"]]
        assert record["granted_yen"] == granted
        assert record["spent_yen"] == spent
        assert record["returned_yen"] == granted - spent
        assert [b["category"] for b in record["breakdown"]] == CATEGORIES
        assert sum(b["amount_yen"] for b in record["breakdown"]) == spent
        total_granted += granted
        total_spent += spent
    # printed totals of the official summary (stage-0 figures)
    assert total_granted == 68400000
    assert total_spent == 54631434


def test_inspection_trips_empty():
    assert load("inspection_trips.json") == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    validate("evidence_packet.schema.json", packets)


def test_disclosure_profile():
    records = load("disclosure_profiles.json")
    assert len(records) == 1
    validate("disclosure_profile.schema.json", records)
    items = {i["item"]: i for i in records[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "not_published"
    assert items["faction_votes"]["availability"] == "published"
    assert items["faction_votes"]["granularity"] == "faction"
    assert items["political_activity_expense_reports"]["granularity"] == "faction"
    assert items["meeting_minutes"]["availability"] == "published"
    assert items["petition_results"]["availability"] == "published"


def test_evidence_packets():
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    validate("evidence_packet.schema.json", assembly_packets)
    assert assembly_packets[0]["subject_id"] == ASM
    assert len(assembly_packets[0]["open_questions"]) == 3

    pv_packets = load("proposal_vote_evidence_packets.json")
    assert len(pv_packets) == 78
    validate("evidence_packet.schema.json", pv_packets)
    proposal_ids = {p["id"] for p in load("proposals.json")}
    assert {p["subject_id"] for p in pv_packets} == proposal_ids

    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 9
    validate("evidence_packet.schema.json", expense_packets)
    expense_ids = {e["id"] for e in load("political_activity_expenses.json")}
    assert {p["subject_id"] for p in expense_packets} == expense_ids


def test_all_referenced_sources_exist_in_catalog():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    catalog_ids = {r["id"] for r in catalog["records"]}
    used = set()
    for name in ("assembly_records.json", "sessions.json", "proposals.json",
                 "votes.json", "faction_votes.json",
                 "political_activity_expenses.json", "disclosure_profiles.json",
                 "assembly_evidence_packets.json",
                 "proposal_vote_evidence_packets.json",
                 "expense_evidence_packets.json",
                 "inspection_evidence_packets.json"):
        def walk(obj):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if key in ("sources", "source_ids") and isinstance(value, list):
                        used.update(value)
                    else:
                        walk(value)
            elif isinstance(obj, list):
                for value in obj:
                    walk(value)
        walk(load(name))
    assert used <= catalog_ids
