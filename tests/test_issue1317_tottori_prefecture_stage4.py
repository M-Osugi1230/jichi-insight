"""Issue #1317 stage 4: Tottori prefectural assembly records."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tottori-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "tottori_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-310000-assembly-2023"
SESSION_FEB = "jp-local-310000-assembly-2023-session-2026-02"
SESSION_SEP = "jp-local-310000-assembly-2023-session-2026-09"
FACTIONS = {"自由民主党", "民主とっとり", "公明党", "無所属"}


def load(name):
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {s["id"] for s in catalog["records"]}


def proposals():
    return load("proposals.json")


def votes_by_proposal():
    return {v["proposal_id"]: v for v in load("votes.json")}


def test_source_catalog_includes_assembly_sources():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 15
    assert {r["municipality_key"] for r in records} == {
        "tottori-prefecture"
    }
    for s in records:
        assert s["id"].startswith("tottori-pref-assembly-")
        assert s["municipality_id"] == "jp-local-310000"
        assert s["category"] == "assembly"


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-310000"
    assert record["name"] == "鳥取県議会"
    assert record["seat_count"] == 35
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {
        "自由民主党": 19,
        "民主とっとり": 6,
        "公明党": 3,
        "無所属": 7,
    }
    assert sum(factions.values()) == 35
    assert len(record["committees"]) == 6
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert set(sessions) == {SESSION_FEB, SESSION_SEP}
    feb = sessions[SESSION_FEB]
    assert feb["name"] == "令和8年2月定例会"
    assert feb["start_date"] == "2026-02-24"
    assert feb["end_date"] == "2026-03-25"
    sep = sessions[SESSION_SEP]
    assert sep["name"] == "令和8年9月定例会"
    assert sep["start_date"] == "2026-09-14"
    assert sep["end_date"] == "2026-10-13"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 108
    kinds = {}
    for p in items:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 35,
        "ordinance": 22,
        "other": 23,
        "personnel": 9,
        "resolution": 6,
        "settlement": 3,
        "petition": 10,
    }
    outcomes = {}
    for p in items:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 95, "rejected": 8, "pending": 5}
    feb = [p for p in items if p["session_id"] == SESSION_FEB]
    sep = [p for p in items if p["session_id"] == SESSION_SEP]
    assert len(feb) == 88
    assert len(sep) == 20


def test_proposal_numbers_cover_official_lists():
    by_session = {}
    for p in proposals():
        by_session.setdefault(p["session_id"], set()).add(
            p["proposal_number"]
        )
    expected_feb = (
        {f"議案第{n}号" for n in range(1, 82)}
        | {"附帯意見（議案第1号関係）"}
        | {f"議員提出議案第{n}号" for n in (1, 2)}
        | {"請願8年-2号", "陳情7年-11号", "陳情8年-1号", "陳情8年-3号"}
    )
    assert by_session[SESSION_FEB] == expected_feb
    expected_sep = (
        {f"議案第{n}号" for n in range(1, 11)}
        | {f"議員提出議案第{n}号" for n in range(1, 5)}
        | {
            "陳情7年-11号", "陳情8年-15号", "陳情8年-16号",
            "陳情8年-17号", "陳情8年-18号", "陳情8年-19号",
        }
    )
    assert by_session[SESSION_SEP] == expected_sep


def test_general_account_budget_link():
    by_key = {
        (p["session_id"], p["proposal_number"]): p for p in proposals()
    }
    budget = by_key[(SESSION_FEB, "議案第1号")]
    assert budget["kind"] == "budget"
    assert sorted(budget["related_fiscal_record_ids"]) == sorted([
        "jp-local-310000-fiscal-2026-total-revenue",
        "jp-local-310000-fiscal-2026-total-expenditure",
        "jp-local-310000-fiscal-2026-local-tax",
    ])
    assert budget["decided_at"] == "2026-03-25"
    assert budget["submitted_at"] == "2026-02-24"
    vote = votes_by_proposal()[budget["id"]]
    assert vote["totals"] == {
        "absent": 0, "abstained": 0, "against": 1, "for": 33,
    }


def test_attached_opinion_registered_as_resolution():
    by_key = {
        (p["session_id"], p["proposal_number"]): p for p in proposals()
    }
    futai = by_key[(SESSION_FEB, "附帯意見（議案第1号関係）")]
    budget = by_key[(SESSION_FEB, "議案第1号")]
    assert futai["kind"] == "resolution"
    assert futai["parent_proposal_id"] == budget["id"]
    assert futai["submitted_by"] == "member"
    assert futai["outcome"] == "approved"


def test_settlements_pending_not_certified():
    settlements = [p for p in proposals() if p["kind"] == "settlement"]
    assert {p["proposal_number"] for p in settlements} == {
        "議案第7号", "議案第8号", "議案第9号",
    }
    for p in settlements:
        # The FY2025 settlement certifications were still under
        # continued examination at the close of the September 2026
        # session; they must not be recorded as certified.
        assert p["session_id"] == SESSION_SEP
        assert p["outcome"] == "pending"
        assert p["decided_at"] is None
    # The only other pending items are Chinjo 7-11, kept under
    # study ("kenkyu ryuho") in both sessions.
    pending = [p for p in proposals() if p["outcome"] == "pending"]
    assert len(pending) == 5
    assert {
        p["proposal_number"] for p in pending if p["kind"] == "petition"
    } == {"陳情7年-11号"}


def test_votes_reconcile_with_member_marks():
    items = load("votes.json")
    assert len(items) == 108
    for v in items:
        # The plenary minutes are held in an external minutes
        # search system and could not be cross-checked, so every
        # method stays "unknown" (tracked in Issue #706).
        assert v["method"] == "unknown"
        assert v["member_vote_availability"] == "published"
        # The chair does not vote; every vote lists the other
        # 34 members, blanks registered as absent.
        assert len(v["member_votes"]) == 34
        tally = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for mv in v["member_votes"]:
            tally[mv["position"]] += 1
        assert tally == v["totals"]
    vbp = votes_by_proposal()
    assert set(vbp) == {p["id"] for p in proposals()}
    by_key = {
        (p["session_id"], p["proposal_number"]): p for p in proposals()
    }
    # The February member opinion bill on US-Iran peace was
    # rejected 12 to 22.
    rejected = by_key[(SESSION_FEB, "議員提出議案第2号")]
    assert rejected["outcome"] == "rejected"
    assert vbp[rejected["id"]]["totals"]["for"] == 12
    assert vbp[rejected["id"]]["totals"]["against"] == 22
    # The September settlement items were carried unanimously
    # into continued examination (pending).
    for n in (7, 8, 9):
        settle = by_key[(SESSION_SEP, f"議案第{n}号")]
        assert vbp[settle["id"]]["totals"]["for"] == 34
        assert vbp[settle["id"]]["vote_date"] == "2026-10-13"


def test_faction_votes_aggregate_from_member_votes():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 108 * 4
    votes = {v["id"]: v for v in load("votes.json")}
    proposals_by_id = {p["id"]: p for p in proposals()}
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], {})[fv["faction_name"]] = fv
    for vote_id, per_faction in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals_by_id[vote["proposal_id"]]
        assert set(per_faction) == FACTIONS
        if proposal["outcome"] == "pending":
            assert vote["vote_date"] in ("2026-03-25", "2026-10-13")
        else:
            assert proposal["decided_at"] == vote["vote_date"]
        # Faction member counts include the chair (35 in total).
        assert sum(fv["member_count"] for fv in per_faction.values()) == 35
        total_for = sum(fv["for_count"] for fv in per_faction.values())
        total_against = sum(
            fv["against_count"] for fv in per_faction.values()
        )
        assert total_for == vote["totals"]["for"]
        assert total_against == vote["totals"]["against"]
        for fv in per_faction.values():
            if fv["for_count"] > 0 and fv["against_count"] > 0:
                assert fv["position"] == "split"
            elif fv["against_count"] == 0 and fv["for_count"] > 0:
                assert fv["position"] == "for"
            elif fv["for_count"] == 0 and fv["against_count"] > 0:
                assert fv["position"] == "against"
            else:
                assert fv["position"] == "absent"
            assert fv["member_count"] >= (
                fv["for_count"] + fv["against_count"]
            )


def test_expenses_reconcile():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 47
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    members = [e for e in expenses if e["recipient_type"] == "member"]
    assert len(factions) == 12
    assert len(members) == 35
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert sum(
            b["amount_yen"] for b in e["breakdown"]
        ) == e["expenditure_yen"]
        assert set(e["sources"]) <= source_ids()
    for e in members:
        assert e["grant_yen"] in (3_000_000, 2_500_000)
    # Two leagues publish no annual income statement, so their
    # grant and returned amounts stay null.
    null_grants = [e for e in expenses if e["grant_yen"] is None]
    assert {e["recipient_name"] for e in null_grants} == {
        "鳥取港港湾整備利活用・圏域発展促進鳥取県議会議員連盟",
        "鳥取県・インド友好議員連盟",
    }
    for e in null_grants:
        assert e["returned_yen"] is None
    for e in expenses:
        if e["grant_yen"] is not None:
            assert max(
                e["grant_yen"] - e["expenditure_yen"], 0
            ) == e["returned_yen"]
    known = [e for e in expenses if e["grant_yen"] is not None]
    assert sum(e["grant_yen"] for e in known) == 112_136_658
    assert sum(e["expenditure_yen"] for e in expenses) == 83_820_864
    assert sum(e["returned_yen"] for e in known) == 31_166_609
    by_name = {e["recipient_name"]: e for e in expenses}
    assert by_name["鳥取県議会自由民主党"]["grant_yen"] == 3_390_000
    assert by_name["鳥取県議会自由民主党"]["expenditure_yen"] == 226_310
    assert by_name["鳥取県議会自由民主党"]["returned_yen"] == 3_163_690
    assert by_name["市谷知子"]["expenditure_yen"] == 0
    assert by_name["市谷知子"]["returned_yen"] == 3_000_000


def test_no_inspection_trips_published():
    assert load("inspection_trips.json") == []
    assert load("inspection_evidence_packets.json") == []


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["political_activity_expense_receipts"][
        "availability"
    ] == "published"
    assert items["inspection_trip_reports"][
        "availability"
    ] == "not_published"


def test_evidence_packets_cover_all_records():
    assembly_packets = load("assembly_evidence_packets.json")
    assert {p["subject_id"] for p in assembly_packets} == {ASSEMBLY_ID}
    pv_packets = load("proposal_vote_evidence_packets.json")
    subjects = {p["subject_id"] for p in pv_packets}
    # One packet per proposal (the Wakayama stage-4 precedent);
    # each packet's claims cover both the proposal and its vote.
    assert subjects == {p["id"] for p in proposals()}
    expense_packets = load("expense_evidence_packets.json")
    assert {p["subject_id"] for p in expense_packets} == {
        e["id"] for e in load("political_activity_expenses.json")
    }
    for packet in assembly_packets + pv_packets + expense_packets:
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= source_ids()
            assert claim["source_ids"]


def test_all_sources_resolve_to_catalog():
    ids = source_ids()
    for name in (
        "assembly_records.json",
        "sessions.json",
        "proposals.json",
        "votes.json",
        "faction_votes.json",
        "political_activity_expenses.json",
        "disclosure_profiles.json",
    ):
        for record in load(name):
            assert set(record["sources"]) <= ids, (name, record["id"])
