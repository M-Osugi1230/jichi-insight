"""Issue #1188: Ibaraki Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "ibaraki-prefecture" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "ibaraki_prefecture_assembly_sources.json"
ASSEMBLY_ID = "jp-local-080004-assembly-2023"
SESSION_ID = "jp-local-080004-assembly-2023-session-2026-02"
FACTION_COLUMNS = [
    "いばらき自民党",
    "公明党",
    "国民民主党",
    "茨城無所属・政策の会",
    "日本共産党",
    "市民ネットワーク",
    "日本維新の会",
    "無所属（秋嘉一）",
    "無所属（金子敏明）",
    "無所属（秋山政明）",
    "無所属（稲川新二）",
]
# The Meisei-kai report's printed breakdown sums to 1,000 yen less
# than its printed spending total; the original document is
# internally inconsistent and is registered as printed.
BREAKDOWN_ADJUSTMENTS = {"明政会": 1000}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_ibaraki_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 25
    assert {r["municipality_key"] for r in records} == {"ibaraki-prefecture"}
    assert len(source_ids()) == 25
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "political_activity_expenses",
        "proposals",
    } <= categories
    assert all(r["id"].startswith("ibaraki-pref-assembly-") for r in records)


def test_assembly_record_matches_official_roster():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-080004"
    assert record["name"] == "茨城県議会"
    assert record["term_start"] == "2023-01-08"
    assert record["term_end"] == "2027-01-07"
    # Statutory strength 62; the official roster (2026-09-01) lists
    # 59 named members (3 vacancies).
    assert record["seat_count"] == 62
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [41, 4, 4, 4, 1, 1, 1, 3]
    assert sum(sizes) == 59
    assert len(record["committees"]) == 11


def test_session_is_2026_first_regular_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年第1回茨城県議会定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-02-26"
    assert session["end_date"] == "2026-03-24"


def test_proposals_cover_all_items_decided_on_2026_03_24():
    proposals = load("proposals.json")
    assert len(proposals) == 83
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {"executive": 79, "member": 4}
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 40,
        "ordinance": 22,
        "other": 19,
        "amendment": 1,
        "resolution": 1,
    }
    assert {p["outcome"] for p in proposals} == {"approved"}
    assert {p["decided_at"] for p in proposals} == {"2026-03-24"}
    by_number = {p["proposal_number"]: p for p in proposals}
    assert set(by_number) == (
        {f"第{i}号議案" for i in range(1, 79)}
        | {"報告第1号"}
        | {f"議第{i}号" for i in range(1, 5)}
    )
    # Only bill No. 1 has a submission date verified against a
    # primary source (stage-1 check of the Finance Division
    # documents); the rest stay null rather than inferred from the
    # session opening day.
    assert by_number["第1号議案"]["submitted_at"] == "2026-02-26"
    assert all(
        p["submitted_at"] is None
        for n, p in by_number.items()
        if n != "第1号議案"
    )
    # No settlement bills were on this session's agenda and no
    # petition was decided, so nothing is pending or a petition.
    assert all(p["kind"] != "settlement" for p in proposals)
    assert all(p["kind"] != "petition" for p in proposals)
    assert by_number["議第4号"]["kind"] == "resolution"
    assert by_number["報告第1号"]["kind"] == "other"


def test_votes_are_faction_attitudes_not_member_votes():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 83
    assert {v["proposal_id"] for v in votes} == set(proposals)
    for vote in votes:
        proposal = proposals[vote["proposal_id"]]
        # The assembly publishes only the factions' declared
        # attitudes. The plenary minutes record the actual votes as
        # show-of-hands (majority) or no-objection, with no faction
        # or member breakdown, so the method cannot be confirmed
        # from the minutes and stays unknown (tracked in #706).
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "not_published"
        assert vote["member_votes"] == []
        assert vote["totals"] is None
        assert vote["vote_date"] == "2026-03-24"
        assert vote["outcome"] == proposal["outcome"]


def test_faction_votes_match_the_official_attitude_table():
    faction_votes = load("faction_votes.json")
    votes = {v["id"]: v for v in load("votes.json")}
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(faction_votes) == 83 * 11
    assert {f["vote_id"] for f in faction_votes} == set(votes)
    by_number = {}
    for row in faction_votes:
        number = proposals[votes[row["vote_id"]]["proposal_id"]][
            "proposal_number"
        ]
        by_number.setdefault(number, {})[row["faction_name"]] = row
    for _number, rows in by_number.items():
        assert set(rows) == set(FACTION_COLUMNS)
        for name, row in rows.items():
            # Faction sizes in March 2026 could not be confirmed
            # from an official roster of that date, so counts stay
            # null; the four unaffiliated columns are individual
            # members by construction (count 1).
            if name.startswith("無所属（"):
                assert row["member_count"] == 1
            else:
                assert row["member_count"] is None
            assert row["for_count"] is None
            assert row["against_count"] is None

    def against(number):
        return {
            name
            for name, row in by_number[number].items()
            if row["position"] == "against"
        }

    # FY2026 general account budget: JCP and Citizens' Network
    # opposed (cross-checked against the coordinate-verified
    # attitude PDF; the stage-1 fiscal note naming a different
    # pair is superseded by this primary-source reading).
    assert against("第1号議案") == {"日本共産党", "市民ネットワーク"}
    # Bill No. 24 (special-post remuneration): three opposed.
    assert against("第24号議案") == {
        "日本共産党",
        "市民ネットワーク",
        "日本維新の会",
    }
    # Member bill No. 1 (members' remuneration): the
    # Ibaraki Independents / Policy Group cell carries both a
    # "for" mark and a footnoted "against" for Sakurai Nobuyuki,
    # so the faction is split.
    gi1 = by_number["議第1号"]
    assert gi1["茨城無所属・政策の会"]["position"] == "split"
    assert against("議第1号") == {
        "日本共産党",
        "市民ネットワーク",
        "日本維新の会",
        "無所属（秋山政明）",
        "無所属（稲川新二）",
    }
    # Full distribution of opposition patterns across the 83 items,
    # as printed in the attitude table (the committee reports read
    # into the 2026-03-24 minutes agree: the bills the committees
    # reported as unanimous are exactly the no-opposition bills in
    # their remit).
    from collections import Counter

    patterns = Counter(
        tuple(sorted(against(n))) for n in by_number
    )
    assert patterns == Counter(
        {
            (): 44,
            ("日本共産党",): 34,
            ("市民ネットワーク", "日本共産党"): 3,
            (
                "市民ネットワーク",
                "日本共産党",
                "日本維新の会",
            ): 1,
            (
                "市民ネットワーク",
                "日本共産党",
                "日本維新の会",
                "無所属（秋山政明）",
                "無所属（稲川新二）",
            ): 1,
        }
    )


def test_expenses_reconcile_with_official_reports():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 12
    assert {e["fiscal_year"] for e in expenses} == {2025}
    assert {e["recipient_type"] for e in expenses} == {"faction"}
    assert {e["recipient_name"] for e in expenses} == {
        "いばらき自民党",
        "茨城県議会公明党議員会",
        "国民民主党茨城県議員団",
        "茨城県無所属・政策の会",
        "立憲いばらき",
        "日本共産党茨城県議会議員団",
        "市民ネットワーク",
        "日本維新の会",
        "神秋会",
        "かすみがうらの会",
        "明政会",
        "茨城筑西の会",
    }
    assert sum(e["granted_yen"] for e in expenses) == 216_000_000
    assert sum(e["spent_yen"] for e in expenses) == 165_863_674
    assert sum(e["returned_yen"] for e in expenses) == 50_136_326
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Only the report forms are published online; receipts are
        # not part of the online disclosure.
        assert expense["receipt_access"] == "not_published"
        assert len(expense["breakdown"]) == 14
        adjustment = BREAKDOWN_ADJUSTMENTS.get(
            expense["recipient_name"], 0
        )
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            + adjustment
            == expense["spent_yen"]
        )
        assert expense["returned_yen"] == (
            expense["granted_yen"] - expense["spent_yen"]
        )


def test_no_inspection_trips_are_published():
    trips = load("inspection_trips.json")
    assert trips == []
    packets = load("inspection_evidence_packets.json")
    assert len(packets) == 1
    assert packets[0]["subject_id"] == ASSEMBLY_ID


def test_disclosure_profile_notes():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["item"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["faction_votes"]["availability"] == "published"
    assert items["faction_votes"]["granularity"] == "faction"
    assert items["member_votes"]["availability"] == "not_published"
    assert (
        items["political_activity_expense_reports"]["granularity"]
        == "faction"
    )
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "not_published"
    )
    assert (
        items["inspection_trip_reports"]["availability"]
        == "not_published"
    )


def test_evidence_packets_cover_every_record():
    proposals = {p["id"] for p in load("proposals.json")}
    votes = {v["id"] for v in load("votes.json")}
    pv = load("proposal_vote_evidence_packets.json")
    assert {
        p["subject_id"] for p in pv if p["subject_type"] == "proposal"
    } == proposals
    assert {
        p["subject_id"] for p in pv if p["subject_type"] == "vote"
    } == votes
    expenses = {e["id"] for e in load("political_activity_expenses.json")}
    ex = load("expense_evidence_packets.json")
    assert {p["subject_id"] for p in ex} == expenses
    assembly_packets = load("assembly_evidence_packets.json")
    assert {p["subject_id"] for p in assembly_packets} == {
        ASSEMBLY_ID,
        SESSION_ID,
        f"{ASSEMBLY_ID}-disclosure-profile",
    }
    assembly_packet = next(
        p for p in assembly_packets if p["subject_id"] == ASSEMBLY_ID
    )
    # Follow-ups: the vote-method cross-check (#706) and the
    # unconfirmed March 2026 faction sizes.
    assert len(assembly_packet["open_questions"]) == 2
    # The FY2025 settlement certification (decided in the 4th
    # regular session, 2026-11-04) is recorded as a settled fact.
    statements = " ".join(
        c["statement"] for c in assembly_packet["claims"]
    )
    assert "認定第2号" in statements
    assert "認定" in statements


def test_all_sources_resolve_to_catalog():
    ids = source_ids()
    for name in (
        "assembly_records.json",
        "sessions.json",
        "proposals.json",
        "votes.json",
        "faction_votes.json",
        "political_activity_expenses.json",
        "inspection_trips.json",
        "disclosure_profiles.json",
    ):
        for record in load(name):
            assert set(record["sources"]) <= ids, (name, record["id"])
    for name in (
        "assembly_evidence_packets.json",
        "proposal_vote_evidence_packets.json",
        "expense_evidence_packets.json",
        "inspection_evidence_packets.json",
    ):
        for packet_record in load(name):
            for claim_record in packet_record["claims"]:
                assert set(claim_record["source_ids"]) <= ids
