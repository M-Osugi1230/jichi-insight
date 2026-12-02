"""Issue #1247: Fukui City assembly (cluster 28 stage 4) checks.

Pins the counts and cross-checks for the Fukui City Council data
taken from the Reiwa 8 September regular session (令和8年9月定例会,
2026-08-31 to 2026-09-25).  The council newsletter No. 243
(2026-11-25), p. 15, publishes a member-level vote table only for
the four items where the vote split (proposal Nos. 81, 85 and 95
and petition No. 12); the marks in that table are votes on the
committee chairs' reports, so the petition - whose report was
"should not be adopted" - is inverted when registered as positions
on the petition itself.  The minutes were fetched through the
minutes-system API and cross-checked: the four split items were
decided by standing vote and the other 17 decided items by voice
vote (no objection), so the methods are standing/voice rather than
unknown.  The five FY2025 settlement items (proposal Nos. 99-103)
were referred to a settlement special committee on 2026-09-25 for
continued review during the recess and are registered as pending
with no vote records; they are not certified.  Political activity
expenses are granted to both factions and members under the
ordinance, but the official FY2025 publication covers only the 31
individual member reports (150,000 yen per month, 1,800,000 yen
each); all 31 were arithmetically verified, and the four members
whose printed category totals exceed the grant are registered as
printed with returned_yen 0.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "fukui-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "fukui_city_assembly_sources.json"
ASM = "jp-local-182010-assembly-2023"
SESSION = f"{ASM}-session-2026-09"
FACTION_COUNTS = {
    "一真会": 13,
    "市民クラブ": 6,
    "新政会": 5,
    "公明党": 3,
    "日本共産党": 2,
    "無所属": 2,
}
FACTION_MEMBERS = {
    "一真会": {
        "見谷喜代三", "皆川信正", "青木幹雄", "今村辰和", "堀江廣海",
        "八田一以", "池上優徳", "寺島恭也", "榊原光賀", "葛野早智代",
        "浦上逸人", "漆﨑與", "佐野弘",
    },
    "市民クラブ": {
        "堀川秀樹", "村田耕一", "玉村正人", "酒井良樹", "髙田稔浩",
        "宮岡勝也",
    },
    "新政会": {"野嶋祐記", "奥島光晴", "伊藤洋一", "藤田諭", "田中義乃"},
    "公明党": {"下畑健二", "菅生敬一", "津田かおり"},
    "日本共産党": {"鈴木正樹", "山田文葉"},
    "無所属": {"近藤實", "岩佐武彦"},
}
# Member positions on the item itself, from newsletter No. 243 p. 15.
AGAINST = {
    "議案第81号": {"青木幹雄", "鈴木正樹", "山田文葉"},
    "議案第85号": {"青木幹雄", "鈴木正樹", "山田文葉"},
    "議案第95号": {"鈴木正樹", "山田文葉", "近藤實"},
}
PETITION_FOR = {"青木幹雄", "鈴木正樹", "山田文葉"}
# Official FY2025 expense figures: name -> spent total.
EXPENSE_SPENT = {
    "宮岡勝也": 1788848, "佐野弘": 1849117, "髙田稔浩": 2892225,
    "漆﨑與": 1603706, "浦上逸人": 2391302, "葛野早智代": 1185935,
    "榊原光賀": 1588805, "酒井良樹": 1620432, "山田文葉": 1171977,
    "寺島恭也": 2127067, "津田かおり": 1208586, "岩佐武彦": 920871,
    "池上優徳": 1565388, "菅生敬一": 1534987, "近藤實": 1799665,
    "八田一以": 1391832, "玉村正人": 1453108, "田中義乃": 443706,
    "藤田諭": 1144371, "伊藤洋一": 853429, "村田耕一": 1143867,
    "堀江廣海": 1370657, "下畑健二": 1654354, "奥島光晴": 593210,
    "鈴木正樹": 1177998, "今村辰和": 1330879, "野嶋祐記": 1551146,
    "青木幹雄": 1360947, "堀川秀樹": 1473924, "皆川信正": 1725684,
    "見谷喜代三": 1189642,
}
OVER_GRANT = {"佐野弘", "髙田稔浩", "浦上逸人", "寺島恭也"}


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
        entry["municipality_key"] == "fukui-city" for entry in records
    )
    # Results page/PDF, newsletter, minutes, roster, factions,
    # committees, expense page/PDF and the term list.
    assert len(records) == 10


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-182010"
    assert record["name"] == "福井市議会"
    assert record["seat_count"] == 32
    assert record["term_start"] == "2023-05-02"
    assert record["term_end"] == "2027-05-01"
    by_name = {f["name"]: f["member_count"] for f in record["factions"]}
    assert by_name == FACTION_COUNTS
    # 31 sitting members; one seat (No. 32) is vacant.
    assert sum(by_name.values()) == 31
    assert len(record["committees"]) == 7


def test_sessions():
    sessions = load("sessions.json")
    validate("session.schema.json", sessions)
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION
    assert session["name"] == "令和8年9月定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-08-31"
    assert session["end_date"] == "2026-09-25"


def test_proposals():
    proposals = load("proposals.json")
    validate("proposal.schema.json", proposals)
    # 25 mayoral proposals plus one petition; the 11 reports
    # (報告第22号-第32号) are not voted items and are not registered.
    assert len(proposals) == 26
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 3,
        "ordinance": 4,
        "other": 11,
        "settlement": 5,
        "personnel": 2,
        "petition": 1,
    }
    assert sum(1 for p in proposals if p["submitted_by"] == "executive") == 25
    assert sum(
        1 for p in proposals if p["submitted_by"] == "resident_petition"
    ) == 1
    assert all(p["session_id"] == SESSION for p in proposals)
    assert sum(1 for p in proposals if p["outcome"] == "approved") == 20
    assert sum(1 for p in proposals if p["outcome"] == "rejected") == 1
    assert sum(1 for p in proposals if p["outcome"] == "pending") == 5
    by_number = {p["proposal_number"]: p for p in proposals}
    # The five FY2025 settlement items are under continued review,
    # not certified.
    for n in range(99, 104):
        p = by_number[f"議案第{n}号"]
        assert p["kind"] == "settlement"
        assert p["outcome"] == "pending"
        assert p["submitted_at"] == "2026-09-25"
        assert p["decided_at"] is None
    # Proposal No. 98 was an additional final-day submission.
    p98 = by_number["議案第98号"]
    assert p98["submitted_at"] == "2026-09-25"
    assert p98["decided_at"] == "2026-09-25"
    petition = by_number["請願第12号"]
    assert petition["outcome"] == "rejected"
    assert petition["submitted_at"] == "2026-08-31"


def test_votes():
    votes = load("votes.json")
    validate("vote.schema.json", votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Vote records exist only for decided proposals (21 of 26);
    # the five pending settlements have none.
    decided = {pid for pid, p in proposals.items()
               if p["outcome"] != "pending"}
    assert len(votes) == 21
    assert {v["proposal_id"] for v in votes} == decided
    standing = [v for v in votes if v["method"] == "standing"]
    voice = [v for v in votes if v["method"] == "voice"]
    assert len(standing) == 4
    assert len(voice) == 17
    for vote in votes:
        prop = proposals[vote["proposal_id"]]
        assert vote["outcome"] == prop["outcome"]
        assert vote["vote_date"] == prop["decided_at"] == "2026-09-25"
        if prop["proposal_number"] in AGAINST or (
            prop["proposal_number"] == "請願第12号"
        ):
            assert vote["method"] == "standing"
            assert vote["member_vote_availability"] == "published"
            # 30 voting members: all 31 sitting members except the
            # chair, who does not take part in the vote.
            assert len(vote["member_votes"]) == 30
            by_name = {mv["member_name"]: mv["position"]
                       for mv in vote["member_votes"]}
            assert "野嶋祐記" not in by_name
            if prop["proposal_number"] == "請願第12号":
                fors = {n for n, pos in by_name.items() if pos == "for"}
                assert fors == PETITION_FOR
                assert vote["totals"] == {
                    "for": 3, "against": 27, "abstained": 0, "absent": 0,
                }
            else:
                against = {n for n, pos in by_name.items()
                           if pos == "against"}
                assert against == AGAINST[prop["proposal_number"]]
                assert vote["totals"] == {
                    "for": 27, "against": 3, "abstained": 0, "absent": 0,
                }
            assert "excused" not in vote["totals"]
        else:
            # No member-level votes are published for the unanimous
            # items, and nothing is reconstructed.
            assert vote["method"] == "voice"
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None


def test_faction_votes():
    faction_votes = load("faction_votes.json")
    validate("faction_vote.schema.json", faction_votes)
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Derived for the four split items only: 4 x 6 factions.
    assert len(faction_votes) == 24
    published_vote_ids = {
        v["id"] for v in votes.values()
        if v["member_vote_availability"] == "published"
    }
    assert {fv["vote_id"] for fv in faction_votes} == published_vote_ids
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
    isshin81 = by_key[("議案第81号", "一真会")]
    assert isshin81["position"] == "split"
    assert isshin81["for_count"] == 12 and isshin81["against_count"] == 1
    jcp81 = by_key[("議案第81号", "日本共産党")]
    assert jcp81["position"] == "against"
    assert jcp81["for_count"] == 0 and jcp81["against_count"] == 2
    # The chair belongs to Shinseikai: 4 voting members of 5.
    shinsei81 = by_key[("議案第81号", "新政会")]
    assert shinsei81["position"] == "for"
    assert shinsei81["for_count"] == 4
    assert shinsei81["member_count"] == 5
    mushozoku95 = by_key[("議案第95号", "無所属")]
    assert mushozoku95["position"] == "split"
    assert mushozoku95["for_count"] == 1
    assert mushozoku95["against_count"] == 1
    # Petition positions are on the petition itself (inverted from
    # the newsletter's report-relative marks).
    isshin_p = by_key[("請願第12号", "一真会")]
    assert isshin_p["position"] == "split"
    assert isshin_p["for_count"] == 1 and isshin_p["against_count"] == 12
    jcp_p = by_key[("請願第12号", "日本共産党")]
    assert jcp_p["position"] == "for"
    assert jcp_p["for_count"] == 2 and jcp_p["against_count"] == 0


def test_expenses():
    expenses = load("political_activity_expenses.json")
    validate("political_activity_expense.schema.json", expenses)
    # All 31 sitting members' FY2025 reports are published in one
    # official file; no faction reports are included in it.
    assert len(expenses) == 31
    by_name = {e["recipient_name"]: e for e in expenses}
    assert set(by_name) == set(EXPENSE_SPENT)
    for name, spent in EXPENSE_SPENT.items():
        e = by_name[name]
        assert e["fiscal_year"] == 2025
        assert e["recipient_type"] == "member"
        assert e["granted_yen"] == 1800000
        assert e["spent_yen"] == spent
        assert e["receipt_access"] == "unknown"
        # The ten official categories sum to the printed total.
        assert len(e["breakdown"]) == 10
        assert sum(b["amount_yen"] for b in e["breakdown"]) == spent
        if name in OVER_GRANT:
            # Printed category totals exceed the grant; registered
            # as printed with no remainder.
            assert spent > 1800000
            assert e["returned_yen"] == 0
        else:
            assert e["returned_yen"] == 1800000 - spent
    assert sum(e["granted_yen"] for e in expenses) == 55800000
    assert sum(e["spent_yen"] for e in expenses) == 45107665
    assert sum(e["returned_yen"] for e in expenses) == 12752046
    packets = load("expense_evidence_packets.json")
    assert len(packets) == 31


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
    assert len(packets) == 59
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 26
    assert all(p["subject_type"] == "proposal" for p in vote_packets)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert {p["subject_id"] for p in vote_packets} == set(proposals)
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    # Open questions: the pending settlements, the unpublished
    # faction expense reports, the receipt publication scope, and
    # the unregistered ombudsman-candidate hearing.
    assert len(assembly_packets[0]["open_questions"]) == 4
