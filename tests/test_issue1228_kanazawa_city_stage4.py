"""Issue #1228: Kanazawa City assembly (cluster 27 stage 4) checks.

Pins the counts and cross-checks for the Kanazawa City Council data
taken from the Reiwa 8 September regular monthly session
(令和8年9月定例月議会, 2026-09-01 to 2026-09-15).  Kanazawa
publishes a member-level vote table in the council newsletter
No. 314 (2026-11-01), p. 17, only for the 12 items where the vote
split; the 23 unanimous items carry no member-level votes, so
nothing is reconstructed for them.  The three FY2025 settlement
items (proposal No. 43 and certifications Nos. 1-2) were referred
to the settlement special committees on 2026-09-11 and were still
under continued review when the December session opened, so they
are registered as pending with no vote records.  The vote method
stays unknown because the minutes system is a JavaScript
application whose text could not be fetched for a full cross-check
of the vote counts; the follow-up is tracked under Issue #706.
Membership is the full 38 seats: the two vacancies left in 2025
were filled by the March 2026 by-election (Arai Ichiro and
Kanamaru Naomi, identified from the vote-table roster and their
one-month political activity expense reports; direct confirmation
against the election board's official winners list is outstanding
and recorded as an open question).  Political activity expenses
are granted to individual members at 160,000 yen per month; the
FY2025 reports of 37 of the 38 members were located on the city
site and arithmetically verified (Onishi Katsutoshi's report could
not be located and is not registered).
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "kanazawa-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "kanazawa_city_assembly_sources.json"
ASM = "jp-local-172014-assembly-2023"
SESSION = f"{ASM}-session-2026-09"
FACTION_COUNTS = {
    "自由民主党金沢市議員会": 19,
    "みらい金沢": 5,
    "市民目線の会": 4,
    "公明党金沢市議員会": 4,
    "日本共産党金沢市議員団": 3,
    "創生かなざわ": 1,
    "金沢さくら会": 1,
    "結び会": 1,
}
FACTION_MEMBERS = {
    "自由民主党金沢市議員会": {
        "荒井一郎", "道上周太", "宇夛裕基", "大西克利", "柿本章博", "北幸栽",
        "上田雅大", "中川俊一", "小間井大祐", "坂本泰広", "高誠", "麦田徹",
        "前誠一", "下沢広伸", "野本正人", "久保洋子", "福田太郎", "横越徹",
        "高村佳伸",
    },
    "みらい金沢": {"黒口啓一郎", "川島美和", "坂本順子", "新谷博範", "森一敏"},
    "市民目線の会": {"金丸奈緒美", "高務淳弘", "熊野盛夫", "粟森慨"},
    "公明党金沢市議員会": {"坂秀明", "山本ひかる", "稲端明浩", "源野和清"},
    "日本共産党金沢市議員団": {"山下明希", "広田美代", "森尾嘉昭"},
    "創生かなざわ": {"玉野道"},
    "金沢さくら会": {"清水邦彦"},
    "結び会": {"喜成清恵"},
}
# Official FY2025 expense figures: (granted, spent, returned).
EXPENSES = {
    "荒井一郎": (160000, 114754, 45246),
    "道上周太": (1920000, 1429906, 492865),
    "宇夛裕基": (1920000, 1524410, 398361),
    "坂秀明": (1920000, 1211079, 745844),
    "山本ひかる": (1920000, 948091, 1008740),
    "黒口啓一郎": (1920000, 1548474, 371526),
    "川島美和": (1920000, 1806150, 113850),
    "金丸奈緒美": (160000, 10000, 150359),
    "高務淳弘": (1920000, 1804595, 115764),
    "喜成清恵": (1920000, 772944, 1147056),
    "山下明希": (1920000, 1332318, 626363),
    "坂本順子": (1920000, 1871437, 48563),
    "稲端明浩": (1920000, 1409554, 546277),
    "柿本章博": (1920000, 1918960, 3811),
    "北幸栽": (1920000, 2192418, 0),
    "上田雅大": (1920000, 1839079, 83692),
    "中川俊一": (1920000, 1504755, 418016),
    "小間井大祐": (1920000, 1452254, 470517),
    "坂本泰広": (1920000, 1727942, 195696),
    "高誠": (1920000, 2025133, 0),
    "麦田徹": (1920000, 1917977, 4795),
    "前誠一": (1920000, 1735579, 187193),
    "下沢広伸": (1920000, 1987308, 0),
    "新谷博範": (1920000, 2112117, 0),
    "広田美代": (1920000, 1563830, 394851),
    "熊野盛夫": (1920000, 1938154, 0),
    "清水邦彦": (1920000, 1926642, 0),
    "玉野道": (1920000, 2383882, 0),
    "粟森慨": (1920000, 1930136, 2022),
    "森尾嘉昭": (1920000, 1036870, 923273),
    "森一敏": (1920000, 1990600, 0),
    "源野和清": (1920000, 1767502, 188815),
    "野本正人": (1920000, 2317884, 0),
    "久保洋子": (1920000, 1823156, 99616),
    "福田太郎": (1920000, 1923316, 0),
    "横越徹": (1920000, 1434862, 487910),
    "高村佳伸": (1920000, 1755639, 167133),}
SPLIT_TOTALS = {
    "議案第28号": (34, 3, 0, 0),
    "議会議案第9号": (8, 29, 0, 0),
    "議会議案第10号": (8, 29, 0, 0),
    "議会議案第11号": (12, 25, 0, 0),
    "議会議案第12号": (15, 22, 0, 0),
    "議会議案第13号": (15, 22, 0, 0),
    "議会議案第14号": (15, 22, 0, 0),
    "議会議案第15号": (34, 3, 0, 0),
    "議会議案第16号": (34, 3, 0, 0),
    "動議": (35, 0, 1, 0),
    "請願第10号": (8, 29, 0, 0),
    "陳情第38号": (7, 30, 0, 0),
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
        entry["municipality_key"] == "kanazawa-city" for entry in records
    )
    # Newsletter, minutes system, term list, and 37 expense reports.
    assert len(records) == 40


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-172014"
    assert record["name"] == "金沢市議会"
    assert record["seat_count"] == 38
    assert record["term_start"] == "2023-05-02"
    assert record["term_end"] == "2027-05-01"
    by_name = {f["name"]: f["member_count"] for f in record["factions"]}
    assert by_name == FACTION_COUNTS
    assert sum(by_name.values()) == 38
    assert len(record["committees"]) == 6


def test_sessions():
    sessions = load("sessions.json")
    validate("session.schema.json", sessions)
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION
    assert session["name"] == "令和8年9月定例月議会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-01"
    assert session["end_date"] == "2026-09-15"


def test_proposals():
    proposals = load("proposals.json")
    validate("proposal.schema.json", proposals)
    assert len(proposals) == 38
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 2,
        "ordinance": 5,
        "other": 9,
        "personnel": 2,
        "settlement": 3,
        "resolution": 14,
        "petition": 3,
    }
    assert sum(1 for p in proposals if p["submitted_by"] == "executive") == 20
    assert sum(1 for p in proposals if p["submitted_by"] == "member") == 15
    assert sum(
        1 for p in proposals if p["submitted_by"] == "resident_petition"
    ) == 3
    assert all(p["session_id"] == SESSION for p in proposals)
    assert sum(1 for p in proposals if p["outcome"] == "approved") == 26
    assert sum(1 for p in proposals if p["outcome"] == "rejected") == 9
    assert sum(1 for p in proposals if p["outcome"] == "pending") == 3
    by_number = {p["proposal_number"]: p for p in proposals}
    # The three FY2025 settlement items are under continued review.
    for number in ("議案第43号", "認定第1号", "認定第2号"):
        p = by_number[number]
        assert p["kind"] == "settlement"
        assert p["outcome"] == "pending"
        assert p["submitted_at"] == "2026-09-01"
        assert p["decided_at"] is None
    # The two personnel items were additional proposals submitted
    # and decided on the final day.
    for number in ("議案第44号", "議案第45号"):
        p = by_number[number]
        assert p["submitted_at"] == "2026-09-15"
        assert p["decided_at"] == "2026-09-15"
    # The motion was submitted and decided on 2026-09-11.
    motion = by_number["動議"]
    assert motion["submitted_at"] == "2026-09-11"
    assert motion["decided_at"] == "2026-09-11"
    # Of the 14 member opinion bills, Nos. 9-14 were rejected and
    # Nos. 15-22 adopted.
    rejected = {n for n, p in by_number.items()
                if n.startswith("議会議案") and p["outcome"] == "rejected"}
    assert rejected == {f"議会議案第{n}号" for n in range(9, 15)}


def test_votes():
    votes = load("votes.json")
    validate("vote.schema.json", votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    by_number = {p["proposal_number"]: p for p in proposals.values()}
    # Vote records exist only for decided proposals (35 of 38);
    # the three pending settlements have none.
    decided = {pid for pid, p in proposals.items()
               if p["outcome"] != "pending"}
    assert len(votes) == 35
    assert {v["proposal_id"] for v in votes} == decided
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
            assert "坂本泰広" not in names
            f, a, abst, ab = SPLIT_TOTALS[prop["proposal_number"]]
            assert vote["totals"] == {
                "for": f, "against": a, "abstained": abst, "absent": ab,
            }
            counted = {}
            for mv in vote["member_votes"]:
                counted[mv["position"]] = counted.get(mv["position"], 0) + 1
            assert counted.get("for", 0) == f
            assert counted.get("against", 0) == a
            assert counted.get("abstained", 0) == abst
            assert counted.get("absent", 0) == ab
            # Excused members are excluded from the totals.
            assert "excused" not in vote["totals"]
        else:
            # Unanimous items: no member-level votes are published,
            # and nothing is reconstructed.
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
    # On proposal No. 28 only the three Communist members opposed.
    v28 = next(v for v in votes
               if v["proposal_id"] == by_number["議案第28号"]["id"])
    against28 = {mv["member_name"] for mv in v28["member_votes"]
                 if mv["position"] == "against"}
    assert against28 == {"山下明希", "広田美代", "森尾嘉昭"}
    # On the motion, the subject member was excused (recused) and
    # Mori Kazutoshi left the chamber (abstained).
    vmotion = next(v for v in votes
                   if v["proposal_id"] == by_number["動議"]["id"])
    by_name = {mv["member_name"]: mv["position"]
               for mv in vmotion["member_votes"]}
    assert by_name["喜成清恵"] == "excused"
    assert by_name["森一敏"] == "abstained"
    assert vmotion["vote_date"] == "2026-09-11"


def test_faction_votes():
    faction_votes = load("faction_votes.json")
    validate("faction_vote.schema.json", faction_votes)
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Derived for the 12 split items only: 12 x 8 factions.
    assert len(faction_votes) == 96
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
            if name in FACTION_MEMBERS[fv["faction_name"]]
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
    jcp28 = by_key[("議案第28号", "日本共産党金沢市議員団")]
    assert jcp28["position"] == "against"
    assert jcp28["for_count"] == 0 and jcp28["against_count"] == 3
    mirai12 = by_key[("議会議案第12号", "みらい金沢")]
    assert mirai12["position"] == "for"
    assert mirai12["for_count"] == 5
    # The one-member Musubi-kai faction's only member was excused
    # on the motion: 0 for / 0 against is registered as abstained,
    # following the Utsunomiya precedent for 0/0 factions.
    musubi = by_key[("動議", "結び会")]
    assert musubi["position"] == "abstained"
    assert musubi["for_count"] == 0 and musubi["against_count"] == 0
    assert musubi["member_count"] == 1
    jimin28 = by_key[("議案第28号", "自由民主党金沢市議員会")]
    # 18 for (chair excluded), member_count includes the chair.
    assert jimin28["for_count"] == 18
    assert jimin28["member_count"] == 19


def test_expenses():
    expenses = load("political_activity_expenses.json")
    validate("political_activity_expense.schema.json", expenses)
    # 37 of the 38 members: Onishi Katsutoshi's FY2025 report could
    # not be located in the city's published files.
    assert len(expenses) == 37
    by_name = {e["recipient_name"]: e for e in expenses}
    assert set(by_name) == set(EXPENSES)
    assert "大西克利" not in by_name
    for name, (granted, spent, returned) in EXPENSES.items():
        e = by_name[name]
        assert e["fiscal_year"] == 2025
        assert e["recipient_type"] == "member"
        assert e["granted_yen"] == granted
        assert e["spent_yen"] == spent
        assert e["returned_yen"] == returned
        assert e["receipt_access"] == "unknown"
        # The twelve official categories sum to the printed total.
        assert len(e["breakdown"]) == 12
        assert sum(b["amount_yen"] for b in e["breakdown"]) == spent
    # Full-year members received 1,920,000 yen; the two by-election
    # winners received one month (160,000 yen) for March 2026.
    assert by_name["荒井一郎"]["granted_yen"] == 160000
    assert by_name["金丸奈緒美"]["granted_yen"] == 160000
    assert sum(e["granted_yen"] for e in expenses) == 67520000
    assert sum(e["spent_yen"] for e in expenses) == 59989707
    assert sum(e["returned_yen"] for e in expenses) == 9438154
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
    assert profiles[0]["as_of"] == "2026-12-02"
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_reports"][
        "availability"] == "published"
    assert items["political_activity_expense_reports"][
        "granularity"] == "member"
    assert items["political_activity_expense_receipts"][
        "availability"] == "unknown"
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
    assert len(packets) == 77
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 38
    assert all(p["subject_type"] == "proposal" for p in vote_packets)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert {p["subject_id"] for p in vote_packets} == set(proposals)
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    # Open questions: the minutes cross-check for the vote method,
    # the unlocated expense report, the unconfirmed FY2025 receipt
    # publication, and the by-election winners' official record.
    assert len(assembly_packets[0]["open_questions"]) == 4
