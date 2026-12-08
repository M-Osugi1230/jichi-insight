"""Issue #1361 stage 4: Miyazaki Prefectural Assembly.

Registers the assembly of the 2023-04-30 to 2027-04-29 term (39
seats, 35 members in office), its two 2026 regular sessions
(February and September), 113 proposals with plenary votes, 791
faction votes from the officially published faction-level table,
and the 46 officially published FY2025 political activity expense
units (8 factions and 38 members).

The Miyazaki assembly publishes the post-hoc voting record only
at faction level (one table per session: "Gian / seigan no sanpi
ichiranhyo"), so no member votes exist and faction counts are not
printed (counts stay null). The voting method was determined per
item by cross-checking the tables against the official plenary
minutes of both sessions: 8 items were decided by standing vote
and the remaining 105 by voice vote without objection. Petition
marks in the table record the vote on the committee report and
are read as votes on the petition itself (opposing a committee
report of non-adoption = supporting the petition), as in
Yamaguchi.

The FY2025 settlements (Bills No. 15 to No. 19 of the September
session) were certified on 2026-10-08 after committee review, so
they are registered as approved with vote records (unlike the
continued-review settlements of Nagasaki and Oita).
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLY_DIR = ROOT / "data" / "reviewed" / "miyazaki-prefecture" / "assembly"
MUNICIPALITY_ID = "jp-local-450006"
ASSEMBLY_ID = "jp-local-450006-assembly-2023"
FEB = f"{ASSEMBLY_ID}-session-2026-02"
SEP = f"{ASSEMBLY_ID}-session-2026-09"
FACTIONS = {
    "宮崎県議会自由民主党": 24,
    "公明党宮崎県議団": 4,
    "県民連合立憲": 3,
    "日本共産党宮崎県議会議員団": 1,
    "無所属の会": 1,
    "チームひむか未来への風": 1,
    "自民党同志会": 1,
}
JCP = "日本共産党宮崎県議会議員団"


def feb(n: int) -> str:
    return f"{ASSEMBLY_ID}-proposal-2026-02-{n:03d}"


def sep(n: int) -> str:
    return f"{ASSEMBLY_ID}-proposal-2026-09-{n:03d}"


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
        ROOT / "data" / "catalog" / "miyazaki_prefecture_assembly_sources.json"
    )
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_scoped_to_the_stage4_issue() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "miyazaki_prefecture_assembly_sources.json"
    )
    assert catalog["scope"] == "issue1361-miyazaki-stage4"
    assert len(catalog["records"]) == 17
    assert {r["municipality_key"] for r in catalog["records"]} == {
        "miyazaki-prefecture"
    }
    for record in catalog["records"]:
        assert record["id"].startswith("miyazaki-pref-assembly-")


def test_assembly_record_counts_the_chair_in_his_faction() -> None:
    (assembly,) = load("assembly_records.json")
    assert validate("schemas/assembly.schema.json", assembly) == []
    assert assembly["id"] == ASSEMBLY_ID
    assert assembly["municipality_id"] == MUNICIPALITY_ID
    assert assembly["seat_count"] == 39
    assert {f["name"]: f["member_count"]
            for f in assembly["factions"]} == FACTIONS
    # the faction memberships (chair included) sum to the 35
    # members in office; 4 of the 39 seats are vacant
    assert sum(FACTIONS.values()) == 35
    assert len(assembly["committees"]) == 9
    assert assembly["term_start"] == "2023-04-30"
    assert assembly["term_end"] == "2027-04-29"


def test_sessions_match_the_official_session_pages() -> None:
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert set(sessions) == {FEB, SEP}
    for session in sessions.values():
        assert validate("schemas/session.schema.json", session) == []
    feb_session = sessions[FEB]
    assert (feb_session["name"], feb_session["start_date"],
            feb_session["end_date"]) == (
        "令和8年2月定例会", "2026-02-20", "2026-03-19")
    sep_session = sessions[SEP]
    assert (sep_session["name"], sep_session["start_date"],
            sep_session["end_date"]) == (
        "令和8年9月定例会", "2026-09-04", "2026-10-08")


def test_proposals_cover_both_sessions() -> None:
    proposals = load("proposals.json")
    assert len(proposals) == 113
    by_session = Counter(p["session_id"] for p in proposals)
    assert by_session == {FEB: 87, SEP: 26}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {
        "budget": 44, "ordinance": 21, "other": 33, "resolution": 6,
        "settlement": 5, "personnel": 1, "petition": 3,
    }
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 112, "rejected": 1}
    for proposal in proposals:
        assert validate("schemas/proposal.schema.json", proposal) == []
        assert proposal["assembly_id"] == ASSEMBLY_ID
    feb_numbers = {
        p["proposal_number"] for p in proposals if p["session_id"] == FEB
    }
    assert {f"議案第{i}号" for i in range(1, 82)} <= feb_numbers
    assert {f"報告第{i}号" for i in (1, 2)} <= feb_numbers
    assert {f"議員発議案第{i}号" for i in range(1, 4)} <= feb_numbers
    assert "請願第19号" in feb_numbers
    sep_numbers = {
        p["proposal_number"] for p in proposals if p["session_id"] == SEP
    }
    assert {f"議案第{i}号" for i in range(1, 20)} <= sep_numbers
    assert {f"議員発議案第{i}号" for i in range(1, 6)} <= sep_numbers
    assert {"請願第21号", "請願第22号"} <= sep_numbers


def test_first_bill_links_the_stage1_fiscal_records() -> None:
    proposals = {p["id"]: p for p in load("proposals.json")}
    bill1 = proposals[feb(1)]
    assert set(bill1["related_fiscal_record_ids"]) == {
        "jp-local-450006-fiscal-2026-total-revenue",
        "jp-local-450006-fiscal-2026-local-tax",
        "jp-local-450006-fiscal-2026-total-expenditure",
    }
    assert bill1["decided_at"] == "2026-03-19"
    assert bill1["outcome"] == "approved"


def test_fy2025_settlements_were_certified_on_2026_10_08() -> None:
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = {v["proposal_id"]: v for v in load("votes.json")}
    for n in range(15, 20):
        pid = sep(n)
        assert proposals[pid]["kind"] == "settlement"
        assert proposals[pid]["outcome"] == "approved"
        assert proposals[pid]["decided_at"] == "2026-10-08"
        assert pid in votes
    assert votes[sep(15)]["method"] == "standing"


def test_votes_methods_follow_the_minutes_crosscheck() -> None:
    votes = load("votes.json")
    assert len(votes) == 113
    methods = Counter(v["method"] for v in votes)
    assert methods == {"standing": 8, "voice": 105}
    for vote in votes:
        assert validate("schemas/vote.schema.json", vote) == []
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["outcome"] in ("approved", "rejected")
    standing = {v["proposal_id"] for v in votes
                if v["method"] == "standing"}
    assert standing == {
        feb(1), feb(33), feb(4), feb(20), feb(30), feb(87),
        sep(1), sep(15),
    }


def test_faction_votes_reproduce_the_published_tables() -> None:
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 113 * 7
    for fv in faction_votes:
        assert validate("schemas/faction_vote.schema.json", fv) == []
        assert fv["for_count"] is None and fv["against_count"] is None
        assert fv["member_count"] == FACTIONS[fv["faction_name"]]
    by_proposal: dict[str, dict[str, str]] = {}
    for fv in faction_votes:
        pid = votes[fv["vote_id"]]["proposal_id"]
        by_proposal.setdefault(pid, {})[fv["faction_name"]] = fv["position"]
    assert len(by_proposal) == 113
    for positions in by_proposal.values():
        assert set(positions) == set(FACTIONS)
    # February Bill No. 1: only the Communist Party group opposed
    assert {f for f, p in by_proposal[feb(1)].items()
            if p == "against"} == {JCP}
    # September Bill No. 1: the Communist Party group and the
    # Liberal Democratic Party Comrades Association opposed
    assert {f for f, p in by_proposal[sep(1)].items()
            if p == "against"} == {JCP, "自民党同志会"}
    # September settlement Bill No. 15: only the Communist Party
    # group opposed
    assert {f for f, p in by_proposal[sep(15)].items()
            if p == "against"} == {JCP}
    # the February petition (proposal 087): the committee reported
    # non-adoption, so the factions marked against the report
    # (Kenmin Rengo Ritsuken and the Communist Party group) are
    # registered as supporting the petition itself
    assert {f for f, p in by_proposal[feb(87)].items()
            if p == "for"} == {"県民連合立憲", JCP}
    assert by_proposal[feb(87)]["宮崎県議会自由民主党"] == "against"


def test_political_activity_expenses_recompute_for_all_units() -> None:
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 46
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert len(factions) == 8
    assert len(members) == 38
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
        assert expense["granted_yen"] - expense["spent_yen"] \
            == expense["returned_yen"]
    # factions: 9 expense categories (no office costs); members: 10
    assert all(len(e["breakdown"]) == 9 for e in factions)
    assert all(len(e["breakdown"]) == 10 for e in members)
    assert sum(e["granted_yen"] for e in factions) == 42_800_000
    assert sum(e["spent_yen"] for e in factions) == 37_272_216
    assert sum(e["returned_yen"] for e in factions) == 5_527_784
    assert sum(e["granted_yen"] for e in members) == 85_600_000
    assert sum(e["spent_yen"] for e in members) == 74_079_873
    assert sum(e["returned_yen"] for e in members) == 11_520_127


def test_disclosure_profile_records_faction_level_publication() -> None:
    (profile,) = load("disclosure_profiles.json")
    assert validate("schemas/disclosure_profile.schema.json", profile) == []
    items = {item["item"]: item for item in profile["items"]}
    assert len(items) == 12
    assert items["faction_votes"]["availability"] == "published"
    assert items["faction_votes"]["granularity"] == "faction"
    assert items["member_votes"]["availability"] == "not_published"
    assert items["political_activity_expense_reports"][
        "availability"] == "published"
    assert items["political_activity_expense_receipts"][
        "availability"] == "published"
    assert items["inspection_trip_reports"]["availability"] == \
        "not_published"


def test_inspection_trips_are_empty() -> None:
    assert load("inspection_trips.json") == []
    assert load("inspection_evidence_packets.json") == []


def test_evidence_packets_cover_every_record() -> None:
    known_sources = source_ids()
    proposal_packets = load("proposal_vote_evidence_packets.json")
    expense_packets = load("expense_evidence_packets.json")
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(proposal_packets) == 113
    assert len(expense_packets) == 46
    assert len(assembly_packets) == 1
    proposals = {p["id"] for p in load("proposals.json")}
    assert {p["subject_id"] for p in proposal_packets} == proposals
    expenses = {e["id"] for e in load("political_activity_expenses.json")}
    assert {p["subject_id"] for p in expense_packets} == expenses
    for packet in proposal_packets + expense_packets + assembly_packets:
        assert validate("schemas/evidence_packet.schema.json", packet) == []
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= known_sources
