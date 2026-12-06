"""Issue #1227: Toyama City assembly (cluster 27 stage 4) checks.

Pins the counts and cross-checks for the Toyama City Council data
taken from the Reiwa 8 September regular session (令和8年9月定例会,
2026-09-04 to 2026-09-30).  Toyama publishes a member-level vote
table for every decided item (32 items), so member votes are
registered for all of them; the chair (柞山数男) is marked "/" in
the official table because the chair does not take part in the
vote, and is excluded from the member votes.  The 20 FY2025
settlement certifications and the 4 enterprise-account surplus
disposals were referred to the Budget and Settlement Committee and
voted unanimously for continued review on 2026-09-30, so they are
registered as pending with no member-level votes (nothing is
reconstructed); their conclusions are followed up under Issue
#706 once the December session's official results are published.
The vote method stays unknown because a full cross-check of the
vote counts against the minutes text is still outstanding (the
minutes search system could not be reached from the working
environment); the follow-up is tracked under Issue #706.
Political activity expenses are granted to factions at 150,000 yen
per member per month; the FY2025 (May 2025 - March 2026) reports
of all ten recipient factions were verified arithmetically,
including the two factions dissolved on 2025-12-31 whose corrected
reports (2026-02-03) are registered.
"""

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "toyama-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "toyama_city_assembly_sources.json"
ASM = "jp-local-162019-assembly-2025"
SESSION = f"{ASM}-session-2026-09"
FACTION_COUNTS = {
    "富山市議会自由民主党": 15,
    "自由民主党": 5,
    "公明党": 4,
    "立憲民主党": 3,
    "誠政": 2,
    "政策・維新32": 2,
    "日本共産党": 1,
    "太政": 1,
    "政風会": 1,
    "気魄": 1,
    "未来をつくる": 1,
    "みどり": 1,
    "参政党議員会": 1,
}
# Official FY2025 expense figures: (granted, spent, returned).
EXPENSES = {
    "富山市議会自由民主党": (24750000, 8870034, 15900390),
    "自由民主党": (8250000, 7129493, 1350909),
    "公明党": (6600000, 3354366, 3249295),
    "立憲民主党": (4950000, 3642191, 1307809),
    "誠政気魄": (4950000, 4140690, 809310),
    "富山ファーストの会": (2400000, 1010169, 1390736),
    "日本共産党": (1650000, 1306235, 344665),
    "太政": (1650000, 369352, 1314696),
    "未来をつくる": (450000, 110937, 339267),
    "参政党議員会": (1050000, 11123, 1039663),
}
# (for, against) for every decided item, from the official table.
DECIDED_TOTALS = {
    "議案第156号": (32, 5),
    "議案第157号": (37, 0),
    "議案第158号": (37, 0),
    "議案第159号": (37, 0),
    "議案第160号": (37, 0),
    "議案第161号": (37, 0),
    "議案第162号": (37, 0),
    "議案第163号": (37, 0),
    "議案第164号": (37, 0),
    "議案第165号": (37, 0),
    "議案第166号": (37, 0),
    "議案第167号": (37, 0),
    "議案第168号": (37, 0),
    "議案第169号": (37, 0),
    "議案第170号": (37, 0),
    "議案第171号": (37, 0),
    "議案第172号": (37, 0),
    "議案第173号": (37, 0),
    "議案第174号": (32, 5),
    "議案第175号": (33, 4),
    "議案第176号": (37, 0),
    "議案第177号": (37, 0),
    "議案第182号": (37, 0),
    "議案第183号": (33, 4),
    "議案第184号": (37, 0),
    "議案第185号": (37, 0),
    "議員提出議案第10号": (31, 6),
    "議員提出議案第11号": (33, 4),
    "議員提出議案第12号": (37, 0),
    "議員提出議案第13号": (7, 30),
    "議員提出議案第14号": (10, 27),
    "議員提出議案第15号": (8, 29),
}
PENDING_NUMBERS = (
    [f"議案第{n}号" for n in range(178, 182)]
    + [f"認定第{n}号" for n in range(1, 21)]
)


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
        entry["municipality_key"] == "toyama-city" for entry in records
    )
    assert len(records) == 11


def test_shared_executive_ledgers_unchanged():
    # Stage 4 assembly work must not disturb the shared executive
    # ledgers; pin their measured state (394 sources v0.99.0,
    # 82 terms, 798 promises, 65 reviews; counts updated at
    # Mie stage 1, Issue #1284 and Shiga stage 1, Issue #1285).
    catalog = json.loads(
        (ROOT / "data/catalog/executive_sources.json").read_text(
            encoding="utf-8"))
    assert len(catalog["records"]) == 394
    assert catalog["version"] == "0.99.0"
    base = ROOT / "data/entities/executives"
    assert len(json.loads(
        (base / "executive_terms.json").read_text(encoding="utf-8"))) == 82
    assert len(json.loads(
        (base / "promises.json").read_text(encoding="utf-8"))) == 798
    assert len(json.loads(
        (base / "manifesto_reviews.json").read_text(encoding="utf-8"))) == 65


def test_assembly_record():
    records = load("assembly_records.json")
    validate("assembly.schema.json", records)
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASM
    assert record["municipality_id"] == "jp-local-162019"
    assert record["name"] == "富山市議会"
    assert record["seat_count"] == 38
    assert record["term_start"] == "2025-04-24"
    assert record["term_end"] == "2029-04-23"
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
    assert session["name"] == "令和8年9月定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-04"
    assert session["end_date"] == "2026-09-30"


def test_proposals():
    proposals = load("proposals.json")
    validate("proposal.schema.json", proposals)
    assert len(proposals) == 56
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 5,
        "ordinance": 12,
        "other": 12,
        "personnel": 1,
        "settlement": 20,
        "resolution": 6,
    }
    assert sum(1 for p in proposals if p["submitted_by"] == "executive") == 50
    assert sum(1 for p in proposals if p["submitted_by"] == "member") == 6
    assert all(p["session_id"] == SESSION for p in proposals)
    assert sum(1 for p in proposals if p["outcome"] == "approved") == 29
    assert sum(1 for p in proposals if p["outcome"] == "rejected") == 3
    assert sum(1 for p in proposals if p["outcome"] == "pending") == 24
    by_number = {p["proposal_number"]: p for p in proposals}
    # The items placed on the agenda on the opening day carry that
    # submission date; the additional proposals (Nos. 182-185) and
    # the member bills have no officially confirmed submission date.
    for n in list(range(156, 182)) + list(range(1, 21)):
        number = f"議案第{n}号" if n >= 100 else f"認定第{n}号"
        assert by_number[number]["submitted_at"] == "2026-09-04"
    for n in range(182, 186):
        assert by_number[f"議案第{n}号"]["submitted_at"] is None
    for n in range(10, 16):
        assert by_number[f"議員提出議案第{n}号"]["submitted_at"] is None
    # All 24 continued-review items are pending; the date is the day
    # the assembly voted for continued review (2026-09-30).
    for number in PENDING_NUMBERS:
        p = by_number[number]
        assert p["outcome"] == "pending"
        assert p["decided_at"] == "2026-09-30"
    for n in range(1, 21):
        assert by_number[f"認定第{n}号"]["kind"] == "settlement"
    for n in range(178, 182):
        assert by_number[f"議案第{n}号"]["kind"] == "other"
    # The three rejected items are the member opinion bills 13-15.
    rejected = {n for n, p in by_number.items() if p["outcome"] == "rejected"}
    assert rejected == {"議員提出議案第13号", "議員提出議案第14号",
                        "議員提出議案第15号"}
    assert by_number["議案第185号"]["kind"] == "personnel"


def test_votes():
    votes = load("votes.json")
    validate("vote.schema.json", votes)
    proposals = {p["id"]: p for p in load("proposals.json")}
    by_number = {p["proposal_number"]: p for p in proposals.values()}
    assert len(votes) == 56
    assert {v["proposal_id"] for v in votes} == set(proposals)
    for vote in votes:
        prop = proposals[vote["proposal_id"]]
        assert vote["outcome"] == prop["outcome"]
        assert vote["vote_date"] == prop["decided_at"] == "2026-09-30"
        # The minutes cross-check is unfinished, so the nature of
        # the vote is not asserted: method unknown (Issue #706).
        assert vote["method"] == "unknown"
        if prop["proposal_number"] in DECIDED_TOTALS:
            assert vote["member_vote_availability"] == "published"
            # 37 voting members: all 38 members except the chair,
            # who does not take part in the vote (marked "/" in the
            # official table).
            assert len(vote["member_votes"]) == 37
            names = {mv["member_name"] for mv in vote["member_votes"]}
            assert "柞山数男" not in names
            f, a = DECIDED_TOTALS[prop["proposal_number"]]
            assert vote["totals"] == {
                "for": f, "against": a, "abstained": 0, "absent": 0,
            }
            counted = {}
            for mv in vote["member_votes"]:
                counted[mv["position"]] = counted.get(mv["position"], 0) + 1
            assert counted.get("for", 0) == f
            assert counted.get("against", 0) == a
        else:
            # Continued-review items: the official table carries no
            # member-level marks, and nothing is reconstructed.
            assert prop["proposal_number"] in PENDING_NUMBERS
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
    # On proposal No. 156 the five members against are the two
    # 政策・維新32 members plus the single-member factions
    # 日本共産党・太政・みどり.
    v156 = next(v for v in votes
                if v["proposal_id"] == by_number["議案第156号"]["id"])
    against156 = {mv["member_name"] for mv in v156["member_votes"]
                  if mv["position"] == "against"}
    assert against156 == {"金井毅俊", "大島満", "赤星ゆかり", "村上和久",
                          "野上明人"}


def test_faction_votes():
    faction_votes = load("faction_votes.json")
    validate("faction_vote.schema.json", faction_votes)
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Derived for the 32 decided items only: 32 x 13 factions.
    assert len(faction_votes) == 416
    decided_vote_ids = {
        v["id"] for v in votes.values()
        if v["member_vote_availability"] == "published"
    }
    assert {fv["vote_id"] for fv in faction_votes} == decided_vote_ids
    roster = {
        "富山市議会自由民主党": {"木地智美", "飯山勝彦", "織田伸一", "高原ゆずる",
                                 "豊岡達郎", "松井邦人", "金谷幸則", "舎川智也",
                                 "押田大祐", "髙田真里", "髙道秋彦", "横野昭",
                                 "金厚有豊", "鋪田博紀", "高田重信"},
        "自由民主党": {"金岡貴裕", "藤田克樹", "久保大憲", "江西照康", "柞山数男"},
        "公明党": {"細川博徳", "柏佳枝", "松尾茂", "松井桂将"},
        "立憲民主党": {"岡部享", "東篤", "村石篤"},
        "誠政": {"尾上一彦", "橋本雅雄"},
        "政策・維新32": {"金井毅俊", "大島満"},
        "日本共産党": {"赤星ゆかり"},
        "太政": {"村上和久"},
        "政風会": {"市田龍一"},
        "気魄": {"谷口寿一"},
        "未来をつくる": {"福田敏彦"},
        "みどり": {"野上明人"},
        "参政党議員会": {"金山茜"},
    }
    for fv in faction_votes:
        assert fv["member_count"] == FACTION_COUNTS[fv["faction_name"]]
        vote = votes[fv["vote_id"]]
        members = {mv["member_name"]: mv["position"]
                   for mv in vote["member_votes"]}
        faction_voting = [
            name for name in members if name in roster[fv["faction_name"]]
        ]
        assert fv["for_count"] == sum(
            1 for n in faction_voting if members[n] == "for")
        assert fv["against_count"] == sum(
            1 for n in faction_voting if members[n] == "against")
        if fv["for_count"] and fv["against_count"]:
            assert fv["position"] == "split"
        elif fv["for_count"]:
            assert fv["position"] == "for"
        elif fv["against_count"]:
            assert fv["position"] == "against"
    by_key = {}
    for fv in faction_votes:
        number = proposals[votes[fv["vote_id"]]["proposal_id"]][
            "proposal_number"]
        by_key[(number, fv["faction_name"])] = fv
    jcp156 = by_key[("議案第156号", "日本共産党")]
    assert jcp156["position"] == "against"
    assert jcp156["for_count"] == 0 and jcp156["against_count"] == 1
    # The 自由民主党 faction has five members, but the chair does
    # not vote, so only four votes are counted on No. 156.
    jimin156 = by_key[("議案第156号", "自由民主党")]
    assert jimin156["position"] == "for"
    assert jimin156["for_count"] == 4
    assert jimin156["member_count"] == 5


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
        # The nine official categories sum to the printed total.
        assert len(e["breakdown"]) == 9
        assert sum(b["amount_yen"] for b in e["breakdown"]) == spent
    # The printed grant total across the ten factions.
    assert sum(e["granted_yen"] for e in expenses) == 56700000
    assert sum(e["spent_yen"] for e in expenses) == 29944590
    packets = load("expense_evidence_packets.json")
    assert len(packets) == 10
    assert {p["subject_id"] for p in packets} == {
        e["id"] for e in expenses}


def test_inspection_trips():
    trips = load("inspection_trips.json")
    validate("inspection_trip.schema.json", trips)
    # No dedicated inspection-report listing was confirmed, so no
    # individual trip records are registered at this stage.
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
    assert len(packets) == 68
    vote_packets = load("proposal_vote_evidence_packets.json")
    assert len(vote_packets) == 56
    assert all(p["subject_type"] == "proposal" for p in vote_packets)
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert {p["subject_id"] for p in vote_packets} == set(proposals)
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    # Open questions: the minutes cross-check for the vote method,
    # the pending settlements' follow-up in the December session,
    # and the 富山ファーストの会 grant basis.
    assert len(assembly_packets[0]["open_questions"]) == 3
