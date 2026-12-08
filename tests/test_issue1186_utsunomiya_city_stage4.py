"""Issue #1186: Utsunomiya City assembly (cluster 25 stage 4) checks.

Pins the counts and cross-checks for the Utsunomiya City Council data
taken from the Reiwa 8 3rd regular session (令和8年第3回定例会,
2026-08-27 to 2026-10-05) and the FY2025 political activity expense
summary published by the council.  The official vote table
(定例会会議結果, as of 2026-10-05) publishes member-level marks
(○ for, × against, 欠 absent, 退 walked out / abstained, 除 excused)
for all 40 items; the chair (岡本芳明) is shown with a slash and does
not vote, so member_votes cover the other 43 members.  Walkouts (退)
are pinned as abstained.  The minutes search system covers sessions
only up to the Reiwa 8 2nd regular session, so the vote table's nature
could not be cross-checked against the minutes of this session and
every vote method is pinned as unknown, with the follow-up tracked
under Issue #706.  The four FY2025 settlements (議案第120号〜第123号)
were all certified in this session and are pinned as approved.
陳情第72号 and the disciplinary motion against 出井昌子議員 were
referred to committees for continued review during the recess, so
they are pinned as pending with decided_at null; their recorded votes
are the votes on the continuation motions themselves, as the vote
table's footnote states.  The three 処分要求 were voted down
(1 for / 39 against) and are pinned as rejected.  FY2025 expenses were
granted to factions only (100,000 yen per member per month); the
official summary's income column includes deposit interest on top of
the grant, and every row's breakdown sum and balance arithmetic was
verified against the official summary PDF before registration.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "utsunomiya-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "utsunomiya_city_assembly_sources.json"
ASM = "jp-local-092011-assembly-2023"
SESSION = f"{ASM}-session-2026-08"
CATEGORIES = ["研究研修費", "調査活動費", "資料作成費", "資料購入費",
              "広報広聴費", "人件費", "事務費", "その他の経費"]
FACTION_COUNTS = {
    "自由民主党議員会": 18,
    "市民連合": 8,
    "公明党議員会": 6,
    "清風クラブ": 3,
    "日本共産党宇都宮市議員団": 3,
    "うつのみや維新": 3,
    "未来への架け橋": 1,
    "緑の地球": 1,
    "参政党政治参加を促す会": 1,
}
# proposal_number -> (for, against, abstained, absent) spot pins
SPOT_TOTALS = {
    "議案第100号": (39, 0, 3, 1),
    "議案第107号": (38, 3, 0, 2),
    "議案第120号": (36, 5, 0, 2),
    "陳情第69号": (0, 41, 0, 2),
    "陳情第71号": (12, 29, 0, 2),
    "陳情第72号": (36, 4, 0, 2),
    "議員案第7号": (35, 4, 2, 1),
    "議員案第10号": (38, 2, 0, 3),
}
# faction expense pins: name -> (granted, spent, returned, interest)
EXPENSE_PINS = {
    "自由民主党議員会": (22800000, 21045362, 1776601, 21963),
    "市民連合": (9600000, 8887360, 718185, 5545),
    "公明党議員会": (7200000, 3067631, 4137960, 5591),
    "清風クラブ": (3600000, 1935244, 1668581, 3825),
    "日本共産党宇都宮市議員団": (3600000, 3597741, 4385, 2126),
    "うつのみや維新": (3600000, 2477953, 1126414, 4367),
    "未来への架け橋": (1200000, 1166555, 33996, 551),
    "緑の地球": (1200000, 1192159, 9013, 1172),
    "参政党政治参加を促す会": (1200000, 484060, 716664, 724),
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def validate(schema_name, records):
    schema = load_schema(schema_name)
    for record in records:
        jsonschema.validate(record, schema)


def vote_for(proposal_id):
    for vote in load("votes.json"):
        if vote["proposal_id"] == proposal_id:
            return vote
    raise AssertionError(proposal_id)


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    records = catalog["records"]
    assert len(records) == 14
    ids = [r["id"] for r in records]
    assert len(set(ids)) == len(ids)
    for record in records:
        assert record["municipality_key"] == "utsunomiya-city"
        assert record["url"].startswith(
            ("https://www.city.utsunomiya.lg.jp/", "https://www.kensakusystem.jp/"))


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    validate("assembly.schema.json", records)
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-092011"
    assert record["name"] == "宇都宮市議会"
    assert record["seat_count"] == 45
    assert record["term_start"] == "2023-05-01"
    assert record["term_end"] == "2027-04-30"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == FACTION_COUNTS
    # 44 sitting members (one seat vacant) including the chair
    assert sum(factions.values()) == 44
    assert len(record["committees"]) == 6


def test_session():
    records = load("sessions.json")
    assert len(records) == 1
    validate("session.schema.json", records)
    record = records[0]
    assert record["id"] == SESSION
    assert record["assembly_id"] == ASM
    assert record["name"] == "令和8年第3回定例会"
    assert record["start_date"] == "2026-08-27"
    assert record["end_date"] == "2026-10-05"
    assert record["session_type"] == "regular"


def test_proposals():
    records = load("proposals.json")
    assert len(records) == 40
    validate("proposal.schema.json", records)
    kinds = {}
    outcomes = {}
    for record in records:
        assert record["assembly_id"] == ASM
        assert record["session_id"] == SESSION
        kinds[record["kind"]] = kinds.get(record["kind"], 0) + 1
        outcomes[record["outcome"]] = outcomes.get(record["outcome"], 0) + 1
    assert kinds == {
        "budget": 4, "settlement": 4, "ordinance": 9, "personnel": 3,
        "petition": 5, "resolution": 5, "other": 10,
    }
    assert outcomes == {"approved": 31, "rejected": 7, "pending": 2}
    by_number = {p["proposal_number"]: p for p in records}
    # FY2025 settlements were all certified in this session
    for number in ("議案第120号", "議案第121号", "議案第122号", "議案第123号"):
        assert by_number[number]["kind"] == "settlement"
        assert by_number[number]["outcome"] == "approved"
        assert by_number[number]["decided_at"] == "2026-10-01"
    # continued-review items stay pending with no decision date
    for number in ("陳情第72号", "懲罰動議"):
        assert by_number[number]["outcome"] == "pending"
        assert by_number[number]["decided_at"] is None
    # petitions are registered as resident petitions; rejected ones decided 10-01
    petitions = [p for p in records if p["kind"] == "petition"]
    assert len(petitions) == 5
    for petition in petitions:
        assert petition["submitted_by"] == "resident_petition"


def test_votes_all_items_method_unknown():
    records = load("votes.json")
    assert len(records) == 40
    validate("vote.schema.json", records)
    proposal_ids = {p["id"] for p in load("proposals.json")}
    assert {v["proposal_id"] for v in records} == proposal_ids
    for vote in records:
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "published"
        assert len(vote["member_votes"]) == 43
        names = {m["member_name"] for m in vote["member_votes"]}
        # the chair does not vote and is excluded
        assert "岡本芳明" not in names
        totals = vote["totals"]
        counted = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for member in vote["member_votes"]:
            if member["position"] in counted:
                counted[member["position"]] += 1
        assert totals == counted


def test_vote_spot_totals():
    by_number = {p["proposal_number"]: p for p in load("proposals.json")}
    for number, expected in SPOT_TOTALS.items():
        vote = vote_for(by_number[number]["id"])
        totals = vote["totals"]
        actual = (totals["for"], totals["against"], totals["abstained"], totals["absent"])
        assert actual == expected, number


def test_vote_member_spot_checks():
    by_number = {p["proposal_number"]: p for p in load("proposals.json")}

    def positions(number):
        vote = vote_for(by_number[number]["id"])
        return {m["member_name"]: m["position"] for m in vote["member_votes"]}

    # personnel item: the three JCP members walked out (abstained)
    pos = positions("議案第100号")
    for name in ("小室かな子", "原ちづる", "福田久美子"):
        assert pos[name] == "abstained"
    # resignation recommendation: the subject member is excused, two
    # 市民連合 members walked out
    pos = positions("議員案第7号")
    assert pos["保坂栄次"] == "excused"
    assert pos["横須賀咲紀"] == "abstained"
    assert pos["佐藤孝明"] == "abstained"
    assert pos["出井昌子"] == "against"
    # censure resolution: the subject member is excused
    pos = positions("議員案第8号")
    assert pos["出井昌子"] == "excused"
    # continuation votes: scope note present, outcome records the motion
    for number in ("陳情第72号", "懲罰動議"):
        vote = vote_for(by_number[number]["id"])
        assert vote["item_scope"] is not None
        assert vote["outcome"] == "approved"
        assert vote["vote_date"] == "2026-10-05"
    pos = positions("懲罰動議")
    assert pos["出井昌子"] == "excused"
    assert pos["茂木祐佳里"] == "against"
    # disciplinary requests were voted down 1-39; only the proposer for
    request = next(p for p in load("proposals.json")
                   if p["title"] == "若林芽育議員に対する処分要求について")
    vote = vote_for(request["id"])
    pos = {m["member_name"]: m["position"] for m in vote["member_votes"]}
    assert pos["出井昌子"] == "for"
    assert pos["若林芽育"] == "excused"
    totals = vote["totals"]
    assert (totals["for"], totals["against"]) == (1, 39)


def test_faction_votes_derived_from_member_votes():
    records = load("faction_votes.json")
    assert len(records) == 40 * 9
    validate("faction_vote.schema.json", records)
    votes = {v["id"]: v for v in load("votes.json")}
    by_vote = {}
    for record in records:
        by_vote.setdefault(record["vote_id"], []).append(record)
    assert set(by_vote) == set(votes)
    for vote_id, faction_records in by_vote.items():
        assert len(faction_records) == 9
        assert sum(r["member_count"] for r in faction_records) == 44
        totals = votes[vote_id]["totals"]
        assert sum(r["for_count"] for r in faction_records) == totals["for"]
        assert sum(r["against_count"] for r in faction_records) == totals["against"]
    # spot check: 議員案第7号 - 市民連合 6 for / 0 against (2 walked out),
    # 未来への架け橋 has no position because its only member was excused
    by_number = {p["proposal_number"]: p for p in load("proposals.json")}
    vote = vote_for(by_number["議員案第7号"]["id"])
    factions = {r["faction_name"]: r for r in by_vote[vote["id"]]}
    assert factions["市民連合"]["for_count"] == 6
    assert factions["市民連合"]["against_count"] == 0
    assert factions["日本共産党宇都宮市議員団"]["position"] == "against"
    assert factions["未来への架け橋"]["position"] == "unknown"
    assert factions["未来への架け橋"]["for_count"] == 0
    assert factions["未来への架け橋"]["against_count"] == 0


def test_expenses():
    records = load("political_activity_expenses.json")
    assert len(records) == 9
    validate("political_activity_expense.schema.json", records)
    total_granted = 0
    for record in records:
        assert record["fiscal_year"] == 2025
        assert record["recipient_type"] == "faction"
        assert record["report_status"] == "published"
        assert record["receipt_access"] == "online"
        granted, spent, returned, interest = EXPENSE_PINS[record["recipient_name"]]
        assert record["granted_yen"] == granted
        assert record["spent_yen"] == spent
        assert record["returned_yen"] == returned
        # income in the official summary = grant + deposit interest
        assert granted + interest - spent == returned
        assert [b["category"] for b in record["breakdown"]] == CATEGORIES
        assert sum(b["amount_yen"] for b in record["breakdown"]) == spent
        total_granted += granted
    assert total_granted == 54000000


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
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_reports"]["granularity"] == "faction"
    assert items["political_activity_expense_receipts"]["availability"] == "published"
    assert items["meeting_minutes"]["availability"] == "published"
    assert items["inspection_trip_reports"]["availability"] == "published"
    assert items["petition_results"]["availability"] == "published"


def test_evidence_packets():
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    validate("evidence_packet.schema.json", assembly_packets)
    assert assembly_packets[0]["subject_id"] == ASM
    assert len(assembly_packets[0]["open_questions"]) == 2

    pv_packets = load("proposal_vote_evidence_packets.json")
    assert len(pv_packets) == 40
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
