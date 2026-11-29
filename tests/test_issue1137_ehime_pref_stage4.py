"""Issue #1137: Ehime Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "ehime-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "ehime_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-380008-assembly-2023"
SESSION_ID = "jp-local-380008-assembly-2023-session-2026-09"
JIMIN = "自由民主党"
ISHIN = "愛媛維新の会"
KOMEI = "公明党"
LIBERAL = "リベラル愛媛"
KYOSAN = "日本共産党"
NETWORK = "ネットワーク市民の窓"
KOKUMIN = "国民民主党"
MUSHOZOKU = "無所属"
FACTIONS = {
    JIMIN, ISHIN, KOMEI, LIBERAL, KYOSAN, NETWORK, KOKUMIN, MUSHOZOKU,
}
CHAIR = "松尾和久"
ABSENT_ALL = {"明比昭治", "石川剛", "越智忍"}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_ehime_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 18
    assert {r["municipality_key"] for r in records} == {
        "ehime-prefecture"
    }
    assert len(source_ids()) == 18
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "inspection_trips",
        "political_activity_expenses",
        "proposals",
    } <= categories
    assert all(
        r["id"].startswith("ehime-pref-assembly-") for r in records
    )


def test_assembly_record_matches_official_roster():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-380008"
    assert record["name"] == "愛媛県議会"
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 47, current membership 45. The two vacancies
    # were derived from the district roster (printed seats minus
    # listed members): Matsuyama/Kamiukena 1, Saijo 1.
    assert record["seat_count"] == 47
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [30, 4, 3, 2, 1, 1, 1, 3]
    assert sum(sizes) == 45
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert len(record["committees"]) == 12


def test_session_is_397th_regular_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年9月第397回定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-09"
    assert session["end_date"] == "2026-10-06"


def test_proposals_cover_all_kinds_and_outcomes():
    proposals = load("proposals.json")
    assert len(proposals) == 34
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {
        "executive": 20,
        "member": 10,
        "resident_petition": 4,
    }
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 2,
        "ordinance": 4,
        "other": 8,
        "personnel": 3,
        "petition": 4,
        "resolution": 9,
        "settlement": 4,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 25, "rejected": 5, "pending": 4}
    # The four FY2025 settlement bills (78-81) were referred to the
    # settlement special committee for continued examination during
    # the recess: pending, no decided date, no vote record. They are
    # not recorded as certified.
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert {p["proposal_number"] for p in pending} == {
        "第78号", "第79号", "第80号", "第81号",
    }
    assert all(p["decided_at"] is None for p in pending)
    assert all(p["kind"] == "settlement" for p in pending)
    # The four petitions were all not adopted on 2026-10-06.
    petitions = [p for p in proposals if p["kind"] == "petition"]
    assert len(petitions) == 4
    assert all(p["outcome"] == "rejected" for p in petitions)
    assert all(p["decided_at"] == "2026-10-06" for p in petitions)
    assert all(
        p["submitted_by"] == "resident_petition" for p in petitions
    )
    # Member bill 12 (working-hours opinion) was the only rejected
    # member bill.
    member_bills = {
        p["proposal_number"]: p
        for p in proposals
        if p["proposal_number"].startswith("議発")
    }
    assert len(member_bills) == 10
    assert member_bills["議発第12号"]["outcome"] == "rejected"
    assert all(
        member_bills[f"議発第{i}号"]["outcome"] == "approved"
        for i in range(3, 12)
    )
    # The 11 governor-submitted reports （報告） are not decision
    # items and are not registered.
    assert all(
        not p["proposal_number"].startswith("報告") for p in proposals
    )


def test_votes_match_decided_proposals():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 30
    expected = {
        p["id"] for p in proposals.values() if p["outcome"] != "pending"
    }
    assert len(expected) == 30
    assert {v["proposal_id"] for v in votes} == expected
    for vote in votes:
        # The assembly publishes no web minutes (booklets only), so
        # the vote table's nature could not be cross-checked against
        # the minutes: method is unknown for every vote, tracked in
        # Issue #706.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "published"
        assert len(vote["member_votes"]) == 45
        assert vote["outcome"] == proposals[vote["proposal_id"]][
            "outcome"
        ]
        assert vote["vote_date"] == "2026-10-06"
        totals = vote["totals"]
        marks = [m["position"] for m in vote["member_votes"]]
        assert marks.count("for") == totals["for"]
        assert marks.count("against") == totals["against"]
        assert marks.count("absent") == totals["absent"]
        assert totals["abstained"] == 0
        # Three members were absent from every vote; the chair never
        # votes (printed ━, registered excused).
        absent = {
            m["member_name"]
            for m in vote["member_votes"]
            if m["position"] == "absent"
        }
        assert absent == ABSENT_ALL
        chair = next(
            m for m in vote["member_votes"]
            if m["member_name"] == CHAIR
        )
        assert chair["position"] == "excused"


def test_member_vote_splits_match_the_printed_table():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    by_number = {
        proposals[v["proposal_id"]]["proposal_number"]: v for v in votes
    }

    def against_names(number):
        return {
            m["member_name"]
            for m in by_number[number]["member_votes"]
            if m["position"] == "against"
        }

    # Bill 73 (general account supplementary budget): the Communist
    # and Network members against, 39/2.
    assert by_number["第73号"]["totals"] == {
        "absent": 3, "abstained": 0, "against": 2, "for": 39,
    }
    assert against_names("第73号") == {"田中克彦", "武井多佳子"}
    # Bills 84/85: 40/1.
    for number in ("第84号", "第85号"):
        assert by_number[number]["totals"]["for"] == 40
        assert by_number[number]["totals"]["against"] == 1
    # Bill 91 (audit commissioner appointment): 38 for, one member
    # recused （高橋英行）, two members left the chamber （田中克彦・
    # 武井多佳子）: 4 excused in total including the chair.
    vote91 = by_number["第91号"]
    assert vote91["totals"] == {
        "absent": 3, "abstained": 0, "against": 0, "for": 38,
    }
    excused91 = {
        m["member_name"]
        for m in vote91["member_votes"]
        if m["position"] == "excused"
    }
    assert excused91 == {CHAIR, "高橋英行", "田中克彦", "武井多佳子"}
    # Petitions: 4 for / 37 against each.
    for n in (35, 36, 37, 38):
        vote = by_number[f"請願受理番号第{n}号"]
        assert vote["totals"]["for"] == 4
        assert vote["totals"]["against"] == 37
    # Member bill 9: 39/2. Member bill 12 rejected 5/36.
    assert by_number["議発第9号"]["totals"]["for"] == 39
    assert by_number["議発第9号"]["totals"]["against"] == 2
    assert by_number["議発第12号"]["totals"] == {
        "absent": 3, "abstained": 0, "against": 36, "for": 5,
    }


def test_faction_votes_are_aggregated_member_marks():
    faction_votes = load("faction_votes.json")
    votes = load("votes.json")
    assert len(faction_votes) == 30 * 8
    assert {fv["vote_id"] for fv in faction_votes} == {
        v["id"] for v in votes
    }
    assert {fv["faction_name"] for fv in faction_votes} == FACTIONS
    for vote in votes:
        rows = [fv for fv in faction_votes if fv["vote_id"] == vote["id"]]
        assert len(rows) == 8
        assert sum(r["member_count"] for r in rows) == 45
        assert sum(r["for_count"] for r in rows) == vote["totals"]["for"]
        assert (
            sum(r["against_count"] for r in rows)
            == vote["totals"]["against"]
        )
        # The chair belongs to the LDP: its member_count includes him
        # (30) but he is in neither the for nor the against count.
        jimin = next(r for r in rows if r["faction_name"] == JIMIN)
        assert jimin["member_count"] == 30
        assert jimin["for_count"] + jimin["against_count"] <= 29

    def faction_row(number, faction):
        proposals = {p["id"]: p for p in load("proposals.json")}
        vote = next(
            v for v in votes
            if proposals[v["proposal_id"]]["proposal_number"] == number
        )
        return next(
            fv for fv in faction_votes
            if fv["vote_id"] == vote["id"]
            and fv["faction_name"] == faction
        )

    # Bill 73: the single-member Communist and Network factions voted
    # against; the LDP voted for with 27 voting members (30 minus the
    # chair and two absent members).
    row = faction_row("第73号", KYOSAN)
    assert row["position"] == "against"
    assert row["against_count"] == 1
    row = faction_row("第73号", NETWORK)
    assert row["position"] == "against"
    row = faction_row("第73号", JIMIN)
    assert row["position"] == "for"
    assert row["for_count"] == 27


def test_expenses_reconcile_with_official_totals():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 47
    assert {e["fiscal_year"] for e in expenses} == {2025}
    assert all(e["recipient_type"] == "member" for e in expenses)
    # Grants reconcile exactly with the official list's printed
    # total. Spent/returned use the two corrected reports' final
    # values, so they differ from the list's printed totals
    # (159,552,921 / 20,627,079) by the 17,750 yen of corrections.
    assert sum(e["granted_yen"] for e in expenses) == 180_180_000
    assert sum(e["spent_yen"] for e in expenses) == 159_535_171
    assert sum(e["returned_yen"] for e in expenses) == 20_644_829
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Receipt sheets are published on the web per member.
        assert expense["receipt_access"] == "online"
        assert expense["returned_yen"] == (
            expense["granted_yen"] - expense["spent_yen"]
        )
        assert len(expense["breakdown"]) == 10
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            == expense["spent_yen"]
        )
    by_name = {e["recipient_name"]: e for e in expenses}
    # Two members received 8-month grants (330,000 yen/month) and one
    # retired member a 2-month grant.
    assert by_name["神野恭多"]["granted_yen"] == 2_640_000
    assert by_name["加藤瑞穂"]["granted_yen"] == 2_640_000
    assert by_name["石川稔"]["granted_yen"] == 660_000
    # Nishida's report was corrected (meeting expenses reduced by
    # 9,250 yen); the corrected values are registered.
    nishida = by_name["西田洋一"]
    assert nishida["spent_yen"] == 2_538_720
    assert nishida["returned_yen"] == 1_421_280
    meeting = next(
        b for b in nishida["breakdown"] if b["category"] == "会議費"
    )
    assert meeting["amount_yen"] == 329_620
    # Yamazaki's report was corrected (research expenses reduced by
    # 8,500 yen); the corrected values are registered.
    yamazaki = by_name["山﨑洋靖"]
    assert yamazaki["spent_yen"] == 3_828_211
    assert yamazaki["returned_yen"] == 131_789
    research = next(
        b for b in yamazaki["breakdown"]
        if b["category"] == "調査研究費"
    )
    assert research["amount_yen"] == 1_113_540
    # Kannō's report prints a transposed balance (8,536); the
    # arithmetically consistent official-list value is registered.
    assert by_name["神野恭多"]["returned_yen"] == 8_563


def test_inspection_trips_are_the_two_recent_overseas_dispatches():
    trips = load("inspection_trips.json")
    assert len(trips) == 2
    assert {t["cost_status"] for t in trips} == {"not_published"}
    assert all(t["total_cost_yen"] is None for t in trips)
    assert all(t["report_status"] == "published" for t in trips)
    assert all(t["trip_type"] == "overseas" for t in trips)
    by_id = {t["id"]: t for t in trips}
    taiwan = by_id[ASSEMBLY_ID + "-inspection-fy2026-overseas-taiwan"]
    assert (taiwan["start_date"], taiwan["end_date"]) == (
        "2026-04-14",
        "2026-04-17",
    )
    assert taiwan["participant_count"] == 8
    assert "鈴木俊広" in taiwan["participants"]
    usa = by_id[ASSEMBLY_ID + "-inspection-fy2025-overseas-usa"]
    assert (usa["start_date"], usa["end_date"]) == (
        "2025-11-08",
        "2025-11-13",
    )
    assert usa["participant_count"] == 5
    assert all(
        len(t["participants"]) == t["participant_count"] for t in trips
    )


def test_disclosure_profile_notes():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {item["item"]: item for item in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "published"
    # Minutes are booklet-only and not published on the web.
    assert items["meeting_minutes"]["availability"] == "not_found"
    assert "unknown" in items["meeting_minutes"]["note"]
    assert (
        items["political_activity_expense_receipts"]["availability"]
        == "published"
    )
    assert "西条市" in items["member_roster"]["note"]
    assert "不採択" in items["petition_results"]["note"]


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
    ins = load("inspection_evidence_packets.json")
    assert {p["subject_id"] for p in ins} == trips
    assembly_packets = load("assembly_evidence_packets.json")
    assert {
        p["subject_id"] for p in assembly_packets
    } == {ASSEMBLY_ID, SESSION_ID}
    assembly_packet = next(
        p for p in assembly_packets if p["subject_id"] == ASSEMBLY_ID
    )
    # Follow-ups: the four pending settlement bills and the
    # unconfirmable vote-table nature (no web minutes), both tracked
    # in Issue #706.
    assert len(assembly_packet["open_questions"]) == 2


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
