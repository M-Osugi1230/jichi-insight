"""Issue #1175: Kochi Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "kochi-prefecture" / "assembly"
CATALOG = (
    ROOT / "data" / "catalog" / "kochi_prefecture_assembly_sources.json"
)
ASSEMBLY_ID = "jp-local-390003-assembly-2023"
SESSION_ID = "jp-local-390003-assembly-2023-session-2026-09"
JIMIN = "自由民主党"
ITTO = "一燈立志の会"
KOMEI = "公明党"
JIYUNOKAZE = "自由の風"
KENMIN = "県民の会"
KYOSAN = "日本共産党"
FACTIONS = {JIMIN, ITTO, KOMEI, JIYUNOKAZE, KENMIN, KYOSAN}
CHAIR = "明神健夫"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def test_catalog_is_kochi_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 70
    assert {r["municipality_key"] for r in records} == {
        "kochi-prefecture"
    }
    assert len(source_ids()) == 70
    categories = {r["category"] for r in records}
    assert {
        "assembly",
        "inspection_trips",
        "political_activity_expenses",
        "proposals",
    } <= categories
    assert all(
        r["id"].startswith("kochi-pref-assembly-") for r in records
    )


def test_assembly_record_matches_official_roster():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-390003"
    assert record["name"] == "高知県議会"
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    # Statutory strength 37, current membership 36 (one vacancy), as
    # printed in the official roster dated 2026-04-01.
    assert record["seat_count"] == 37
    sizes = [f["member_count"] for f in record["factions"]]
    assert sizes == [20, 2, 3, 1, 4, 6]
    assert sum(sizes) == 36
    assert {f["name"] for f in record["factions"]} == FACTIONS
    assert record["committees"] == [
        "総務委員会",
        "危機管理文化厚生委員会",
        "商工農林水産委員会",
        "産業振興土木委員会",
        "議会運営委員会",
        "決算特別委員会",
    ]


def test_session_is_september_2026_regular_session():
    sessions = load("sessions.json")
    assert len(sessions) == 1
    session = sessions[0]
    assert session["id"] == SESSION_ID
    assert session["name"] == "令和8年9月定例会"
    assert session["session_type"] == "regular"
    assert session["start_date"] == "2026-09-25"
    assert session["end_date"] == "2026-10-20"


def test_proposals_cover_all_kinds_and_outcomes():
    proposals = load("proposals.json")
    assert len(proposals) == 49
    assert {p["session_id"] for p in proposals} == {SESSION_ID}
    by_submitter = {}
    for proposal in proposals:
        by_submitter[proposal["submitted_by"]] = (
            by_submitter.get(proposal["submitted_by"], 0) + 1
        )
    assert by_submitter == {"executive": 35, "member": 14}
    kinds = {}
    for proposal in proposals:
        kinds[proposal["kind"]] = kinds.get(proposal["kind"], 0) + 1
    assert kinds == {
        "budget": 3,
        "ordinance": 4,
        "other": 8,
        "resolution": 11,
        "settlement": 23,
    }
    outcomes = {}
    for proposal in proposals:
        outcomes[proposal["outcome"]] = (
            outcomes.get(proposal["outcome"], 0) + 1
        )
    assert outcomes == {"approved": 17, "rejected": 7, "pending": 25}
    # Governor bills 11-12 (public-enterprise surplus dispositions)
    # and reports 1-23 (FY2025 settlements) were referred to the
    # settlement special committee for continued examination:
    # pending, no decided date, no vote record. They are not recorded
    # as certified or otherwise decided.
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert {p["proposal_number"] for p in pending} == (
        {"第11号", "第12号"}
        | {f"報第{i}号" for i in range(1, 24)}
    )
    assert all(p["decided_at"] is None for p in pending)
    # Member bill 3 is the amendment to governor bill 1; it was
    # rejected on 2026-10-20.
    member_bills = {
        p["proposal_number"]: p
        for p in proposals
        if p["proposal_number"].startswith("議発")
    }
    assert len(member_bills) == 14
    assert member_bills["議発第3号"]["outcome"] == "rejected"
    assert member_bills["議発第3号"]["kind"] == "budget"
    assert member_bills["議発第3号"]["decided_at"] == "2026-10-20"
    # Submission dates of member bills 2-14 are not published, so
    # they are null rather than guessed.
    assert member_bills["議発第1号"]["submitted_at"] == "2026-09-25"
    assert all(
        member_bills[f"議発第{i}号"]["submitted_at"] is None
        for i in range(2, 15)
    )


def test_votes_match_decided_proposals():
    votes = load("votes.json")
    proposals = {p["id"]: p for p in load("proposals.json")}
    assert len(votes) == 24
    expected = {
        p["id"] for p in proposals.values() if p["outcome"] != "pending"
    }
    assert len(expected) == 24
    assert {v["proposal_id"] for v in votes} == expected
    for vote in votes:
        # The September 2026 minutes are not yet published (the PDF
        # minutes run through the June 2026 session), so the vote
        # table's nature could not be cross-checked: method is
        # unknown for every vote, tracked in Issue #706.
        assert vote["method"] == "unknown"
        assert vote["member_vote_availability"] == "published"
        assert len(vote["member_votes"]) == 36
        assert vote["outcome"] == proposals[vote["proposal_id"]][
            "outcome"
        ]
        assert vote["vote_date"] == proposals[vote["proposal_id"]][
            "decided_at"
        ]
        totals = vote["totals"]
        marks = [m["position"] for m in vote["member_votes"]]
        assert marks.count("for") == totals["for"]
        assert marks.count("against") == totals["against"]
        assert marks.count("absent") == totals["absent"]
        assert totals["abstained"] == 0
        assert totals["absent"] == 0
        # The chair never votes (printed 議, registered excused) and
        # is excluded from the totals.
        chair = next(
            m for m in vote["member_votes"]
            if m["member_name"] == CHAIR
        )
        assert chair["position"] == "excused"
        assert marks.count("excused") == 1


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

    # Governor bills 1-10 and member bills 1, 2, 4, 5, 6 were
    # unanimous among the 35 voting members.
    for number in (
        [f"第{i}号" for i in range(1, 11)]
        + ["議発第1号", "議発第2号", "議発第4号", "議発第5号", "議発第6号"]
    ):
        assert by_number[number]["totals"] == {
            "absent": 0, "abstained": 0, "against": 0, "for": 35,
        }
    # The amendment (member bill 3) was rejected 6/29: only the six
    # Communist members voted for it.
    assert by_number["議発第3号"]["totals"] == {
        "absent": 0, "abstained": 0, "against": 29, "for": 6,
    }
    for_names = {
        m["member_name"]
        for m in by_number["議発第3号"]["member_votes"]
        if m["position"] == "for"
    }
    assert for_names == {
        "はた愛", "細木良", "岡田芳秀", "岡本和也", "中根佐知", "塚地佐智",
    }
    # Member bill 7 (consumption-tax opinion): 22/13, against were
    # Komei (3), Kenmin no Kai (4) and the Communists (6).
    assert by_number["議発第7号"]["totals"]["for"] == 22
    assert by_number["議発第7号"]["totals"]["against"] == 13
    assert against_names("議発第7号") == {
        "西森美和", "寺内憲資", "西森雅和",
        "水野雪絵", "岡﨑哲也", "岡田竜平", "坂本茂雄",
        "はた愛", "細木良", "岡田芳秀", "岡本和也", "中根佐知", "塚地佐智",
    }
    # Member bill 8: 31/4 (Kenmin no Kai against).
    assert by_number["議発第8号"]["totals"]["for"] == 31
    assert by_number["議発第8号"]["totals"]["against"] == 4
    # Member bills 9-11 rejected 16/19; bills 12-14 rejected 10/25.
    for number in ("議発第9号", "議発第10号", "議発第11号"):
        assert by_number[number]["totals"]["for"] == 16
        assert by_number[number]["totals"]["against"] == 19
    for number in ("議発第12号", "議発第13号", "議発第14号"):
        assert by_number[number]["totals"]["for"] == 10
        assert by_number[number]["totals"]["against"] == 25


def test_faction_votes_are_aggregated_member_marks():
    faction_votes = load("faction_votes.json")
    votes = load("votes.json")
    assert len(faction_votes) == 24 * 6
    assert {fv["vote_id"] for fv in faction_votes} == {
        v["id"] for v in votes
    }
    assert {fv["faction_name"] for fv in faction_votes} == FACTIONS
    for vote in votes:
        rows = [fv for fv in faction_votes if fv["vote_id"] == vote["id"]]
        assert len(rows) == 6
        assert sum(r["member_count"] for r in rows) == 36
        assert sum(r["for_count"] for r in rows) == vote["totals"]["for"]
        assert (
            sum(r["against_count"] for r in rows)
            == vote["totals"]["against"]
        )
        # The chair belongs to the LDP: its member_count includes him
        # (20) but he is in neither the for nor the against count.
        jimin = next(r for r in rows if r["faction_name"] == JIMIN)
        assert jimin["member_count"] == 20
        assert jimin["for_count"] + jimin["against_count"] <= 19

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

    # Member bill 9: the LDP voted against with all 19 voting
    # members; Kenmin no Kai voted for with 4.
    row = faction_row("議発第9号", JIMIN)
    assert row["position"] == "against"
    assert row["against_count"] == 19
    row = faction_row("議発第9号", KENMIN)
    assert row["position"] == "for"
    assert row["for_count"] == 4
    # No faction was split in this session.
    assert all(fv["position"] != "split" for fv in faction_votes)


def test_expenses_reconcile_with_official_totals():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 45
    assert {e["fiscal_year"] for e in expenses} == {2025}
    types = {}
    for expense in expenses:
        types[expense["recipient_type"]] = (
            types.get(expense["recipient_type"], 0) + 1
        )
    assert types == {"faction": 6, "member": 39}
    # Totals reconcile exactly with the official summary table
    # (factions + sitting members) plus the three resigned members'
    # confirmed amounts.
    assert sum(e["granted_yen"] for e in expenses) == 120_400_000
    assert sum(e["spent_yen"] for e in expenses) == 97_996_468
    assert sum(e["returned_yen"] for e in expenses) == 22_746_759
    for expense in expenses:
        assert expense["report_status"] == "published"
        # Reports, ledgers and receipt sheets are published online
        # per faction / member.
        assert expense["receipt_access"] == "online"
        assert len(expense["breakdown"]) == 10
        assert (
            sum(b["amount_yen"] for b in expense["breakdown"])
            == expense["spent_yen"]
        )
        if expense["spent_yen"] <= expense["granted_yen"]:
            # Returned amounts are printed on the confirmed-amount
            # basis; where reported spending did not exceed the
            # grant, granted - spent == returned as printed.
            assert expense["returned_yen"] == (
                expense["granted_yen"] - expense["spent_yen"]
            )
        else:
            # Eight units reported spending above the grant; the
            # summary prints the confirmed amount capped at the
            # grant and a returned amount of zero.
            assert expense["returned_yen"] == 0
    by_name = {e["recipient_name"]: e for e in expenses}
    # Two members received partial-year grants (140,000 yen/month):
    # Hamaguchi one month, Okazaki two months.
    assert by_name["浜口卓也"]["granted_yen"] == 140_000
    assert by_name["岡﨑哲也"]["granted_yen"] == 280_000
    assert by_name["水野雪絵"]["granted_yen"] == 140_000
    # The Ittou Risshi no Kai faction reported 13,500 yen over its
    # grant; the printed returned amount is zero.
    itto = by_name["一燈立志の会"]
    assert itto["granted_yen"] == 4_900_000
    assert itto["spent_yen"] == 4_913_500
    assert itto["returned_yen"] == 0
    # Ageta's itemised breakdown, read from his published report.
    ageta = by_name["上田貢太郎"]
    items = {b["category"]: b["amount_yen"] for b in ageta["breakdown"]}
    assert items["調査研究費"] == 310_594
    assert items["広報広聴費"] == 913_920
    assert items["事務所費"] == 166_499
    assert items["事務費"] == 336_369
    assert ageta["spent_yen"] == 1_727_382
    assert ageta["returned_yen"] == 0
    # Resigned members: amounts confirmed by the official
    # confirmation documents.
    assert by_name["武石利彦"]["returned_yen"] == 354_484
    assert by_name["田所裕介"]["returned_yen"] == 278_202
    assert by_name["橋本敏男"]["returned_yen"] == 415_200


def test_trips_are_committee_inspections_without_costs():
    trips = load("inspection_trips.json")
    assert len(trips) == 4
    assert {t["trip_type"] for t in trips} == {"domestic"}
    for trip in trips:
        assert trip["report_status"] == "published"
        # Participant names and costs are not published in the
        # committee reports, so they are not reconstructed.
        assert trip["participants"] == []
        assert trip["participant_count"] is None
        assert trip["cost_status"] == "not_published"
        assert trip["total_cost_yen"] is None
        assert trip["destinations"]
    by_title = {t["title"]: t for t in trips}
    somu = by_title["令和8年度総務委員会県外調査"]
    assert somu["start_date"] == "2026-09-02"
    assert somu["end_date"] == "2026-09-04"
    assert "北海道松前高等学校" in somu["destinations"]


def test_disclosure_profile_has_twelve_items():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = profiles[0]["items"]
    assert len(items) == 12
    assert {i["item"] for i in items} == {
        "member_roster",
        "faction_composition",
        "committee_composition",
        "proposals_and_results",
        "faction_votes",
        "member_votes",
        "political_activity_expense_reports",
        "political_activity_expense_receipts",
        "inspection_trip_reports",
        "meeting_minutes",
        "session_broadcast",
        "petition_results",
    }


def test_evidence_packets_cover_every_record():
    proposals = load("proposals.json")
    votes = load("votes.json")
    expenses = load("political_activity_expenses.json")
    trips = load("inspection_trips.json")
    pv = load("proposal_vote_evidence_packets.json")
    assert len(pv) == 49 + 24
    subjects = {(p["subject_type"], p["subject_id"]) for p in pv}
    assert subjects == (
        {("proposal", p["id"]) for p in proposals}
        | {("vote", v["id"]) for v in votes}
    )
    ep = load("expense_evidence_packets.json")
    assert len(ep) == 45
    assert {p["subject_id"] for p in ep} == {e["id"] for e in expenses}
    ip = load("inspection_evidence_packets.json")
    assert len(ip) == 4
    assert {p["subject_id"] for p in ip} == {t["id"] for t in trips}
    ap = load("assembly_evidence_packets.json")
    assert len(ap) == 1
    assert ap[0]["subject_id"] == ASSEMBLY_ID
    assert ap[0]["subject_type"] == "assembly"


def test_all_sources_resolve_to_the_catalog():
    ids = source_ids()
    for name in (
        "assembly_records.json",
        "sessions.json",
        "proposals.json",
        "votes.json",
        "faction_votes.json",
        "political_activity_expenses.json",
        "inspection_trips.json",
    ):
        for record in load(name):
            assert set(record["sources"]) <= ids, (name, record["id"])
    for name in (
        "assembly_evidence_packets.json",
        "proposal_vote_evidence_packets.json",
        "expense_evidence_packets.json",
        "inspection_evidence_packets.json",
    ):
        for packet in load(name):
            for claim in packet["claims"]:
                assert set(claim["source_ids"]) <= ids, (
                    name,
                    packet["id"],
                )
