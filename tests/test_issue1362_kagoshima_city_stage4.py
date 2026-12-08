"""Issue #1362: Kagoshima City assembly (cluster 35 stage 4) checks.

Pins the counts and cross-checks for the Kagoshima City Council
data taken from the Reiwa 8 1st regular session (令和8年第1回定例会,
2026-02-09 to 2026-03-19, which decided the FY2025 supplementary
budgets on 2026-02-18 and the FY2026 initial budgets on
2026-03-19) and the Reiwa 8 4th regular session (令和8年第4回
定例会, 2026-12-01 to 2026-12-18), where only the items decided
on 2026-12-01 are registered: the fifteen FY2025 settlements
(定第64-78号, submitted to the 3rd regular session and certified
on 2026-12-01) and one member-submitted resolution.  The council
publishes votes only as "議案等に対する各会派等の表決態度" at
faction level (independents are shown as individual units), so
faction_votes are registered exactly as published with null
for/against counts and member votes are not reconstructed.  The
minutes search system (SSP) could not be cross-checked against
the tables in this stage (the 4th-session minutes are not yet
published), so every vote is method=unknown and the cross-check
is tracked in #706.  Proposal numbers for the budget and
settlement ranges are assigned from the ranges stated on the
official proposal pages in the order of the published vote
tables; independent verification against the minutes is also
tracked in #706.  Political activity expenses are granted to
factions at 150,000 yen per member per month plus a clerical
staff employment amount set by the mayor, so the granted amount
cannot be derived from member counts and granted/returned are
null; the FY2025 spent amounts and category breakdowns are
published per faction online (receipts included) and all ten
factions cross-check.  Committee inspection reports are not
published independently, so inspection_trips is empty.
"""

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "kagoshima-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "kagoshima_city_assembly_sources.json"
ASM = "jp-local-462012-assembly-2024"
UNITS_S1 = {
    "自民党市議団": 17, "立憲社民": 7, "公明党": 6, "市民連合": 4,
    "日本共産党": 3, "にじとみどり": 2, "無所属（大原葉）": 1,
    "無所属（田代よしき）": 1, "無所属（大木ひかる）": 1,
    "無所属（せぐち和浩）": 1, "無所属（本田かずき）": 1,
    "無所属（池田ゆうせい）": 1,
}
UNITS_S4 = {
    "自民党市議団": 10, "立憲社民無所属": 6, "公明党": 6,
    "自民党真政会": 6, "市民連合": 4, "日本共産党": 3,
    "にじとみどり": 2, "無所属（大原葉）": 1, "無所属（田代よしき）": 1,
    "無所属（大木ひかる）": 1, "無所属（せぐち和浩）": 1,
    "無所属（本田かずき）": 1, "無所属（池田ゆうせい）": 1,
    "無所属（永谷さよこ）": 1,
}
# (session, proposal_number) -> factions recorded as against.
AGAINST = {
    ("2026-02", "定第145号"): {"日本共産党", "にじとみどり",
                              "無所属（大原葉）", "無所属（田代よしき）",
                              "無所属（大木ひかる）", "無所属（せぐち和浩）",
                              "無所属（本田かずき）", "無所属（池田ゆうせい）"},
    ("2026-02", "定第148号"): {"日本共産党", "にじとみどり",
                              "無所属（大原葉）", "無所属（田代よしき）",
                              "無所属（大木ひかる）", "無所属（せぐち和浩）",
                              "無所属（本田かずき）", "無所属（池田ゆうせい）"},
    ("2026-02", "定第149号"): {"日本共産党", "にじとみどり",
                              "無所属（大木ひかる）", "無所属（せぐち和浩）"},
    ("2026-02", "定第150号"): {"日本共産党", "にじとみどり",
                              "無所属（大木ひかる）", "無所属（せぐち和浩）"},
    ("2026-02", "定第151号"): {"日本共産党", "にじとみどり",
                              "無所属（大木ひかる）", "無所属（せぐち和浩）"},
    ("2026-02", "定第152号"): {"日本共産党", "にじとみどり",
                              "無所属（大木ひかる）", "無所属（せぐち和浩）"},
    ("2026-02", "定第153号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第154号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第195号"): {"立憲社民", "日本共産党", "にじとみどり",
                              "無所属（大原葉）", "無所属（大木ひかる）"},
    ("2026-02", "定第161号"): {"日本共産党", "にじとみどり",
                              "無所属（大原葉）", "無所属（大木ひかる）"},
    ("2026-02", "定第159号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第160号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第162号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第166号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第196号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第197号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第198号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第199号"): {"日本共産党", "にじとみどり"},
    ("2026-02", "定第172号"): {"日本共産党"},
    ("2026-02", "定第191号"): {"日本共産党"},
    ("2026-12", "定第64号"): {"日本共産党", "にじとみどり",
                             "無所属（永谷さよこ）"},
    ("2026-12", "定第65号"): {"日本共産党", "にじとみどり",
                             "無所属（永谷さよこ）"},
    ("2026-12", "定第66号"): {"日本共産党", "無所属（永谷さよこ）"},
    ("2026-12", "定第67号"): {"日本共産党", "無所属（永谷さよこ）"},
    ("2026-12", "定第68号"): {"日本共産党"},
    ("2026-12", "定第69号"): {"日本共産党"},
    ("2026-12", "定第70号"): {"日本共産党"},
    ("2026-12", "定第71号"): {"日本共産党"},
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
    assert len(catalog["records"]) == 21
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "kagoshima-city"
               for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 45
    assert record["term_start"] == "2024-04-29"
    assert record["term_end"] == "2028-04-28"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {
        "自民党市議団": 10, "立憲社民無所属": 6, "公明党": 6,
        "自民党真政会": 6, "市民連合": 4, "日本共産党": 3,
        "にじとみどり": 2, "無所属": 7,
    }
    # One seat is vacant: 44 sitting members for 45 seats.
    assert sum(factions.values()) == 44
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
        by_id[session["id"]] = session
    first = by_id[f"{ASM}-session-2026-02"]
    assert (first["start_date"], first["end_date"]) == \
        ("2026-02-09", "2026-03-19")
    assert first["name"] == "令和8年第1回定例会"
    fourth = by_id[f"{ASM}-session-2026-12"]
    assert (fourth["start_date"], fourth["end_date"]) == \
        ("2026-12-01", "2026-12-18")
    assert fourth["name"] == "令和8年第4回定例会"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 95
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= catalog_ids()
    first = [p for p in proposals if session_key(p) == "2026-02"]
    fourth = [p for p in proposals if session_key(p) == "2026-12"]
    assert len(first) == 79
    assert len(fourth) == 16
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 95}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {"budget": 26, "settlement": 15, "ordinance": 34,
                     "other": 18, "personnel": 1, "resolution": 1}
    by_number = {(session_key(p), p["proposal_number"]): p
                 for p in proposals}
    # FY2025 settlements: all 15 certified on 2026-12-01 (none pending,
    # none rejected).  They were submitted to the 3rd regular session.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 15
    assert all(p["outcome"] == "approved" and p["decided_at"] == "2026-12-01"
               and p["submitted_at"] == "2026-09-01" for p in settlements)
    # FY2026 general-account initial budget links the stage-1 fiscal
    # record and passed as proposed on the closing day.
    budget = by_number[("2026-02", "定第195号")]
    assert budget["kind"] == "budget" and budget["outcome"] == "approved"
    assert budget["title"] == "令和8年度鹿児島市一般会計予算"
    assert budget["decided_at"] == "2026-03-19"
    assert budget["related_fiscal_record_ids"] == \
        ["jp-local-462012-fiscal-2026-total-expenditure"]
    # Current-year items were decided on 2026-02-18.
    p132 = by_number[("2026-02", "定第132号")]
    assert p132["decided_at"] == "2026-02-18"
    assert p132["submitted_at"] == "2026-02-09"
    # The 専決処分 approval and the personnel item.
    assert by_number[("2026-02", "定第147号")]["kind"] == "other"
    p210 = by_number[("2026-02", "定第210号")]
    assert p210["kind"] == "personnel"
    # The resolution is member-submitted and carries no published
    # proposal number.
    resolution = by_number[("2026-12", "決議案（議員提出）")]
    assert resolution["kind"] == "resolution"
    assert resolution["submitted_by"] == "member"
    assert resolution["decided_at"] == "2026-12-01"


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 95
    assert {v["proposal_id"] for v in votes} == set(proposals)
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"] == "approved"
        assert vote["vote_date"] == proposal["decided_at"]
        # Minutes cross-check is outstanding, so the method stays
        # unknown and member votes are not reconstructed.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None


def test_faction_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 79 * 12 + 16 * 14
    by_vote = {}
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= catalog_ids()
        # Counts are not published at faction level; only positions.
        assert fv["for_count"] is None and fv["against_count"] is None
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 95
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        units = UNITS_S1 if session_key(proposal) == "2026-02" else UNITS_S4
        assert {r["faction_name"] for r in records} == set(units)
        for r in records:
            assert r["member_count"] == units[r["faction_name"]]
        # Sitting members: 45 in the 1st session, 44 in the 4th.
        assert sum(r["member_count"] for r in records) == \
            sum(units.values())
        key = (session_key(proposal), proposal["proposal_number"])
        expected_against = AGAINST.get(key, set())
        actual_against = {r["faction_name"] for r in records
                          if r["position"] == "against"}
        assert actual_against == expected_against, key


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 10
    for expense in expenses:
        jsonschema.validate(
            expense, load_schema("political_activity_expense.schema.json"))
        assert expense["fiscal_year"] == 2025
        assert expense["recipient_type"] == "faction"
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        # The granted amount includes a mayor-set clerical staff
        # amount, so granted/returned stay null in this stage.
        assert expense["granted_yen"] is None
        assert expense["returned_yen"] is None
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == \
            expense["spent_yen"]
        assert len(expense["breakdown"]) == 11
    assert sum(e["spent_yen"] for e in expenses) == 81_366_808
    # No independent committee inspection reports are published.
    assert load("inspection_trips.json") == []


def test_packets_and_profile():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 95
    for packet in packets:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    assert assembly_packets[0]["open_questions"]
    expense_packets = load("expense_evidence_packets.json")
    assert len(expense_packets) == 1
    assert expense_packets[0]["open_questions"]
    trip_packets = load("inspection_evidence_packets.json")
    assert len(trip_packets) == 1
    profile = load("disclosure_profiles.json")
    assert len(profile) == 1
    jsonschema.validate(profile[0],
                        load_schema("disclosure_profile.schema.json"))
    items = {i["item"]: i for i in profile[0]["items"]}
    assert items["member_votes"]["availability"] == "not_published"
    assert items["faction_votes"]["availability"] == "published"
    assert items["political_activity_expense_reports"]["availability"] == \
        "published"
    assert "月額150,000円" in \
        items["political_activity_expense_reports"]["note"]
    assert items["inspection_trip_reports"]["availability"] == \
        "not_published"
