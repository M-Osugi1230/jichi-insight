"""Issue #1347: Oita Prefectural Assembly stage-4 registration checks."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "oita-prefecture" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "oita_prefecture_assembly_sources.json"
ASSEMBLY_ID = "jp-local-440001-assembly-2023"
SESSION_FEB = "jp-local-440001-assembly-2023-session-2026-02"
SESSION_SEP = "jp-local-440001-assembly-2023-session-2026-09"
# Current composition (seat 17 vacant since 2026-04-07).
FACTIONS_NOW = {
    "自由民主党": 23,
    "県民クラブ": 11,
    "公明党": 3,
    "日本共産党": 2,
    "志士の会": 1,
    "無所属の会": 1,
    "日本維新の会": 1,
}
# Composition while all 43 seats were filled (session 1).
FACTIONS_FEB = {**FACTIONS_NOW, "自由民主党": 24}
CHAIR = "嶋幸一"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def proposals():
    return load("proposals.json")


def votes_by_proposal():
    out = {}
    for v in load("votes.json"):
        out.setdefault(v["proposal_id"], []).append(v)
    return out


def test_catalog_is_oita_prefecture_only():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = catalog["records"]
    assert len(records) == 29
    assert {r["municipality_key"] for r in records} == {"oita-prefecture"}
    assert len(source_ids()) == 29


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    assert record["id"] == ASSEMBLY_ID
    assert record["municipality_id"] == "jp-local-440001"
    assert record["name"] == "大分県議会"
    assert record["seat_count"] == 43
    assert record["term_start"] == "2023-04-30"
    assert record["term_end"] == "2027-04-29"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == FACTIONS_NOW
    # Seat 17 is vacant, so the registered composition sums to the
    # current membership (42), not the statutory seat count (43).
    assert sum(factions.values()) == 42
    assert len(record["committees"]) == 9
    assert "決算特別委員会" in record["committees"]
    assert "予算特別委員会" in record["committees"]
    assert set(record["sources"]) <= source_ids()


def test_sessions():
    sessions = {s["id"]: s for s in load("sessions.json")}
    assert len(sessions) == 2
    feb = sessions[SESSION_FEB]
    assert feb["name"] == "令和8年第1回定例会"
    assert feb["start_date"] == "2026-02-24"
    assert feb["end_date"] == "2026-03-26"
    sep = sessions[SESSION_SEP]
    assert sep["name"] == "令和8年第3回定例会"
    assert sep["start_date"] == "2026-09-03"
    assert sep["end_date"] == "2026-09-24"


def test_proposal_counts():
    items = proposals()
    assert len(items) == 102
    kinds = {}
    for p in items:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    assert kinds == {
        "budget": 28,
        "ordinance": 32,
        "other": 16,
        "settlement": 13,
        "resolution": 7,
        "petition": 3,
        "personnel": 3,
    }
    outcomes = {}
    for p in items:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 87, "rejected": 2, "pending": 13}
    feb = [p for p in items if p["session_id"] == SESSION_FEB]
    sep = [p for p in items if p["session_id"] == SESSION_SEP]
    assert len(feb) == 67
    assert len(sep) == 35


def test_proposal_numbers_cover_official_lists():
    by_session = {}
    for p in proposals():
        by_session.setdefault(p["session_id"], set()).add(
            p["proposal_number"]
        )
    expected_feb = (
        {f"第{n}号議案" for n in range(1, 64)}
        | {"第1号報告", "議員提出第1号議案", "委員会提出第1号議案",
           "継続請願15"}
    )
    assert by_session[SESSION_FEB] == expected_feb
    expected_sep = (
        {f"第{n}号議案" for n in range(80, 107)}
        | {f"議員提出第{n}号議案" for n in range(11, 16)}
        | {"委員会提出第2号議案", "請願16", "請願17"}
    )
    assert by_session[SESSION_SEP] == expected_sep


def test_general_account_budget_link():
    by_number = {p["proposal_number"]: p for p in proposals()}
    budget = by_number["第1号議案"]
    assert budget["kind"] == "budget"
    assert budget["title"] == "令和8年度大分県一般会計予算"
    assert sorted(budget["related_fiscal_record_ids"]) == sorted([
        "jp-local-440001-fiscal-2026-total-revenue",
        "jp-local-440001-fiscal-2026-total-expenditure",
        "jp-local-440001-fiscal-2026-local-tax",
    ])
    assert budget["submitted_at"] == "2026-02-24"
    assert budget["decided_at"] == "2026-03-26"
    vote = votes_by_proposal()[budget["id"]][0]
    assert vote["method"] == "standing"
    assert vote["totals"] == {
        "absent": 1, "abstained": 0, "against": 2, "for": 39,
    }


def test_fy2025_settlements_are_pending():
    pending = [p for p in proposals() if p["outcome"] == "pending"]
    assert len(pending) == 13
    assert {p["proposal_number"] for p in pending} == {
        f"第{n}号議案" for n in range(92, 105)
    }
    vbp = votes_by_proposal()
    for p in pending:
        # Referred to the settlement special committee for continuing
        # review; no plenary vote was taken, so no vote is registered
        # and nothing is recorded as certified.
        assert p["kind"] == "settlement"
        assert p["session_id"] == SESSION_SEP
        assert p["submitted_at"] == "2026-09-03"
        assert p["decided_at"] is None
        assert p["id"] not in vbp


def test_bill63_has_two_votes_with_item_scope():
    by_number = {p["proposal_number"]: p for p in proposals()}
    bill63 = by_number["第63号議案"]
    assert bill63["kind"] == "personnel"
    votes = votes_by_proposal()[bill63["id"]]
    assert len(votes) == 2
    assert {v["item_scope"] for v in votes} == {
        "監査委員の選任（阿部長夫氏）",
        "監査委員の選任（大友栄二氏）",
    }
    for v in votes:
        assert v["method"] == "unanimous"
        assert v["totals"] == {
            "absent": 1, "abstained": 0, "against": 0, "for": 40,
        }
        positions = {mv["member_name"]: mv["position"]
                     for mv in v["member_votes"]}
        # The appointee is recused (excused) for their own vote.
        appointee = v["item_scope"].split("（")[1].rstrip("氏）")
        assert positions[appointee] == "excused"


def test_petitions():
    by_number = {p["proposal_number"]: p for p in proposals()}
    vbp = votes_by_proposal()
    p15 = by_number["継続請願15"]
    assert p15["kind"] == "petition"
    assert p15["outcome"] == "rejected"
    assert vbp[p15["id"]][0]["method"] == "standing"
    assert vbp[p15["id"]][0]["totals"] == {
        "absent": 1, "abstained": 0, "against": 39, "for": 2,
    }
    p16 = by_number["請願16"]
    assert p16["outcome"] == "approved"
    assert vbp[p16["id"]][0]["totals"]["for"] == 40
    p17 = by_number["請願17"]
    assert p17["outcome"] == "rejected"
    assert vbp[p17["id"]][0]["method"] == "standing"
    assert vbp[p17["id"]][0]["totals"] == {
        "absent": 1, "abstained": 0, "against": 26, "for": 14,
    }


def test_votes_reconcile_with_member_marks():
    items = load("votes.json")
    assert len(items) == 90
    methods = {}
    for v in items:
        methods[v["method"]] = methods.get(v["method"], 0) + 1
        assert v["member_vote_availability"] == "published"
        # The official table prints every member including the chair
        # (marked 議, registered as excused) and absent members.
        expected_members = 43 if v["vote_date"] < "2026-09-01" else 42
        assert len(v["member_votes"]) == expected_members
        positions = {mv["member_name"]: mv["position"]
                     for mv in v["member_votes"]}
        assert positions[CHAIR] == "excused"
        tally = {"for": 0, "against": 0, "abstained": 0, "absent": 0}
        for mv in v["member_votes"]:
            if mv["position"] in tally:
                tally[mv["position"]] += 1
        assert tally == v["totals"]
        # Minutes collation: standing votes are exactly the items
        # with recorded opposition (petitions aside, whose question
        # is adoption).
        prop = next(p for p in proposals() if p["id"] == v["proposal_id"])
        assert v["outcome"] == prop["outcome"]
        if prop["kind"] != "petition" and v["item_scope"] is None:
            assert (v["method"] == "standing") == (
                v["totals"]["against"] > 0
            )
    # 23 standing votes (incl. two petitions), 67 unanimous.
    assert methods == {"standing": 23, "unanimous": 67}
    vbp = votes_by_proposal()
    decided = {p["id"] for p in proposals()
               if p["outcome"] != "pending"}
    assert set(vbp) == decided


def test_faction_votes_aggregate_from_member_votes():
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 90 * 7
    votes = {v["id"]: v for v in load("votes.json")}
    by_vote = {}
    for fv in faction_votes:
        by_vote.setdefault(fv["vote_id"], {})[fv["faction_name"]] = fv
    for vote_id, per_faction in by_vote.items():
        vote = votes[vote_id]
        expected = (FACTIONS_FEB if vote["vote_date"] < "2026-09-01"
                    else FACTIONS_NOW)
        assert set(per_faction) == set(expected)
        # Membership includes the chair (LDP).
        assert {f: fv["member_count"] for f, fv in per_faction.items()} \
            == expected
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
            assert fv["member_count"] >= (
                fv["for_count"] + fv["against_count"]
            )


def test_expenses_reconcile():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 7
    # Oita delivers the grant to factions (JPY 300,000 per month per
    # member) and publishes one report per faction.
    assert {e["recipient_type"] for e in expenses} == {"faction"}
    assert {e["recipient_name"] for e in expenses} == {
        "自由民主党", "県民クラブ", "公明党", "日本共産党",
        "志士の会", "無所属の会", "日本維新の会",
    }
    interest = {
        "自由民主党": 15273, "県民クラブ": 1944, "公明党": 3662,
        "日本共産党": 706, "志士の会": 2661, "無所属の会": 3250,
        "日本維新の会": 765,
    }
    for e in expenses:
        assert e["fiscal_year"] == 2025
        assert e["report_status"] == "published"
        assert e["receipt_access"] == "online"
        assert len(e["breakdown"]) == 10
        assert (
            sum(b["amount_yen"] for b in e["breakdown"]) == e["spent_yen"]
        )
        # The printed residual equals grant + interest - spending.
        assert (
            e["granted_yen"] + interest[e["recipient_name"]]
            - e["spent_yen"] == e["returned_yen"]
        )
        assert set(e["sources"]) <= source_ids()
    # 43 members x JPY 300,000 x 12 months.
    assert sum(e["granted_yen"] for e in expenses) == 154_800_000
    assert sum(e["spent_yen"] for e in expenses) == 137_626_005
    assert sum(e["returned_yen"] for e in expenses) == 17_202_256
    by_name = {e["recipient_name"]: e for e in expenses}
    assert by_name["自由民主党"]["granted_yen"] == 86_400_000
    assert by_name["日本共産党"]["granted_yen"] == 7_200_000


def test_inspection_trips():
    trips = load("inspection_trips.json")
    assert len(trips) == 3
    by_id = {t["id"]: t for t in trips}
    france = by_id[
        "jp-local-440001-assembly-2023-inspection-fy2026-overseas-france"
    ]
    assert france["trip_type"] == "overseas"
    assert france["start_date"] == "2026-04-13"
    assert france["end_date"] == "2026-04-18"
    assert france["participant_count"] == 8
    assert france["report_status"] == "published"
    assert france["cost_status"] == "not_published"
    assert france["total_cost_yen"] is None
    swiss = by_id[
        "jp-local-440001-assembly-2023-inspection-fy2026-overseas-switzerland"
    ]
    assert swiss["participant_count"] == 7
    germany = by_id[
        "jp-local-440001-assembly-2023-inspection-fy2026-overseas-germany"
    ]
    assert germany["start_date"] == "2026-06-29"
    assert germany["participant_count"] == 7
    for t in trips:
        assert len(t["participants"]) == t["participant_count"]
        assert set(t["sources"]) <= source_ids()


def test_disclosure_profile():
    profiles = load("disclosure_profiles.json")
    assert len(profiles) == 1
    items = {i["item"]: i for i in profiles[0]["items"]}
    assert len(items) == 12
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["political_activity_expense_reports"][
        "granularity"
    ] == "faction"
    assert items["political_activity_expense_receipts"][
        "availability"
    ] == "published"
    assert items["inspection_trip_reports"][
        "availability"
    ] == "published"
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
    trip_packets = load("inspection_evidence_packets.json")
    assert {p["subject_id"] for p in trip_packets} == {
        t["id"] for t in load("inspection_trips.json")
    }
    for packet in (assembly_packets + pv_packets + expense_packets
                   + trip_packets):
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
        "inspection_trips.json",
    ):
        for record in load(name):
            assert set(record["sources"]) <= ids, (name, record["id"])
