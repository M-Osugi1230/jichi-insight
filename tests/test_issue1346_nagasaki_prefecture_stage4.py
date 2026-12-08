"""Issue #1346: Nagasaki Prefectural Assembly stage-4 registration checks."""

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "nagasaki-prefecture" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "nagasaki_prefecture_assembly_sources.json"
ASSEMBLY_ID = "jp-local-420000-assembly-2023"
SESSION_MAR = "jp-local-420000-assembly-2023-session-2026-03"
SESSION_SEP = "jp-local-420000-assembly-2023-session-2026-09"
FACTIONS = {
    "自由民主党": 30,
    "改革21": 9,
    "公明党": 3,
    "日本共産党": 1,
    "もったいないよ長崎": 1,
    "まっすぐ長崎": 1,
    "もっと身近な県政の会": 1,
}
MEMBERS = [
    "田中愛国", "小林克敏", "中山功", "溝口芙美雄", "徳永達也", "外間雅広",
    "前田哲也", "中島浩介", "ごうまなみ", "松本洋介", "山本由夫", "宅島寿一",
    "近藤智昭", "大場博文", "中村一三", "石本政弘", "山下博史", "千住良治",
    "坂口慎一", "清川久義", "鵜瀬和博", "初手安幸", "山村健志", "中村俊介",
    "大久保堅太", "冨岡孝介", "畑島晃貴", "虎島泰洋", "田川正毅", "永安健次",
    "山田朋子", "山口初實", "坂本浩", "堤典子", "饗庭敦子", "中村泰輔",
    "赤木幸仁", "まきやま大和", "白川鮎美", "川崎祥司", "宮本法広",
    "本多泰邦", "堀江ひとみ", "大倉聡", "湊亮太", "下条博文",
]


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def proposals():
    return load("proposals.json")


def votes_by_proposal():
    return {v["proposal_id"]: v for v in load("votes.json")}


def test_catalog_is_nagasaki_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 17
    assert {r["municipality_key"] for r in records} == {"nagasaki-prefecture"}
    assert len(source_ids()) == 17


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-420000"
    assert record["name"] == "長崎県議会"
    assert record["seat_count"] == 46
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == FACTIONS
    assert sum(factions.values()) == 46
    assert len(record["committees"]) == 9
    assert "予算決算委員会" in record["committees"]
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert len(sessions) == 2
    mar = sessions[SESSION_MAR]
    assert mar["name"] == "令和8年3月定例会"
    assert mar["start_date"] == "2026-03-11"
    assert mar["end_date"] == "2026-03-30"
    sep = sessions[SESSION_SEP]
    assert sep["name"] == "令和8年9月定例会"
    assert sep["start_date"] == "2026-09-07"
    assert sep["end_date"] == "2026-10-05"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 102
    kinds = Counter(p["kind"] for p in items)
    assert kinds == {
        "budget": 34,
        "ordinance": 23,
        "other": 30,
        "personnel": 4,
        "settlement": 3,
        "petition": 2,
        "resolution": 6,
    }
    outcomes = Counter(p["outcome"] for p in items)
    assert outcomes == {"approved": 97, "rejected": 2, "pending": 3}
    mar = [p for p in items if p["session_id"] == SESSION_MAR]
    sep = [p for p in items if p["session_id"] == SESSION_SEP]
    assert len(mar) == 76
    assert len(sep) == 26


def test_proposal_numbers_cover_official_lists():
    by_session = {}
    for p in proposals():
        by_session.setdefault(p["session_id"], Counter())[
            p["proposal_number"]
        ] += 1
    expected_mar = Counter(
        {f"第{n}号議案": 1 for n in range(1, 70)}
        | {"報告第1号": 1, "発議第218号": 1, "発議第219号": 1,
           "意見書（番号の公表なし）": 3, "決議（番号の公表なし）": 1}
    )
    assert by_session[SESSION_MAR] == expected_mar
    expected_sep = Counter(
        {f"第{n}号議案": 1 for n in range(86, 102)}
        | {"認定第1号": 1, "認定第2号": 1, "認定第3号": 1,
           "議員派遣第111号": 1, "議員派遣第112号": 1, "議員派遣第113号": 1,
           "第1号請願": 1, "第2号請願": 1, "意見書（番号の公表なし）": 2}
    )
    assert by_session[SESSION_SEP] == expected_sep


def test_general_account_budget_link():
    by_number = {p["proposal_number"]: p for p in proposals()
                 if p["session_id"] == SESSION_MAR}
    budget = by_number["第1号議案"]
    assert budget["kind"] == "budget"
    assert sorted(budget["related_fiscal_record_ids"]) == sorted([
        "jp-local-420000-fiscal-2026-total-revenue",
        "jp-local-420000-fiscal-2026-total-expenditure",
        "jp-local-420000-fiscal-2026-local-tax",
    ])
    assert budget["submitted_at"] == "2026-03-11"
    assert budget["decided_at"] == "2026-03-30"
    vote = votes_by_proposal()[budget["id"]]
    assert vote["method"] == "recorded"
    assert vote["totals"] == {
        "absent": 2, "abstained": 0, "against": 4, "for": 39,
    }


def test_fy2025_settlements_pending():
    settlements = [p for p in proposals() if p["kind"] == "settlement"]
    assert len(settlements) == 3
    vbp = votes_by_proposal()
    for p in settlements:
        assert p["session_id"] == SESSION_SEP
        # Submitted as additional bills on the closing day and referred
        # to the budget-settlement committee for continued review
        # during the recess; no certification has been published.
        assert p["submitted_at"] == "2026-10-05"
        assert p["decided_at"] is None
        assert p["outcome"] == "pending"
        assert p["id"] not in vbp
    assert {p["proposal_number"] for p in settlements} == {
        "認定第1号", "認定第2号", "認定第3号",
    }


def test_no_confidence_resolution():
    resolution = next(
        p for p in proposals() if p["title"] == "長崎県議会議長不信任決議"
    )
    vote = votes_by_proposal()[resolution["id"]]
    assert vote["method"] == "standing"
    assert vote["vote_date"] == "2026-03-30"
    assert vote["totals"] == {
        "absent": 6, "abstained": 0, "against": 11, "for": 27,
    }
    positions = {mv["member_name"]: mv["position"]
                 for mv in vote["member_votes"]}
    # The chair under resolution was recused; the vice-chair presided.
    assert positions["外間雅広"] == "excused"
    assert positions["ごうまなみ"] == "excused"
    # Four members were out of the chamber (printed "-").
    assert positions["川崎祥司"] == "absent"
    assert positions["堀江ひとみ"] == "absent"


def test_rejected_petitions():
    petitions = {p["proposal_number"]: p for p in proposals()
                 if p["kind"] == "petition"}
    assert set(petitions) == {"第1号請願", "第2号請願"}
    vbp = votes_by_proposal()
    first = vbp[petitions["第1号請願"]["id"]]
    assert first["method"] == "recorded"
    assert first["totals"] == {
        "absent": 0, "abstained": 0, "against": 34, "for": 11,
    }
    second = vbp[petitions["第2号請願"]["id"]]
    assert second["totals"] == {
        "absent": 0, "abstained": 0, "against": 35, "for": 10,
    }


def test_votes_reconcile_with_member_marks():
    items = load("votes.json")
    assert len(items) == 99
    methods = Counter(v["method"] for v in items)
    assert methods == {"recorded": 16, "voice": 82, "standing": 1}
    for v in items:
        assert v["member_vote_availability"] == "published"
        # All 46 members are listed; the chair (and any recused member)
        # is registered as excused and excluded from the totals.
        assert len(v["member_votes"]) == 46
        names = [mv["member_name"] for mv in v["member_votes"]]
        assert names == MEMBERS
        tally = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        excused = 0
        for mv in v["member_votes"]:
            if mv["position"] == "excused":
                excused += 1
            else:
                tally[mv["position"]] += 1
        assert tally == v["totals"]
        assert excused >= 1
        assert v["outcome"] == votes_by_proposal()[
            v["proposal_id"]
        ]["outcome"]
    vbp = votes_by_proposal()
    voted = {p["id"] for p in proposals() if p["outcome"] != "pending"}
    assert set(vbp) == voted


def test_chair_marks_by_session():
    vbp = votes_by_proposal()
    for p in proposals():
        if p["outcome"] == "pending":
            continue
        positions = {mv["member_name"]: mv["position"]
                     for mv in vbp[p["id"]]["member_votes"]}
        if p["session_id"] == SESSION_MAR and p["title"] != "長崎県議会議長不信任決議":
            assert positions["外間雅広"] == "excused", p["proposal_number"]
        if p["session_id"] == SESSION_SEP:
            assert positions["徳永達也"] == "excused", p["proposal_number"]


def test_faction_votes_aggregate_from_member_votes():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 99 * 7
    votes = {v["id"]: v for v in load("votes.json")}
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], {})[fv["faction_name"]] = fv
    for vote_id, per_faction in by_vote.items():
        vote = votes[vote_id]
        assert set(per_faction) == set(FACTIONS)
        # Membership includes the chair (LDP, 30).
        assert sum(fv["member_count"] for fv in per_faction.values()) == 46
        assert per_faction["自由民主党"]["member_count"] == 30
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
    # In the no-confidence vote all three Komeito members were out of
    # the chamber, so the faction record is absent with zero counts.
    resolution = next(
        p for p in proposals() if p["title"] == "長崎県議会議長不信任決議"
    )
    vote_id = votes_by_proposal()[resolution["id"]]["id"]
    komei = by_vote[vote_id]["公明党"]
    assert komei["position"] == "absent"
    assert komei["for_count"] == 0 and komei["against_count"] == 0


def test_expenses_reconcile():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 56
    members = [e for e in expenses if e["recipient_type"] == "member"]
    factions = [e for e in expenses if e["recipient_type"] == "faction"]
    assert len(members) == 48
    assert len(factions) == 8
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert e["receipt_access"] == "in_person_only"
        # The official tables print granted / returned / executed with
        # executed = granted - returned; no category breakdown is
        # registered because the individual reports are published only
        # as scanned image PDFs.
        assert "breakdown" not in e
        assert e["granted_yen"] - e["returned_yen"] == e["spent_yen"]
        assert set(e["sources"]) <= source_ids()
    assert sum(e["granted_yen"] for e in members) == 137_800_000
    assert sum(e["spent_yen"] for e in members) == 108_890_867
    assert sum(e["returned_yen"] for e in members) == 28_909_133
    assert sum(e["granted_yen"] for e in factions) == 21_200_000
    assert sum(e["spent_yen"] for e in factions) == 14_838_473
    assert sum(e["returned_yen"] for e in factions) == 6_361_527
    by_name = {e["recipient_name"]: e for e in expenses}
    assert by_name["自由民主党"]["granted_yen"] == 14_280_000
    # Joined the assembly on 2026-02-12: one month of grant.
    assert by_name["下条博文"]["granted_yen"] == 260_000
    # The dissolved Kenmin Kaigi faction is registered as published.
    assert by_name["県民会議"]["granted_yen"] == 400_000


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
    assert items["political_activity_expense_reports"][
        "granularity"
    ] == "member"
    assert items["political_activity_expense_receipts"][
        "availability"
    ] == "restricted"
    assert items["inspection_trip_reports"][
        "availability"
    ] == "not_published"
    assert items["petition_results"]["availability"] == "published"


def test_evidence_packets_cover_all_records():
    assembly_packets = load("assembly_evidence_packets.json")
    assert {p["subject_id"] for p in assembly_packets} == {ASSEMBLY_ID}
    pv_packets = load("proposal_vote_evidence_packets.json")
    subjects = {p["subject_id"] for p in pv_packets}
    assert {p["id"] for p in proposals()} <= subjects
    assert {v["id"] for v in load("votes.json")} <= subjects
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
