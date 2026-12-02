"""Issue #1248: Yamanashi Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "yamanashi-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "yamanashi_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-190004-assembly-2023"
SESSION_ID = "jp-local-190004-assembly-2023-session-2026-09"
SEIFU = "自由民主党 政風やまなし"
SHINRYOKU = "自由民主党新緑の会"
MIRAI = "未来やまなし"
KAINOKUNI = "自由民主党・開の国"
KYOSAN = "日本共産党"
KENMIN = "やまなし県民会議"
EGAO = "えがお夢"
FACTIONS = {SEIFU, SHINRYOKU, MIRAI, KAINOKUNI, KYOSAN, KENMIN, EGAO}
SPEAKER = "宮本秀憲"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_yamanashi_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 17
    assert {r["municipality_key"] for r in records} == {
        "yamanashi-prefecture"
    }
    assert len(source_ids()) == 17
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "political_activity_expenses",
        "proposals",
    } <= categories


def test_assembly_record_matches_session_time_roster():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-190004"
    assert record["name"] == "山梨県議会"
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 37; the roster at the session's final day
    # (2026-10-15, per the official vote table) is 34 members in
    # seven factions.
    assert record["seat_count"] == 37
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [15, 7, 5, 3, 2, 1, 1]
    assert sum(sizes) == 34
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert len(record["committees"]) == 7
    assert "決算特別委員会" in record["committees"]


def test_session_is_r8_september_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年9月定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-25"
    assert session["end_date"] == "2026-10-15"


def test_proposals_cover_all_24_items():
    proposals = load("proposals.json")
    assert len(proposals) == 24
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {
        "executive": 19,
        "member": 4,
        "resident_petition": 1,
    }
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 4,
        "ordinance": 3,
        "other": 9,
        "personnel": 3,
        "petition": 1,
        "resolution": 2,
        "settlement": 2,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 22, "pending": 2}
    # The two pending items are the FY2025 settlements (認第1・2号),
    # sent to closed-session continued review on 2026-10-15; they
    # must not be recorded as certified.
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert {p["proposal_number"] for p in pending} == {"認第1号", "認第2号"}
    for proposal in proposals:
        if proposal["outcome"] == "pending":
            assert proposal["decided_at"] is None
        else:
            assert proposal["decided_at"] == "2026-10-15"
    by_number = {p["proposal_number"]: p for p in proposals}
    # Submission dates as printed in the official bill list.
    assert by_number["第82号"]["submitted_at"] == "2026-09-25"
    assert by_number["認第1号"]["submitted_at"] == "2026-09-25"
    assert by_number["承第3号"]["submitted_at"] == "2026-09-25"
    assert by_number["第92号"]["submitted_at"] == "2026-10-15"
    assert by_number["同第4号"]["submitted_at"] == "2026-10-15"
    assert by_number["議第13号"]["submitted_at"] == "2026-10-15"
    # The petition's acceptance date is not published in the
    # session documents, so it stays null rather than guessed.
    assert by_number["第8-4号"]["submitted_at"] is None
    assert by_number["第8-4号"]["kind"] == "petition"


def test_votes_use_member_level_table_and_minutes_methods():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 24
    assert {v["vote_date"] for v in votes} == {"2026-10-15"}
    methods = [v["method"] for v in votes]
    # Cross-checked against the 2026-10-15 plenary minutes: bills
    # 83/84/85 and member bill 16 were decided by standing vote,
    # everything else (including the continuation decisions for the
    # two settlements) by no-objection.
    assert methods.count("standing") == 4
    assert methods.count("unanimous") == 20
    standing_numbers = {
        proposals[v["proposal_id"]]["proposal_number"]
        for v in votes
        if v["method"] == "standing"
    }
    assert standing_numbers == {"第83号", "第84号", "第85号", "議第16号"}
    for vote in votes:
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        if proposal["outcome"] == "pending":
            # Continued-review settlements: no published vote split.
            assert vote["totals"] is None
            assert vote["member_votes"] == []
            assert vote["member_vote_availability"] == "not_published"
            continue
        # Member-level votes are published in the official table:
        # 33 voting members (the speaker does not vote).
        assert vote["member_vote_availability"] == "published"
        assert len(vote["member_votes"]) == 33
        assert SPEAKER not in {
            m["member_name"] for m in vote["member_votes"]
        }
        totals = vote["totals"]
        assert totals["absent"] == 0
        assert totals["abstained"] == 0
        assert totals["for"] + totals["against"] == 33
        counted_for = sum(
            1 for m in vote["member_votes"] if m["position"] == "for"
        )
        counted_against = sum(
            1 for m in vote["member_votes"] if m["position"] == "against"
        )
        assert counted_for == totals["for"]
        assert counted_against == totals["against"]
        if proposal["proposal_number"] in standing_numbers:
            # The only dissenters, exactly as printed: the two
            # Japanese Communist Party members.
            assert totals == {
                "absent": 0, "abstained": 0, "against": 2, "for": 31,
            }
            assert {
                m["member_name"]
                for m in vote["member_votes"]
                if m["position"] == "against"
            } == {"名取泰", "菅野幹子"}
        else:
            assert totals == {
                "absent": 0, "abstained": 0, "against": 0, "for": 33,
            }


def test_faction_votes_aggregate_the_member_table():
    faction_votes = load("faction_votes.json")
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    # Seven session-time factions for each of the 22 decided items;
    # the two pending settlements have no faction votes.
    assert len(faction_votes) == 22 * 7
    decided_vote_ids = {
        v["id"]
        for v in votes
        if proposals[v["proposal_id"]]["outcome"] != "pending"
    }
    assert {fv["vote_id"] for fv in faction_votes} == decided_vote_ids
    assert {fv["faction_name"] for fv in faction_votes} == FACTIONS
    positions = [fv["position"] for fv in faction_votes]
    assert positions.count("for") == 150
    assert positions.count("against") == 4
    assert positions.count("split") == 0
    # Counts are aggregated from the published member table; the
    # speaker is inside Seifu's member_count but never votes.
    for fv in faction_votes:
        assert fv["for_count"] is not None
        assert fv["against_count"] is not None
        assert fv["member_count"] is not None
    by_number = {
        proposals[v["proposal_id"]]["proposal_number"]: v["id"]
        for v in votes
    }

    def rows_of(number):
        vote_id = by_number[number]
        return {
            fv["faction_name"]: fv
            for fv in faction_votes
            if fv["vote_id"] == vote_id
        }

    split_rows = rows_of("第85号")
    assert split_rows[KYOSAN]["position"] == "against"
    assert split_rows[KYOSAN]["against_count"] == 2
    assert split_rows[SEIFU]["position"] == "for"
    assert split_rows[SEIFU]["member_count"] == 15
    assert split_rows[SEIFU]["for_count"] == 14
    # Faction counts reconcile with the vote totals.
    for number, vote in (
        (n, v) for n, v in by_number.items()
    ):
        rows = rows_of(number)
        if not rows:
            continue
        vote_record = next(v for v in votes if v["id"] == vote)
        assert (
            sum(r["for_count"] for r in rows.values())
            == vote_record["totals"]["for"]
        )
        assert (
            sum(r["against_count"] for r in rows.values())
            == vote_record["totals"]["against"]
        )


def test_expenses_cover_the_45_fy2025_reports():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 45
    assert {e["fiscal_year"] for e in expenses} == {2025}
    types = [e["recipient_type"] for e in expenses]
    assert types.count("member") == 36
    assert types.count("faction") == 9
    assert {e["recipient_name"] for e in expenses
            if e["recipient_type"] == "faction"} == {
        SEIFU, SHINRYOKU, MIRAI, KAINOKUNI, KYOSAN,
        "公明党", "リベラル山梨", KENMIN, EGAO,
    }
    # Every member report prints the same grant: the ordinance's
    # 230,000 yen per month times twelve.
    assert {
        e["granted_yen"] for e in expenses
        if e["recipient_type"] == "member"
    } == {2_760_000}
    assert sum(e["granted_yen"] for e in expenses) == 120_660_000
    assert sum(e["spent_yen"] for e in expenses) == 110_903_384
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Receipt copies are viewable only at the assembly office.
        assert expense["receipt_access"] == "in_person_only"
        # The printed category amounts sum to the printed total.
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            == expense["spent_yen"]
        )
        if expense["returned_yen"] is not None:
            assert expense["returned_yen"] == (
                expense["granted_yen"] - expense["spent_yen"]
            )
    # Reports whose spending exceeds the grant print a zero
    # balance; returned_yen cannot be negative in the schema, so it
    # stays null (Ishikawa/Maebashi precedent).
    over = [e for e in expenses if e["spent_yen"] > e["granted_yen"]]
    assert len(over) == 22
    assert all(e["returned_yen"] is None for e in over)
    by_name = {e["recipient_name"]: e for e in expenses}
    assert by_name["菅野幹子"]["returned_yen"] == 1_751_762
    assert by_name["宮本秀憲"]["returned_yen"] == 0
    assert by_name[KENMIN]["returned_yen"] is None
    # Dobashi's report uses the old 政務調査費 form; the category
    # name is registered exactly as printed.
    dobashi_categories = {
        b["category"] for b in by_name["土橋亨"]["breakdown"]
    }
    assert "広報費" in dobashi_categories
    assert "広聴広報費" not in dobashi_categories


def test_inspection_trips_cover_fy2025_publication():
    trips = load("inspection_trips.json")
    assert len(trips) == 6
    assert {t["trip_type"] for t in trips} == {"domestic"}
    assert {t["report_status"] for t in trips} == {"published"}
    assert {t["cost_status"] for t in trips} == {"not_published"}
    organizers = [t["title"] for t in trips]
    assert sum(SEIFU in t for t in organizers) == 2
    assert sum(MIRAI in t for t in organizers) == 2
    for trip in trips:
        assert trip["start_date"] >= "2025-04-01"
        assert trip["end_date"] <= "2026-03-31"
        assert trip["participants"] == []
        assert trip["participant_count"] is None


def test_disclosure_profile_notes():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    # Required since the cluster-27 lesson.
    assert profiles[0]["as_of"] == "2026-12-02"
    items = {item["item"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "published"
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "restricted"
    )
    assert items["inspection_trip_reports"]["availability"] == (
        "published"
    )
    assert items["petition_results"]["availability"] == "published"
    # The minutes cross-check succeeded, so the method basis is
    # recorded rather than left unknown.
    assert "起立採決" in items["meeting_minutes"]["note"]
    assert "突合" in items["meeting_minutes"]["note"]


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
    trips = {t["id"] for t in load("inspection_trips.json")}
    tp = load("inspection_evidence_packets.json")
    assert {p["subject_id"] for p in tp} == trips
    assembly_packets = load("assembly_evidence_packets.json")
    assert {
        p["subject_id"] for p in assembly_packets
    } == {ASSEMBLY_ID, SESSION_ID}
    assembly_packet = next(
        p for p in assembly_packets if p["subject_id"] == ASSEMBLY_ID
    )
    # Follow-ups: the pending settlements once decided, the six
    # continued petitions once officially listed, other sessions.
    assert len(assembly_packet["open_questions"]) == 3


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
