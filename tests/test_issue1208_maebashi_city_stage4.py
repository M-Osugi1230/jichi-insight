"""Issue #1208: Maebashi City assembly (cluster 26 stage 4) checks.

Pins the counts and cross-checks for the Maebashi City Council data
taken from the Reiwa 8 3rd regular session (令和8年第3回定例会,
2026-09-01 to 2026-09-25).  Maebashi publishes a member-level vote
table only for the 15 items where the vote split (in the official
results PDF and in council newsletter No. 178, p. 11); the 25
unanimous items and the 9 opinion bills carry no member-level votes,
so nothing is reconstructed for them.  The vote table prints
proposal No. 117 in two rows whose marks for one member conflict;
the newsletter narrative (No. 117 was debated and voted on day 3,
2026-09-09) and the day-4 minutes roster (the member was absent on
2026-09-25) resolve it in favour of the 2026-09-09 row, and the
resolution is recorded in the evidence packets.  The vote method
stays unknown because a full cross-check of the vote counts against
the minutes text is still outstanding; the follow-up is tracked
under Issue #706.  Political activity expenses are granted to
factions at 100,000 yen per member per month; the FY2025 summary
table's arithmetic was verified for all ten factions, including the
Communist faction whose spending exceeded its income (printed
returned amount is -36,592 yen, registered as null because the
schema requires returned_yen >= 0; the figure is kept in its
evidence packet).
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "maebashi-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "maebashi_city_assembly_sources.json"
ASM = "jp-local-102016-assembly-2025"
SESSION = f"{ASM}-session-2026-09"
FACTION_COUNTS = {
    "前橋高志会": 10,
    "前橋令明": 9,
    "日本共産党前橋市議会議員団": 4,
    "公明党前橋市議会議員団": 4,
    "まえばし市民クラブ": 3,
    "前橋豊輪": 3,
    "七星": 1,
    "なないろ": 1,
    "無所属の会": 1,
    "暁鐘": 1,
    "無所属クラブ": 1,
}
# Official FY2025 expense figures: (granted, spent, returned).
# The Communist faction's printed returned amount is -36,592 yen
# (spending exceeded income including interest), registered null.
EXPENSES = {
    "前橋高志会": (15400000, 15357824, 47235),
    "前橋令明": (10800000, 9779334, 1026333),
    "日本共産党前橋市議会議員団": (4800000, 4838523, None),
    "公明党前橋市議会議員団": (4800000, 3124868, 1678922),
    "まえばし市民クラブ": (3600000, 2535622, 1066720),
    "七星": (1200000, 334088, 866921),
    "なないろ": (1200000, 406955, 793424),
    "無所属の会": (1200000, 445010, 755915),
    "暁鐘": (1200000, 658784, 541216),
    "無所属クラブ": (1200000, 232128, 969097),
}
SPLIT_TOTALS = {
    "議案第105号": (32, 4, 1),
    "議案第106号": (32, 4, 1),
    "議案第107号": (32, 4, 1),
    "議案第108号": (32, 4, 1),
    "議案第109号": (32, 4, 1),
    "議案第112号": (32, 4, 1),
    "議案第113号": (32, 4, 1),
    "議案第114号": (32, 4, 1),
    "議案第115号": (32, 4, 1),
    "議案第116号": (32, 4, 1),
    "議案第117号": (33, 4, 0),
    "議案第124号": (25, 11, 1),
    "議案第125号": (33, 4, 0),
    "議案第127号": (33, 4, 0),
    "報告第5号": (33, 4, 0),
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def validate(schema_name, records):
    schema = load_schema(schema_name)
    for record in records:
        jsonschema.validate(record, schema)


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    records = catalog["records"]
    ids = [entry["id"] for entry in records]
    assert len(ids) == len(set(ids))
    assert all(
        entry["municipality_key"] == "maebashi-city" for entry in records
    )
    assert len(records) == 13


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-102016"
    assert record["name"] == "前橋市議会"
    assert record["seat_count"] == 38
    assert record["term_start"] == "2025-02-23"
    assert record["term_end"] == "2029-02-22"
    by_name = {f["name"]: f["member_count"] for f in record["factions"]}
    assert by_name == FACTION_COUNTS
    assert sum(by_name.values()) == 38
    assert len(record["committees"]) == 5


def test_sessions():
    sessions = load("sessions.json")
    validate("session.schema.json", sessions)
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION
    assert session["name"] == "令和8年第3回定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-01"
    assert session["end_date"] == "2026-09-25"


def test_proposals():
    proposals = load("proposals.json")
    validate("proposal.schema.json", proposals)
    assert len(proposals) == 49
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "settlement": 12,
        "budget": 4,
        "ordinance": 8,
        "other": 11,
        "personnel": 5,
        "resolution": 9,
    }
    assert sum(1 for p in proposals if p["submitted_by"] == "executive") == 40
    assert sum(1 for p in proposals if p["submitted_by"] == "member") == 9
    assert all(p["session_id"] == SESSION for p in proposals)
    assert sum(1 for p in proposals if p["outcome"] == "approved") == 43
    assert sum(1 for p in proposals if p["outcome"] == "rejected") == 6
    assert sum(1 for p in proposals if p["outcome"] == "pending") == 0
    by_number = {p["proposal_number"]: p for p in proposals}
    # All twelve FY2025 settlements were certified on the final day;
    # none was left pending or uncertified.
    for n in range(105, 117):
        p = by_number[f"議案第{n}号"]
        assert p["kind"] == "settlement"
        assert p["outcome"] == "approved"
        assert p["submitted_at"] == "2026-09-01"
        assert p["decided_at"] == "2026-09-25"
    # Proposal No. 117 (supplementary budget) was voted on day 3
    # together with the 22 items whose committee referral was waived.
    assert by_number["議案第117号"]["decided_at"] == "2026-09-09"
    assert by_number["議案第124号"]["decided_at"] == "2026-09-25"
    # The five personnel items were additional proposals submitted
    # and decided on the final day.
    for n in range(139, 144):
        p = by_number[f"議案第{n}号"]
        assert p["submitted_at"] == "2026-09-25"
        assert p["decided_at"] == "2026-09-25"
    # Of the nine opinion bills, exactly Nos. 24-26 were adopted.
    adopted = {n for n, p in by_number.items()
               if n.startswith("意見書案") and p["outcome"] == "approved"}
    assert adopted == {"意見書案第24号", "意見書案第25号", "意見書案第26号"}


def test_votes():
    votes = load("votes.json")
    validate("vote.schema.json", votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    by_number = {p["proposal_number"]: p for p in proposals.values()}
    assert len(votes) == 49
    assert {v["proposal_id"] for v in votes} == set(proposals)
    for vote in votes:
        prop = proposals[vote["proposal_id"]]
        assert vote["outcome"] == prop["outcome"]
        assert vote["vote_date"] == prop["decided_at"]
        # The minutes cross-check is unfinished, so the nature of
        # the vote is not asserted: method unknown (Issue #706).
        assert vote["method"] == "unknown"
        if prop["proposal_number"] in SPLIT_TOTALS:
            assert vote["member_vote_availability"] == "published"
            # 37 voting members: all 38 members except the chair,
            # who does not take part in the vote (marked "/" in the
            # official table).
            assert len(vote["member_votes"]) == 37
            names = {mv["member_name"] for mv in vote["member_votes"]}
            assert "近藤登" not in names
            f, a, ab = SPLIT_TOTALS[prop["proposal_number"]]
            assert vote["totals"] == {
                "for": f, "against": a, "abstained": 0, "absent": ab,
            }
            counted = {}
            for mv in vote["member_votes"]:
                counted[mv["position"]] = counted.get(mv["position"], 0) + 1
            assert counted.get("for", 0) == f
            assert counted.get("against", 0) == a
            assert counted.get("absent", 0) == ab
        else:
            # Unanimous items and opinion bills: no member-level
            # votes are published, and nothing is reconstructed.
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
    # Proposal No. 117 follows the 2026-09-09 row: Arai Mica voted
    # for (she was absent on 2026-09-25 per the day-4 minutes).
    v117 = next(v for v in votes
                if v["proposal_id"] == by_number["議案第117号"]["id"])
    arai = next(mv for mv in v117["member_votes"]
                if mv["member_name"] == "新井美加")
    assert arai["position"] == "for"
    # On proposal No. 124 the Reimei faction voted against as a bloc.
    v124 = next(v for v in votes
                if v["proposal_id"] == by_number["議案第124号"]["id"])
    reimei = {"小渕一明", "堤波志芽", "横山勝彦", "林幸一", "市村均光",
              "佐藤祥平", "木部秀人", "下田一成", "水野芳宣"}
    for mv in v124["member_votes"]:
        if mv["member_name"] in reimei:
            assert mv["position"] == "against"


def test_faction_votes():
    faction_votes = load("faction_votes.json")
    validate("faction_vote.schema.json", faction_votes)
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Derived for the 15 split items only: 15 x 11 factions.
    assert len(faction_votes) == 165
    split_vote_ids = {
        v["id"] for v in votes.values()
        if v["member_vote_availability"] == "published"
    }
    assert {fv["vote_id"] for fv in faction_votes} == split_vote_ids
    for fv in faction_votes:
        assert fv["member_count"] == FACTION_COUNTS[fv["faction_name"]]
        vote = votes[fv["vote_id"]]
        members = {mv["member_name"]: mv["position"]
                   for mv in vote["member_votes"]}
        faction_members = [
            name for name in members
            if name in _faction_members(fv["faction_name"])
        ]
        assert fv["for_count"] == sum(
            1 for n in faction_members if members[n] == "for")
        assert fv["against_count"] == sum(
            1 for n in faction_members if members[n] == "against")
    by_key = {}
    for fv in faction_votes:
        number = proposals[votes[fv["vote_id"]]["proposal_id"]][
            "proposal_number"]
        by_key[(number, fv["faction_name"])] = fv
    jcp105 = by_key[("議案第105号", "日本共産党前橋市議会議員団")]
    assert jcp105["position"] == "against"
    assert jcp105["for_count"] == 0 and jcp105["against_count"] == 4
    reimei124 = by_key[("議案第124号", "前橋令明")]
    assert reimei124["position"] == "against"
    assert reimei124["against_count"] == 9
    takashi124 = by_key[("議案第124号", "前橋高志会")]
    # 8 for (chair excluded, one member absent), member_count is 10.
    assert takashi124["position"] == "for"
    assert takashi124["for_count"] == 8
    assert takashi124["member_count"] == 10


def _faction_members(faction_name):
    return {
        "前橋高志会": {"小曽根英明", "藤江彰", "富田公隆", "新井美加", "窪田出",
                       "須賀博史", "林倫史", "小川真太郎", "関俊夫"},
        "前橋令明": {"小渕一明", "堤波志芽", "横山勝彦", "林幸一", "市村均光",
                     "佐藤祥平", "木部秀人", "下田一成", "水野芳宣"},
        "日本共産党前橋市議会議員団": {"近藤好枝", "小林久子", "吉田直弘", "吉原大輔"},
        "公明党前橋市議会議員団": {"中里武", "高橋照代", "石塚武", "明野康剛"},
        "まえばし市民クラブ": {"角田修一", "三森和也", "大澤智之"},
        "前橋豊輪": {"山田秀明", "間仁田諭", "吉田博昭"},
        "七星": {"中林章"},
        "なないろ": {"入澤繭子"},
        "無所属の会": {"宮崎裕紀子"},
        "暁鐘": {"岸川知己"},
        "無所属クラブ": {"阿久澤萌"},
    }[faction_name]


def test_expenses():
    expenses = load("political_activity_expenses.json")
    validate("political_activity_expense.schema.json", expenses)
    assert len(expenses) == 10
    by_name = {e["recipient_name"]: e for e in expenses}
    assert set(by_name) == set(EXPENSES)
    for name, (granted, spent, returned) in EXPENSES.items():
        e = by_name[name]
        assert e["fiscal_year"] == 2025
        assert e["recipient_type"] == "faction"
        assert e["granted_yen"] == granted
        assert e["spent_yen"] == spent
        assert e["returned_yen"] == returned
        assert e["receipt_access"] == "online"
        # The eight official categories sum to the printed total.
        assert len(e["breakdown"]) == 8
        assert sum(b["amount_yen"] for b in e["breakdown"]) == spent
    # The printed grant total across the ten factions.
    assert sum(e["granted_yen"] for e in expenses) == 45400000
    packets = load("expense_evidence_packets.json")
    assert len(packets) == 10
    jcp = next(p for p in packets
               if p["subject_id"] == by_name[
                   "日本共産党前橋市議会議員団"]["id"])
    assert len(jcp["open_questions"]) == 1


def test_inspection_trips():
    trips = load("inspection_trips.json")
    validate("inspection_trip.schema.json", trips)
    # Committee inspection reports are published, but no individual
    # trip records are registered at this stage.
    assert trips == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    assert packets[0]["subject_id"] == ASM


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    validate("disclosure_profile.schema.json", profiles)
    assert len(profiles) == 1
    assert profiles[0]["as_of"] == "2026-12-02"
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_reports"][
        "availability"] == "published"
    assert items["political_activity_expense_receipts"][
        "availability"] == "published"
    assert items["meeting_minutes"]["availability"] == "published"
    assert items["inspection_trip_reports"]["availability"] == "published"
    assert items["petition_results"]["availability"] == "published"


def test_evidence_packets():
    packets = []
    for name in (
        "assembly_evidence_packets.json",
        "proposal_vote_evidence_packets.json",
        "expense_evidence_packets.json",
        "inspection_evidence_packets.json",
    ):
        packets.extend(load(name))
    validate("evidence_packet.schema.json", packets)
    assert len(packets) == 61
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 49
    assert all(p["subject_type"] == "proposal" for p in vote_packets)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert {p["subject_id"] for p in vote_packets} == set(proposals)
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    # Open questions: the minutes cross-check for the vote method,
    # the duplicated No. 117 row in the city's table, and the
    # current roster's vacancy.
    assert len(assembly_packets[0]["open_questions"]) == 3
