"""Issue #1361: Miyazaki City assembly (cluster 35 stage 4) checks.

Pins the counts and cross-checks for the Miyazaki City Council data
taken from the Reiwa 8 1st regular session (令和8年第1回定例会,
2026-02-20 to 2026-03-13, which passed the FY2026 initial budget as
mayor's bill No. 2), the Reiwa 8 4th regular session (令和8年第4回
定例会, 2026-08-31 to 2026-09-16) and the Reiwa 8 5th extraordinary
session (令和8年第5回臨時会, 2026-10-06).  The FY2025 settlements
(mayor's bills No. 119-134) were submitted in the 4th regular
session, referred to the settlement review special committee and
kept under continuing review on 2026-09-16, then certified in the
extraordinary session on 2026-10-06, so they are registered in the
extraordinary session (Saga Prefecture precedent).  The council
publishes no member-level votes; the council newsletter
(みやざき市議会だより) publishes faction-level positions only for
split items ("賛否が分かれた議案（会派別）", the chair does not
take part in the vote).  40 items are split (10 in the 1st session,
23 in the 4th, 7 in the extraordinary session) and are registered
as faction votes with null per-faction counts, following the Aichi
Prefecture model.  The minutes search system (DBSR) returned
HTTP 429 at check time, so no vote could be cross-checked against
the minutes and every vote is method=unknown (tracked in #706;
Nagasaki City precedent).  Political activity expenses are granted
to factions at 80,000 yen per member per month; the city publishes
a per-faction FY2025 summary table and per-faction reports online,
so 12 faction records are registered and cross-checked.  Committee
inspection reports are not published independently, so
inspection_trips is empty.
"""

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "miyazaki-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "miyazaki_city_assembly_sources.json"
ASM = "jp-local-452017-assembly-2023"
# Faction order and sizes as printed in the newsletter tables.
MARCH_FACTIONS = [
    ("前新会", 7), ("令政会", 6), ("公明党", 6), ("立憲・国民・社民の会", 6),
    ("市政同志会", 3), ("同志会", 3), ("政友会", 3), ("新政みやざき", 2),
    ("日本共産党", 1), ("日本維新の会", 1), ("みやざき創成会", 1),
    ("未来新政会", 1),
]
SEPT_FACTIONS = [
    ("前新会", 6), ("令政会", 6), ("公明党", 6), ("立憲・社民の会", 4),
    ("同志会", 4), ("政友会", 3), ("市政同志会", 2), ("新政みやざき", 2),
    ("国民民主党", 2), ("日本共産党", 1), ("日本維新の会", 1),
    ("みやざき創成会", 1), ("未来新政会", 1), ("NEXT宮崎", 1),
]
CURRENT_FACTIONS = {
    "前新会": 6, "令政会": 6, "公明党": 6, "立憲・社民の会": 4, "同志会": 4,
    "政友会": 3, "市政同志会": 2, "新政みやざき": 2, "国民民主党": 2,
    "日本共産党": 1, "日本維新の会": 1, "みやざき創成会": 1,
    "未来新政会": 1, "NEXT宮崎": 1,
}
# Split patterns ("F" for, "A" against) in the printed column order.
MARCH_MEMBER_SPLIT = {
    "議員提出議案第1号": "AAFFAAAAFAAA",
    "議員提出議案第2号": "AAFFAAAAFAAA",
    "議員提出議案第3号": "AAFFAAFAFFAA",
    "議員提出議案第4号": "AAFFAAAAFAFA",
}
MARCH_MAYOR_SPLIT = "FFFFFFFFAFFF"
SEPT_MEMBER_SPLIT = {
    "議員提出議案第13号": "AAFFAAAAFFFFFA",
    "議員提出議案第14号": "AAFFAAAAFFAFAA",
    "議員提出議案第15号": "AAFFAAAAFFAAAA",
    "議員提出議案第16号": "AAAFAAAAFFAAAA",
    "議員提出議案第17号": "AAAFAAAAFFAAAA",
}
SEPT_MAYOR_SPLIT = "FFFFFFFFFAFFFF"
SPLIT_MAYOR_MARCH = {"議案第2号", "議案第4号", "議案第5号", "議案第9号",
                     "議案第46号", "議案第52号"}
SPLIT_MAYOR_SEPT = {"議案第135号", "議案第147号", "議案第149号", "議案第150号",
                    "議案第153号", "議案第154号", "議案第155号", "議案第161号",
                    "議案第162号", "議案第163号", "議案第164号", "議案第166号",
                    "議案第167号", "議案第168号", "議案第169号", "議案第170号",
                    "議案第171号", "議案第172号"}
SPLIT_MAYOR_OCT = {"議案第119号", "議案第121号", "議案第122号", "議案第126号",
                   "議案第129号", "議案第131号", "議案第132号"}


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
    return proposal["session_id"].rsplit("-session-", 1)[1]


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    assert catalog["version"] == "0.1.0"
    assert len(catalog["records"]) == 18
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "miyazaki-city"
               for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 40
    assert record["term_start"] == "2023-05-01"
    assert record["term_end"] == "2027-04-30"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == CURRENT_FACTIONS
    assert sum(factions.values()) == 40
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 3
    by_id = {}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
        by_id[session["id"]] = session
    first = by_id[f"{ASM}-session-2026-02"]
    assert (first["start_date"], first["end_date"]) == ("2026-02-20", "2026-03-13")
    assert first["name"] == "令和8年第1回定例会"
    assert first["session_type"] == "regular"
    fourth = by_id[f"{ASM}-session-2026-09"]
    assert (fourth["start_date"], fourth["end_date"]) == ("2026-08-31", "2026-09-16")
    assert fourth["name"] == "令和8年第4回定例会"
    extra = by_id[f"{ASM}-session-2026-10-extra"]
    assert (extra["start_date"], extra["end_date"]) == ("2026-10-06", "2026-10-06")
    assert extra["name"] == "令和8年第5回臨時会"
    assert extra["session_type"] == "extraordinary"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 202
    ids = catalog_ids()
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= ids
    per_session = Counter(session_key(p) for p in proposals)
    assert per_session == {"2026-02": 109, "2026-09": 77, "2026-10-extra": 16}
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 161, "rejected": 9, "not_assessable": 32}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {"budget": 37, "ordinance": 52, "other": 49,
                     "personnel": 36, "settlement": 16, "resolution": 11,
                     "petition": 1}
    by_number = {(session_key(p), p["proposal_number"]): p for p in proposals}
    # FY2025 settlements: submitted in the 4th regular session, kept
    # under continuing review there, certified in the extraordinary
    # session on 2026-10-06. None is pending or rejected.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 16
    assert {p["proposal_number"] for p in settlements} == \
        {f"議案第{n}号" for n in range(119, 135)}
    for p in settlements:
        assert p["outcome"] == "approved"
        assert p["decided_at"] == "2026-10-06"
        assert p["submitted_at"] == "2026-08-31"
        assert session_key(p) == "2026-10-extra"
    # FY2026 initial budget: mayor's bill No. 2, passed as proposed on
    # the closing day and linked to the stage-1 fiscal records.
    budget = by_number[("2026-02", "議案第2号")]
    assert budget["kind"] == "budget" and budget["outcome"] == "approved"
    assert budget["title"] == "令和8年度宮崎市一般会計予算案"
    assert budget["decided_at"] == "2026-03-13"
    assert budget["related_fiscal_record_ids"] == [
        "jp-local-452017-fiscal-2026-total-expenditure",
        "jp-local-452017-fiscal-2026-local-tax"]
    # The dedicated-decision approval (専決処分) is not a budget bill.
    first = by_number[("2026-02", "議案第1号")]
    assert first["kind"] == "other" and first["outcome"] == "approved"
    # All member-sponsored opinion drafts were rejected in both sessions.
    member = [p for p in proposals if p["submitted_by"] == "member"]
    assert len(member) == 9
    assert all(p["kind"] == "resolution" and p["outcome"] == "rejected"
               for p in member)
    # Reports are not voted on: not_assessable and no vote (checked in
    # test_votes); the September reports were closed on 2026-09-11.
    reports = [p for p in proposals if p["outcome"] == "not_assessable"]
    assert len(reports) == 32
    assert all(p["kind"] == "other" for p in reports)
    sept_reports = [p for p in reports if session_key(p) == "2026-09"]
    assert len(sept_reports) == 24
    assert all(p["decided_at"] == "2026-09-11" for p in sept_reports)
    # The single Reiwa 8 petition was adopted.
    petition = by_number[("2026-09", "令和8年請願第1号")]
    assert petition["kind"] == "petition"
    assert petition["outcome"] == "approved"
    assert petition["submitted_at"] == "2026-09-09"
    assert petition["decided_at"] == "2026-09-16"
    assert petition["submitted_by"] == "resident_petition"


def _expected_split():
    """(session, number) -> (faction table, pattern string)."""
    expected = {}
    for number, pattern in MARCH_MEMBER_SPLIT.items():
        expected[("2026-02", number)] = (MARCH_FACTIONS, pattern)
    for number in SPLIT_MAYOR_MARCH:
        expected[("2026-02", number)] = (MARCH_FACTIONS, MARCH_MAYOR_SPLIT)
    for number, pattern in SEPT_MEMBER_SPLIT.items():
        expected[("2026-09", number)] = (SEPT_FACTIONS, pattern)
    for number in SPLIT_MAYOR_SEPT:
        expected[("2026-09", number)] = (SEPT_FACTIONS, SEPT_MAYOR_SPLIT)
    for number in SPLIT_MAYOR_OCT:
        expected[("2026-10-extra", number)] = (SEPT_FACTIONS, SEPT_MAYOR_SPLIT)
    return expected


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 170
    decided = {pid for pid, p in proposals.items()
               if p["outcome"] != "not_assessable"}
    assert {v["proposal_id"] for v in votes} == decided
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        # Minutes could not be cross-checked (DBSR HTTP 429), so the
        # method stays unknown and no member votes are reconstructed.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None


def test_faction_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    # 10 split items x 12 factions (March) + 23 x 14 (September)
    # + 7 x 14 (October) = 540.
    assert len(faction_votes) == 540
    ids = catalog_ids()
    by_vote = {}
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= ids
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    expected = _expected_split()
    assert len(by_vote) == len(expected) == 40
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        key = (session_key(proposal), proposal["proposal_number"])
        factions, pattern = expected[key]
        assert {r["faction_name"] for r in records} == \
            {name for name, _ in factions}
        by_name = {r["faction_name"]: r for r in records}
        for (name, size), mark in zip(factions, pattern, strict=True):
            record = by_name[name]
            assert record["member_count"] == size
            # Only the faction position is published; the per-faction
            # head counts are not, so both counts stay null.
            assert record["for_count"] is None
            assert record["against_count"] is None
            assert record["position"] == ("for" if mark == "F" else "against")


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 12
    for record in expenses:
        jsonschema.validate(
            record, load_schema("political_activity_expense.schema.json"))
        assert record["fiscal_year"] == 2025
        assert record["recipient_type"] == "faction"
        assert record["report_status"] == "published"
        assert record["receipt_access"] == "online"
        assert {b["category"] for b in record["breakdown"]} == {
            "調査研究費", "事務費", "資料購入費", "広報広聴費", "人件費",
            "要請・陳情活動費"}
        # Cross-checks required by the stage-4 criteria.
        assert sum(b["amount_yen"] for b in record["breakdown"]) == \
            record["spent_yen"]
        assert record["granted_yen"] - record["spent_yen"] == \
            record["returned_yen"]
    assert sum(r["granted_yen"] for r in expenses) == 37600000
    assert sum(r["spent_yen"] for r in expenses) == 29823223
    assert sum(r["returned_yen"] for r in expenses) == 7776777
    by_name = {r["recipient_name"]: r for r in expenses}
    # Faction that grew from 5 to 6 members mid-year (Feb 2026).
    rikken = by_name["立憲・国民・社民の会"]
    assert rikken["granted_yen"] == 4000000 + 960000
    assert load("inspection_trips.json") == []


def test_packets_and_profile():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 202
    for packet in packets:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
    assert len(load("assembly_evidence_packets.json")) == 1
    assert len(load("expense_evidence_packets.json")) == 1
    trip_packets = load("inspection_evidence_packets.json")
    assert len(trip_packets) == 1
    assert trip_packets[0]["open_questions"]
    profile = load("disclosure_profiles.json")
    assert len(profile) == 1
    jsonschema.validate(profile[0], load_schema("disclosure_profile.schema.json"))
    items = {i["item"]: i for i in profile[0]["items"]}
    assert items["member_votes"]["availability"] == "not_published"
    assert items["faction_votes"]["availability"] == "published"
    assert items["faction_votes"]["granularity"] == "faction"
    assert "40件" in items["faction_votes"]["note"]
    assert "429" in items["meeting_minutes"]["note"]
    assert items["political_activity_expense_reports"]["availability"] == \
        "published"
    assert "月額80,000円" in \
        items["political_activity_expense_reports"]["note"]
    assert "37,600,000円" in \
        items["political_activity_expense_reports"]["note"]
    assert items["inspection_trip_reports"]["availability"] == "not_published"
