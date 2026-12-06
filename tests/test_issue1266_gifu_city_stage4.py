"""Issue #1266: Gifu City assembly (cluster 29 stage 4) checks.

Pins the counts and cross-checks for the Gifu City Council data taken
from the Reiwa 8 first regular session (令和8年第1回（3月）定例会,
2026-03-05 to 2026-03-27, which decided the FY2026 initial budgets)
and the Reiwa 8 fourth regular session (令和8年第4回（9月）定例会,
2026-09-01 to 2026-09-25, which certified the FY2025 settlements).
Gifu publishes a member-level vote table (議案等に対する賛否の状況)
for every decided item: 52 items decided on 2026-03-27 and 28 items
decided on 2026-09-10 / 2026-09-25.  The chair (竹市勲) is marked
"-" (does not take part in the vote) in every row and is excluded
from the member votes.  The three March 報第1-3号 items (専決処分
reports approved on 2026-03-16) are not covered by the vote table,
so no member votes are registered for them.  The vote method stays
unknown because the minutes search system (dbsr) returned HTTP 429
and the vote table could not be cross-checked against the minutes;
the follow-up is tracked under Issue #706.  Membership changed
during the year: 37 members in March (seat 35 vacant), then 36 in
September after Minowa Mitsuaki died on 2026-09-17 (seat 17 vacant);
the September table for the 2026-09-10 vote still lists 37 members.
FY2025 political activity expenses are published per member (36
reports) plus one faction report (日本共産党岐阜市議会議員団); all
37 were arithmetically verified.  Douke Yasunari, elected in the
2026-02-01 by-election, has no FY2025 report in the city's list.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "gifu-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "gifu_city_assembly_sources.json"
ASM = "jp-local-212016-assembly-2023"
SESS_M = f"{ASM}-session-2026-03"
SESS_S = f"{ASM}-session-2026-09"
# Faction composition as of 2026-09-25 (36 members, 2 vacancies).
FACTION_COUNTS = {
    "自民岐阜": 16,
    "岐阜市議会公明党": 5,
    "岐阜市民クラブ": 4,
    "健やか緑政": 3,
    "日本共産党岐阜市議会議員団": 2,
    "にじいろ": 1,
    "日本維新の会岐阜市議会": 1,
    "無所属": 4,
}
# Membership as of the March 2026 vote (37 members).
MEMBERS_MARCH = {
    "自民岐阜": {
        "日比野浩之", "橋爪大", "佐藤幸太", "野本琢磨", "熊田由弘",
        "浅野雅樹", "箕輪光顕", "黒田育宏", "若山貴嗣", "石井浩二",
        "大野一生", "谷藤錦司", "須田眞", "杉山利夫", "竹市勲",
        "浅野裕司", "高橋正",
    },
    "岐阜市議会公明党": {"河合智美", "小堀将大", "江崎洋子", "西垣信康", "辻孝子"},
    "岐阜市民クラブ": {"小森忠良", "石原宏基", "富田耕二", "松原和生"},
    "健やか緑政": {"可児隆", "田中成佳", "服部勝弘"},
    "日本共産党岐阜市議会議員団": {"森下満寿美", "堀田信夫"},
    "にじいろ": {"原菜穂子"},
    "日本維新の会岐阜市議会": {"林大貴"},
    "無所属": {"披田麻衣", "大塚翔太", "石川宗一郎", "道家康生"},
}
# From September: Minowa (Jimin) is gone.
MEMBERS_SEPT = {
    f: (members - {"箕輪光顕"} if f == "自民岐阜" else members)
    for f, members in MEMBERS_MARCH.items()
}
# Official FY2025 expense figures: (granted, spent, returned).
# Three reports (Kani, Nomoto, Hattori) print remainder 0 although
# spending exceeds the grant; they are registered as printed.
# Hibino took office on 2026-02-02 (by-election), hence 2 months.
EXPENSES = {
    "渡辺貴郎": (1650000, 1434332, 215668),
    "和田直也": (750000, 403998, 346002),
    "日本共産党岐阜市議会議員団": (3600000, 1985352, 1614648),
    "林大貴": (1800000, 1306677, 493323),
    "可児隆": (1800000, 1851724, 0),
    "披田麻衣": (1800000, 964442, 835558),
    "大塚翔太": (1800000, 1564358, 235642),
    "日比野浩之": (300000, 11348, 288652),
    "橋爪大": (1800000, 1443047, 356953),
    "佐藤幸太": (1800000, 850067, 949933),
    "野本琢磨": (1800000, 1848611, 0),
    "熊田由弘": (1800000, 1173260, 626740),
    "河合智美": (1800000, 372239, 1427761),
    "原菜穂子": (1800000, 1784615, 15385),
    "小森忠良": (1800000, 1777851, 22149),
    "石原宏基": (1800000, 1028273, 771727),
    "富田耕二": (1800000, 463702, 1336298),
    "石川宗一郎": (1800000, 1232499, 567501),
    "浅野雅樹": (1800000, 1797310, 2690),
    "箕輪光顕": (1800000, 367661, 1432339),
    "黒田育宏": (1800000, 1698540, 101460),
    "若山貴嗣": (1800000, 1755377, 44623),
    "石井浩二": (1800000, 667121, 1132879),
    "小堀将大": (1800000, 759817, 1040183),
    "江崎洋子": (1800000, 526088, 1273912),
    "西垣信康": (1800000, 651991, 1148009),
    "辻孝子": (1800000, 462771, 1337229),
    "松原和生": (1800000, 1403041, 396959),
    "大野一生": (1800000, 413001, 1386999),
    "谷藤錦司": (1800000, 1496310, 303690),
    "須田眞": (1800000, 733240, 1066760),
    "杉山利夫": (1800000, 294370, 1505630),
    "竹市勲": (1800000, 1356514, 443486),
    "浅野裕司": (1800000, 696746, 1103254),
    "高橋正": (1800000, 684927, 1115073),
    "田中成佳": (1800000, 1583577, 216423),
    "服部勝弘": (1800000, 1966674, 0),
}
SPOT_TOTALS = {
    (SESS_M, "第1号議案"): (28, 7, 0, 1),
    (SESS_M, "請願第1号"): (11, 24, 0, 1),
    (SESS_M, "市議第2号議案"): (11, 24, 0, 1),
    (SESS_M, "市議第3号議案"): (11, 24, 0, 1),
    (SESS_S, "報第11号"): (36, 0, 0, 0),
    (SESS_S, "第65号議案"): (28, 7, 0, 0),
    (SESS_S, "第83号議案"): (28, 7, 0, 0),
    (SESS_S, "第86号議案"): (31, 4, 0, 0),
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
    assert all(entry["municipality_key"] == "gifu-city" for entry in records)
    # 12 assembly/expense index records + 37 expense reports.
    assert len(records) == 49


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-212016"
    assert record["name"] == "岐阜市議会"
    assert record["seat_count"] == 38
    assert record["term_start"] == "2023-05-02"
    assert record["term_end"] == "2027-05-01"
    by_name = {f["name"]: f["member_count"] for f in record["factions"]}
    assert by_name == FACTION_COUNTS
    # 36 sitting members as of 2026-09-25; two seats are vacant.
    assert sum(by_name.values()) == 36
    assert len(record["committees"]) == 6


def test_sessions():
    sessions = load("sessions.json")
    validate("session.schema.json", sessions)
    assert len(sessions) == 2
    by_id = {s["id"]: s for s in sessions}
    march = by_id[SESS_M]
    assert march["name"] == "令和8年第1回（3月）定例会"
    assert march["session_type"] == "regular"
    assert march["start_date"] == "2026-03-05"
    assert march["end_date"] == "2026-03-27"
    sept = by_id[SESS_S]
    assert sept["name"] == "令和8年第4回（9月）定例会"
    assert sept["start_date"] == "2026-09-01"
    assert sept["end_date"] == "2026-09-25"


def test_proposals():
    proposals = load("proposals.json")
    validate("proposal.schema.json", proposals)
    assert len(proposals) == 83
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 25,
        "ordinance": 33,
        "other": 13,
        "settlement": 5,
        "personnel": 4,
        "resolution": 2,
        "petition": 1,
    }
    assert sum(1 for p in proposals if p["submitted_by"] == "executive") == 79
    assert sum(1 for p in proposals if p["submitted_by"] == "member") == 2
    assert sum(1 for p in proposals if p["submitted_by"] == "committee") == 1
    assert sum(
        1 for p in proposals if p["submitted_by"] == "resident_petition"
    ) == 1
    assert sum(1 for p in proposals if p["session_id"] == SESS_M) == 55
    assert sum(1 for p in proposals if p["session_id"] == SESS_S) == 28
    # Nothing is pending: the FY2025 settlements were all certified
    # on 2026-09-25.
    assert all(p["outcome"] != "pending" for p in proposals)
    assert sum(1 for p in proposals if p["outcome"] == "approved") == 80
    assert sum(1 for p in proposals if p["outcome"] == "rejected") == 3
    by_key = {(p["session_id"], p["proposal_number"]): p for p in proposals}
    for number in ("第83号議案", "第87号議案", "第88号議案", "第89号議案",
                   "第90号議案"):
        p = by_key[(SESS_S, number)]
        assert p["kind"] == "settlement"
        assert p["outcome"] == "approved"
        assert p["submitted_at"] == "2026-09-01"
        assert p["decided_at"] == "2026-09-25"
    # March personnel items were submitted and decided on the final day.
    for number in ("第46号議案", "第47号議案", "第48号議案"):
        p = by_key[(SESS_M, number)]
        assert p["kind"] == "personnel"
        assert p["submitted_at"] == "2026-03-27"
        assert p["decided_at"] == "2026-03-27"
    p91 = by_key[(SESS_S, "第91号議案")]
    assert p91["submitted_at"] == "2026-09-25"
    assert p91["decided_at"] == "2026-09-25"
    # The FY2026 general account budget is March proposal No. 1.
    p1 = by_key[(SESS_M, "第1号議案")]
    assert p1["kind"] == "budget"
    assert p1["title"] == "令和8年度岐阜市一般会計予算"
    assert p1["submitted_at"] == "2026-03-05"
    assert p1["decided_at"] == "2026-03-27"
    # The three March 専決処分 reports were approved on 2026-03-16.
    for number in ("報第1号", "報第2号", "報第3号"):
        p = by_key[(SESS_M, number)]
        assert p["kind"] == "other"
        assert p["outcome"] == "approved"
        assert p["decided_at"] == "2026-03-16"
    petition = by_key[(SESS_M, "請願第1号")]
    assert petition["kind"] == "petition"
    assert petition["outcome"] == "rejected"
    assert petition["submitted_at"] == "2026-03-05"


def test_votes():
    votes = load("votes.json")
    validate("vote.schema.json", votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 83
    assert {v["proposal_id"] for v in votes} == set(proposals)
    published = 0
    for vote in votes:
        prop = proposals[vote["proposal_id"]]
        assert vote["outcome"] == prop["outcome"]
        assert vote["vote_date"] == prop["decided_at"]
        # The minutes cross-check could not be done (the minutes
        # system returned HTTP 429), so the method stays unknown
        # (Issue #706).
        assert vote["method"] == "unknown"
        if vote["member_vote_availability"] == "published":
            published += 1
            members = MEMBERS_MARCH if prop["session_id"] == SESS_M else (
                MEMBERS_MARCH if prop["proposal_number"] == "報第11号"
                else MEMBERS_SEPT)
            all_names = set().union(*members.values())
            names = {mv["member_name"] for mv in vote["member_votes"]}
            # Every sitting member except the chair, who is marked
            # "-" in the official table.
            assert names == all_names - {"竹市勲"}
            counted = {}
            for mv in vote["member_votes"]:
                counted[mv["position"]] = counted.get(mv["position"], 0) + 1
            assert vote["totals"] == {
                "for": counted.get("for", 0),
                "against": counted.get("against", 0),
                "abstained": counted.get("abstained", 0),
                "absent": counted.get("absent", 0),
            }
            assert "excused" not in vote["totals"]
            key = (prop["session_id"], prop["proposal_number"])
            if key in SPOT_TOTALS:
                f, a, abst, ab = SPOT_TOTALS[key]
                assert vote["totals"] == {
                    "for": f, "against": a, "abstained": abst, "absent": ab,
                }
        else:
            # The March 報第1-3号 approvals: member votes are not
            # published, and nothing is reconstructed.
            assert prop["session_id"] == SESS_M
            assert prop["proposal_number"] in ("報第1号", "報第2号", "報第3号")
            assert vote["member_votes"] == []
            assert vote["totals"] is None
    assert published == 80
    # Minowa Mitsuaki was absent for every March final-day vote.
    march_votes = [
        v for v in votes
        if proposals[v["proposal_id"]]["session_id"] == SESS_M
        and v["member_vote_availability"] == "published"
    ]
    assert len(march_votes) == 52
    for v in march_votes:
        by_name = {mv["member_name"]: mv["position"]
                   for mv in v["member_votes"]}
        assert by_name["箕輪光顕"] == "absent"


def test_faction_votes():
    faction_votes = load("faction_votes.json")
    validate("faction_vote.schema.json", faction_votes)
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Derived for the 80 published votes only: 80 x 8 factions.
    assert len(faction_votes) == 640
    published_ids = {
        v["id"] for v in votes.values()
        if v["member_vote_availability"] == "published"
    }
    assert {fv["vote_id"] for fv in faction_votes} == published_ids
    for fv in faction_votes:
        vote = votes[fv["vote_id"]]
        prop = proposals[vote["proposal_id"]]
        members_map = MEMBERS_MARCH if (
            prop["session_id"] == SESS_M
            or prop["proposal_number"] == "報第11号") else MEMBERS_SEPT
        faction_members = members_map[fv["faction_name"]]
        # member_count covers the whole faction, chair included.
        assert fv["member_count"] == len(faction_members)
        positions = {mv["member_name"]: mv["position"]
                     for mv in vote["member_votes"]}
        f = sum(1 for n in faction_members if positions.get(n) == "for")
        a = sum(1 for n in faction_members if positions.get(n) == "against")
        assert fv["for_count"] == f
        assert fv["against_count"] == a
        expected = ("split" if f > 0 and a > 0 else "for" if a == 0 and f > 0
                    else "against" if f == 0 and a > 0 else "abstained")
        assert fv["position"] == expected
    by_key = {}
    for fv in faction_votes:
        prop = proposals[votes[fv["vote_id"]]["proposal_id"]]
        by_key[(prop["session_id"], prop["proposal_number"],
                fv["faction_name"])] = fv
    # On the FY2026 general budget the Communists, Midori and Nijiiro
    # opposed; Jimin shows 15 for out of 17 members (chair excluded,
    # Minowa absent).
    jcp = by_key[(SESS_M, "第1号議案", "日本共産党岐阜市議会議員団")]
    assert jcp["position"] == "against"
    assert jcp["for_count"] == 0 and jcp["against_count"] == 2
    jimin = by_key[(SESS_M, "第1号議案", "自民岐阜")]
    assert jimin["position"] == "for"
    assert jimin["for_count"] == 15
    assert jimin["member_count"] == 17
    # In September Jimin is down to 16 members after Minowa's death.
    jimin_s = by_key[(SESS_S, "第83号議案", "自民岐阜")]
    assert jimin_s["member_count"] == 16
    assert jimin_s["for_count"] == 15


def test_expenses():
    expenses = load("political_activity_expenses.json")
    validate("political_activity_expense.schema.json", expenses)
    # 36 member reports + 1 faction report, as published by the city.
    assert len(expenses) == 37
    by_name = {e["recipient_name"]: e for e in expenses}
    assert set(by_name) == set(EXPENSES)
    # Douke Yasunari (by-election, 2026-02-01) has no published
    # FY2025 report and is not registered.
    assert "道家康生" not in by_name
    for name, (granted, spent, returned) in EXPENSES.items():
        e = by_name[name]
        assert e["fiscal_year"] == 2025
        assert e["granted_yen"] == granted
        assert e["spent_yen"] == spent
        assert e["returned_yen"] == returned
        assert e["receipt_access"] == "online"
        # The eight official categories sum to the printed total.
        assert len(e["breakdown"]) == 8
        assert sum(b["amount_yen"] for b in e["breakdown"]) == spent
    faction = by_name["日本共産党岐阜市議会議員団"]
    assert faction["recipient_type"] == "faction"
    assert sum(1 for e in expenses if e["recipient_type"] == "member") == 36
    packets = load("expense_evidence_packets.json")
    assert len(packets) == 37


def test_inspection_trips():
    trips = load("inspection_trips.json")
    validate("inspection_trip.schema.json", trips)
    # The publication status of inspection reports was not confirmed
    # at this stage, so no individual trip records are registered.
    assert trips == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    assert packets[0]["subject_id"] == ASM


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    validate("disclosure_profile.schema.json", profiles)
    assert len(profiles) == 1
    assert profiles[0]["as_of"] == "2026-12-06"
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
    assert items["inspection_trip_reports"]["availability"] == "unknown"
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
    assert len(packets) == 122
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 83
    assert all(p["subject_type"] == "proposal" for p in vote_packets)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert {p["subject_id"] for p in vote_packets} == set(proposals)
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    # Open questions: the minutes cross-check for the vote method,
    # Douke's unlisted FY2025 expense report, and the unconfirmed
    # inspection-trip report publication.
    assert len(assembly_packets[0]["open_questions"]) == 3
