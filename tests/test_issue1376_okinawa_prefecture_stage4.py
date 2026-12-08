"""Issue #1376 stage 4: Okinawa Prefectural Assembly.

Registers the assembly of the 2024-06-25 to 2028-06-24 term (48
seats), its two 2026 regular sessions (the 1st regular session of
February-March and the 4th regular session of November-December),
182 proposals with 147 plenary votes, 909 faction votes and the
54 officially published FY2025 political activity expense units
(7 factions and 47 members), plus 14 committee inspection trips.

Unlike the stage-0 inventory expected, the assembly publishes
the post-hoc voting record at member level ("Gian-to ni taisuru
giin no sanpi no jokyo", one PDF per decision day), so member
votes are registered exactly as published and faction votes are
aggregated from the member marks. Every published row was
recomputed against the printed attendance / voting / for /
against totals. No item in the target sessions drew an against
vote. The chair is printed as the chair mark and does not vote,
so the chair carries no member-vote position. The February
session's method is voice for all items, cross-checked against
the official plenary minutes; the November session's minutes
are unpublished, so its decided items are method unknown.

The FY2025 settlements (Certification Bills No. 1-24) were all
certified on 2026-11-25. The FY2024 and FY2023 general account
settlements were NOT certified (FY2024: rejected in plenary on
2025-11-26 by a standing vote, per the official minutes; FY2023:
rejected in the Settlement Special Committee on 2024-11-01 by a
show of hands, per the official committee record); following the
earlier clusters' pattern no proposal records were created for
them and the history is kept in the assembly evidence packet.
The 35 governor bills of the November session are still pending
(session closes 2026-12-21) and carry no vote records.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLY_DIR = ROOT / "data" / "reviewed" / "okinawa-prefecture" / "assembly"
MUNICIPALITY_ID = "jp-local-470007"
ASSEMBLY_ID = "jp-local-470007-assembly-2024"
FEB = f"{ASSEMBLY_ID}-session-2026-02"
NOV = f"{ASSEMBLY_ID}-session-2026-11"
FEB_FACTIONS = {
    "沖縄自民党・無所属の会": 21,
    "てぃーだ平和ネット": 7,
    "立憲・無所属の会": 7,
    "公明党": 4,
    "日本共産党沖縄県議団": 4,
    "沖縄社会大衆党": 3,
}
NOV_FACTIONS = {
    "沖縄自民党・無所属の会": 23,
    "てぃーだ平和ネット": 7,
    "立憲・無所属の会": 5,
    "公明党": 4,
    "日本共産党沖縄県議団": 4,
    "沖縄社会大衆党": 3,
    "無所属の会": 2,
}
JIMIN = "沖縄自民党・無所属の会"


def feb(n: int) -> str:
    return f"{ASSEMBLY_ID}-proposal-2026-02-{n:03d}"


def nov(n: int) -> str:
    return f"{ASSEMBLY_ID}-proposal-2026-11-{n:03d}"


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def load(name: str) -> Any:
    return load_json(ASSEMBLY_DIR / name)


def validate(schema_path: str, instance: Any) -> list[str]:
    schema = load_json(ROOT / schema_path)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return [error.message for error in validator.iter_errors(instance)]


def source_ids() -> set[str]:
    catalog = load_json(
        ROOT / "data" / "catalog" / "okinawa_prefecture_assembly_sources.json"
    )
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_scoped_to_the_stage4_issue() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "okinawa_prefecture_assembly_sources.json"
    )
    assert catalog["scope"] == "issue1376-okinawa-stage4"
    assert len(catalog["records"]) == 29
    assert {r["municipality_key"] for r in catalog["records"]} == {
        "okinawa-prefecture"
    }
    for record in catalog["records"]:
        assert record["id"].startswith("okinawa-pref-assembly-")


def test_assembly_record_uses_the_november_composition() -> None:
    (assembly,) = load("assembly_records.json")
    assert validate("schemas/assembly.schema.json", assembly) == []
    assert assembly["id"] == ASSEMBLY_ID
    assert assembly["municipality_id"] == MUNICIPALITY_ID
    assert assembly["seat_count"] == 48
    assert {f["name"]: f["member_count"]
            for f in assembly["factions"]} == NOV_FACTIONS
    assert sum(NOV_FACTIONS.values()) == 48
    assert sum(FEB_FACTIONS.values()) == 46
    assert len(assembly["committees"]) == 10
    assert assembly["term_start"] == "2024-06-25"
    assert assembly["term_end"] == "2028-06-24"


def test_sessions_match_the_official_session_pages() -> None:
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert set(sessions) == {FEB, NOV}
    for session in sessions.values():
        assert validate("schemas/session.schema.json", session) == []
    feb_session = sessions[FEB]
    assert (feb_session["name"], feb_session["start_date"],
            feb_session["end_date"]) == (
        "令和8年第1回定例会", "2026-02-10", "2026-03-27")
    nov_session = sessions[NOV]
    assert (nov_session["name"], nov_session["start_date"],
            nov_session["end_date"]) == (
        "令和8年第4回定例会", "2026-11-25", "2026-12-21")


def test_proposals_cover_both_sessions() -> None:
    proposals = load("proposals.json")
    assert len(proposals) == 182
    by_session = Counter(p["session_id"] for p in proposals)
    assert by_session == {FEB: 120, NOV: 62}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {
        "budget": 51, "ordinance": 39, "other": 44, "settlement": 24,
        "petition": 19, "resolution": 4, "personnel": 1,
    }
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 147, "pending": 35}
    for proposal in proposals:
        assert validate("schemas/proposal.schema.json", proposal) == []
        assert proposal["assembly_id"] == ASSEMBLY_ID
    feb_numbers = {
        p["proposal_number"] for p in proposals if p["session_id"] == FEB
    }
    assert {f"甲第{i}号議案" for i in range(1, 46)} <= feb_numbers
    assert {f"乙第{i}号議案" for i in range(1, 51)} <= feb_numbers
    assert {f"議員提出議案第{i}号" for i in range(1, 6)} <= feb_numbers
    assert {"請願令和7年第5号", "請願令和7年第13号",
            "陳情令和6年第81号", "陳情令和7年第183号"} <= feb_numbers
    nov_numbers = {
        p["proposal_number"] for p in proposals if p["session_id"] == NOV
    }
    assert {f"認定第{i}号" for i in range(1, 25)} <= nov_numbers
    assert {f"甲第{i}号議案" for i in range(1, 7)} <= nov_numbers
    assert {f"乙第{i}号議案" for i in range(1, 30)} <= nov_numbers
    assert "議員提出議案第1号" in nov_numbers


def test_first_bill_links_the_stage1_fiscal_records() -> None:
    proposals = {p["id"]: p for p in load("proposals.json")}
    bill1 = proposals[feb(31)]
    assert bill1["proposal_number"] == "甲第1号議案"
    assert set(bill1["related_fiscal_record_ids"]) == {
        "jp-local-470007-fiscal-2026-total-revenue",
        "jp-local-470007-fiscal-2026-local-tax",
        "jp-local-470007-fiscal-2026-total-expenditure",
    }
    assert bill1["decided_at"] == "2026-03-27"
    assert bill1["outcome"] == "approved"


def test_fy2025_settlements_were_certified_on_2026_11_25() -> None:
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = {v["proposal_id"]: v for v in load("votes.json")}
    for n in range(1, 25):
        pid = nov(n)
        assert proposals[pid]["kind"] == "settlement"
        assert proposals[pid]["outcome"] == "approved"
        assert proposals[pid]["decided_at"] == "2026-11-25"
        assert proposals[pid]["submitted_at"] == "2026-10-06"
        assert votes[pid]["totals"]["for"] == 45
        assert votes[pid]["totals"]["against"] == 0
    # the two surplus-disposal bills of the 3rd session too
    for n in (25, 26):
        assert proposals[nov(n)]["outcome"] == "approved"
        assert proposals[nov(n)]["decided_at"] == "2026-11-25"


def test_pending_governor_bills_have_no_votes() -> None:
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = {v["proposal_id"]: v for v in load("votes.json")}
    pending = [p for p in proposals.values() if p["outcome"] == "pending"]
    assert len(pending) == 35
    for p in pending:
        assert p["session_id"] == NOV
        assert p["decided_at"] is None
        assert p["id"] not in votes


def test_votes_reproduce_the_published_member_tables() -> None:
    votes = load("votes.json")
    assert len(votes) == 147
    methods = Counter(v["method"] for v in votes)
    assert methods == {"voice": 120, "unknown": 27}
    for vote in votes:
        assert validate("schemas/vote.schema.json", vote) == []
        assert vote["member_vote_availability"] == "published"
        assert vote["outcome"] == "approved"
        positions = Counter(m["position"] for m in vote["member_votes"])
        # the chair (one per vote) is the only member without a
        # position; totals are the printed totals of the table
        assert positions["for"] == vote["totals"]["for"]
        assert positions["against"] == vote["totals"]["against"] == 0
        assert positions["absent"] == vote["totals"]["absent"]
        assert vote["totals"]["abstained"] == 0
    feb_votes = [v for v in votes if v["id"].split("-vote-")[1].startswith("2026-02")]
    nov_votes = [v for v in votes if v["id"].split("-vote-")[1].startswith("2026-11")]
    assert len(feb_votes) == 120 and len(nov_votes) == 27
    assert all(len(v["member_votes"]) == 45 for v in feb_votes)
    assert all(len(v["member_votes"]) == 47 for v in nov_votes)
    assert all(v["method"] == "voice" for v in feb_votes)
    assert all(v["method"] == "unknown" for v in nov_votes)


def test_faction_votes_aggregate_the_member_marks() -> None:
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 120 * 6 + 27 * 7
    for fv in faction_votes:
        assert validate("schemas/faction_vote.schema.json", fv) == []
        session = proposals[votes[fv["vote_id"]]["proposal_id"]]["session_id"]
        expected = FEB_FACTIONS if session == FEB else NOV_FACTIONS
        assert fv["member_count"] == expected[fv["faction_name"]]
        assert fv["position"] == "for"
        assert fv["against_count"] == 0
    by_vote: dict[str, list[dict]] = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 147
    for vote_id, fvs in by_vote.items():
        # faction for-counts sum to the printed for total
        assert sum(f["for_count"] for f in fvs) == votes[vote_id]["totals"]["for"]
    # Ko Bill No. 1 (February session): the LDP group count is its
    # 21 members minus the chair and one member out of the chamber
    kou1 = {f["faction_name"]: f for f in by_vote[feb(31).replace("-proposal-", "-vote-")]}
    assert kou1[JIMIN]["member_count"] == 21
    assert kou1[JIMIN]["for_count"] == 19


def test_political_activity_expenses_recompute_for_all_units() -> None:
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 54
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert len(factions) == 7
    assert len(members) == 47
    for expense in expenses:
        assert validate(
            "schemas/political_activity_expense.schema.json", expense
        ) == []
        assert expense["assembly_id"] == ASSEMBLY_ID
        assert expense["fiscal_year"] == 2025
        assert expense["report_status"] == "published"
        assert expense["receipt_access"] == "online"
        assert sum(b["amount_yen"] for b in expense["breakdown"]) == \
            expense["spent_yen"]
        # the printed remainder equals grant minus spending when
        # the unit stayed within the grant; overspending units
        # print a remainder of zero
        if expense["granted_yen"] >= expense["spent_yen"]:
            assert expense["granted_yen"] - expense["spent_yen"] \
                == expense["returned_yen"]
        else:
            assert expense["returned_yen"] == 0
    assert all(len(e["breakdown"]) == 9 for e in factions)
    assert all(len(e["breakdown"]) == 10 for e in members)
    assert sum(e["granted_yen"] for e in factions) == 56_000_000
    assert sum(e["spent_yen"] for e in factions) == 55_175_615
    assert sum(e["returned_yen"] for e in factions) == 973_326
    assert sum(e["granted_yen"] for e in members) == 84_000_000
    assert sum(e["spent_yen"] for e in members) == 75_662_285
    assert sum(e["returned_yen"] for e in members) == 12_950_006
    # the member who resigned on 2025-11-25 was granted 8 months
    zahara = next(e for e in members if e["recipient_name"] == "座波一")
    assert zahara["granted_yen"] == 1_200_000


def test_disclosure_profile_records_member_level_publication() -> None:
    (profile,) = load("disclosure_profiles.json")
    assert validate("schemas/disclosure_profile.schema.json", profile) == []
    items = {item["item"]: item for item in profile["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "published"
    assert items["political_activity_expense_reports"][
        "availability"] == "published"
    assert items["political_activity_expense_receipts"][
        "availability"] == "published"
    assert items["inspection_trip_reports"]["availability"] == "published"


def test_inspection_trips_follow_the_official_index_pages() -> None:
    trips = load("inspection_trips.json")
    assert len(trips) == 14
    for trip in trips:
        assert validate("schemas/inspection_trip.schema.json", trip) == []
        assert trip["report_status"] == "published"
        assert trip["cost_status"] == "not_published"
        assert trip["participants"] == []
    years = Counter(t["start_date"][:4] for t in trips)
    assert years == {"2025": 10, "2026": 4}
    overseas = [t for t in trips if t["trip_type"] == "overseas"]
    assert len(overseas) == 3


def test_evidence_packets_cover_every_record() -> None:
    known_sources = source_ids()
    proposal_packets = load("proposal_vote_evidence_packets.json")
    expense_packets = load("expense_evidence_packets.json")
    assembly_packets = load("assembly_evidence_packets.json")
    inspection_packets = load("inspection_evidence_packets.json")
    assert len(proposal_packets) == 182
    assert len(expense_packets) == 54
    assert len(assembly_packets) == 1
    assert len(inspection_packets) == 14
    proposals = {p["id"] for p in load("proposals.json")}
    assert {p["subject_id"] for p in proposal_packets} == proposals
    expenses = {e["id"] for e in load("political_activity_expenses.json")}
    assert {p["subject_id"] for p in expense_packets} == expenses
    trips = {t["id"] for t in load("inspection_trips.json")}
    assert {p["subject_id"] for p in inspection_packets} == trips
    for packet in (proposal_packets + expense_packets + assembly_packets
                   + inspection_packets):
        assert validate("schemas/evidence_packet.schema.json", packet) == []
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= known_sources
    # the assembly packet records the uncertified FY2023/FY2024
    # settlements and keeps the follow-ups as open questions
    (assembly_packet,) = assembly_packets
    fields = {c["field"] for c in assembly_packet["claims"]}
    assert "settlement_history_fy2023_fy2024" in fields
    assert "settlement_fy2025" in fields
    assert len(assembly_packet["open_questions"]) == 3
