"""Issue #1183: Akita Prefectural Assembly stage-4 completion checks.

Adds the remaining items of the September 2026 part of the 2nd regular
session (Reiwa 8) that stage 4 (Issue #1051) left unregistered: every
row of the official vote table of 2026-10-07 except the two settlement
certifications registered earlier. Issue #706 described the remainder
as 27 items; the official table enumerates 28 (20 governor bills,
5 opinion-paper drafts, 3 petitions), and the measured count governs.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "akita-prefecture" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "akita_prefecture_assembly_sources.json"
ASSEMBLY_ID = "jp-local-050008-assembly-2023"
SESSION_SEP = f"{ASSEMBLY_ID}-session-2026-09"
SESSION_OCT = f"{ASSEMBLY_ID}-session-2026-10"
CHAIR = "工藤嘉範"
OVERVIEW = "akita-pref-assembly-overview-2026"
VOTES_1007 = "akita-pref-assembly-votes-2026-1007"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def source_ids():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    return {record["id"] for record in catalog["records"]}


def september_proposals():
    return [
        p for p in load("proposals.json") if p["session_id"] == SESSION_SEP
    ]


def new_proposals():
    return [p for p in september_proposals() if p["kind"] != "settlement"]


def test_september_session_is_now_complete():
    proposals = september_proposals()
    # 30 items decided on 2026-10-07: the 2 settlement certifications
    # registered in stage 4 plus the 28 items added here.
    assert len(proposals) == 30
    numbers = {p["proposal_number"] for p in proposals}
    expected = (
        {f"議案第{i}号" for i in range(153, 173)}
        | {f"意見書案第{i}号" for i in range(7, 12)}
        | {f"請願第{i}号" for i in range(30, 33)}
        | {"認定第1号", "認定第2号"}
    )
    assert numbers == expected
    # No duplicates, and the October part still holds only 認定第3号.
    all_proposals = load("proposals.json")
    assert len(all_proposals) == 31
    assert len({p["id"] for p in all_proposals}) == 31
    assert len({p["proposal_number"] for p in all_proposals}) == 31
    october = [
        p for p in all_proposals if p["session_id"] == SESSION_OCT
    ]
    assert [p["proposal_number"] for p in october] == ["認定第3号"]
    assert all(p["decided_at"] == "2026-10-07" for p in proposals)


def test_new_proposals_breakdown():
    proposals = new_proposals()
    assert len(proposals) == 28
    kinds = {}
    for p in proposals:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    # Matches the official overview's narrative for the September part
    # (予算4・条例7・その他9) plus 5 opinion papers and 3 petitions.
    assert kinds == {
        "budget": 4,
        "ordinance": 7,
        "other": 9,
        "resolution": 5,
        "petition": 3,
    }
    submitters = {}
    for p in proposals:
        submitters[p["submitted_by"]] = submitters.get(p["submitted_by"], 0) + 1
    assert submitters == {
        "executive": 20,
        "committee": 4,
        "member": 1,
        "resident_petition": 3,
    }
    outcomes = {}
    for p in proposals:
        outcomes[p["outcome"]] = outcomes.get(p["outcome"], 0) + 1
    assert outcomes == {"approved": 25, "rejected": 3}
    by_number = {p["proposal_number"]: p for p in proposals}
    # The two surplus-disposition bills for the public-enterprise
    # accounts are "other", not settlements (Kochi precedent).
    assert by_number["議案第164号"]["kind"] == "other"
    assert by_number["議案第165号"]["kind"] == "other"
    assert by_number["議案第164号"]["title"] == (
        "令和7年度秋田県公営企業会計未処分利益剰余金の処分について"
    )
    # Opinion papers No. 7-10 sit under the committee label in the
    # official table; No. 11 is the member-submitted one, rejected.
    for i in range(7, 11):
        assert by_number[f"意見書案第{i}号"]["submitted_by"] == "committee"
    assert by_number["意見書案第11号"]["submitted_by"] == "member"
    assert by_number["意見書案第11号"]["outcome"] == "rejected"
    # Petitions: No. 31 adopted, Nos. 30 and 32 not adopted.
    assert by_number["請願第31号"]["outcome"] == "approved"
    assert by_number["請願第30号"]["outcome"] == "rejected"
    assert by_number["請願第32号"]["outcome"] == "rejected"
    assert all(p["submitted_at"] is None for p in proposals)
    assert all(
        set(p["sources"]) == {OVERVIEW, VOTES_1007} for p in proposals
    )


def test_new_votes_reconcile_with_printed_totals():
    votes = {v["proposal_id"]: v for v in load("votes.json")}
    proposals = new_proposals()
    assert all(p["id"] in votes for p in proposals)
    methods = {}
    for p in proposals:
        vote = votes[p["id"]]
        methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        assert vote["session_id"] == SESSION_SEP
        assert vote["vote_date"] == "2026-10-07"
        assert vote["outcome"] == p["outcome"]
        assert vote["member_vote_availability"] == "published"
        assert len(vote["member_votes"]) == 41
        positions = [m["position"] for m in vote["member_votes"]]
        totals = vote["totals"]
        for key in ("for", "against", "abstained", "absent"):
            assert positions.count(key) == totals[key]
        # The chair is printed as 議 and registered as excused; the
        # totals exclude him, as in the stage-4 records.
        assert positions.count("excused") == 1
        chair = next(
            m for m in vote["member_votes"] if m["position"] == "excused"
        )
        assert chair["member_name"] == CHAIR
        assert sum(totals.values()) + 1 == 41
        assert set(vote["sources"]) == {VOTES_1007, OVERVIEW}
    # Method follows the printed 表決方法 column: 簡易 -> voice,
    # 起立 -> standing (the same rule as the stage-4 records).
    assert methods == {"voice": 21, "standing": 7}
    by_number = {p["proposal_number"]: votes[p["id"]] for p in proposals}
    # Bill No. 153 (FY2026 general-account supplementary budget No. 3):
    # standing vote, 37-1, the sole dissenter is the same member as in
    # the settlement standing votes.
    v153 = by_number["議案第153号"]
    assert v153["method"] == "standing"
    assert v153["totals"] == {
        "for": 37,
        "against": 1,
        "abstained": 0,
        "absent": 2,
    }
    assert [
        m["member_name"]
        for m in v153["member_votes"]
        if m["position"] == "against"
    ] == ["加賀屋千鶴子"]
    # The rejected items: opinion paper No. 11 and petition No. 30 drew
    # the same six supporters; petition No. 32 drew four.
    assert by_number["意見書案第11号"]["totals"]["for"] == 6
    assert by_number["意見書案第11号"]["totals"]["against"] == 32
    assert by_number["請願第30号"]["totals"]["for"] == 6
    assert by_number["請願第30号"]["totals"]["against"] == 32
    assert by_number["請願第32号"]["totals"]["for"] == 4
    assert by_number["請願第32号"]["totals"]["against"] == 34


def test_existing_settlement_records_are_untouched():
    proposals = {p["proposal_number"]: p for p in load("proposals.json")}
    for number in ("認定第1号", "認定第2号", "認定第3号"):
        assert proposals[number]["kind"] == "settlement"
        assert proposals[number]["outcome"] == "approved"
    votes = {v["proposal_id"]: v for v in load("votes.json")}
    sep1 = votes[f"{ASSEMBLY_ID}-proposal-2026-09-001"]
    assert sep1["method"] == "standing"
    assert sep1["totals"] == {
        "for": 37,
        "against": 1,
        "abstained": 0,
        "absent": 2,
    }
    sep2 = votes[f"{ASSEMBLY_ID}-proposal-2026-09-002"]
    assert sep2["method"] == "voice"
    assert sep2["totals"] == {
        "for": 38,
        "against": 0,
        "abstained": 0,
        "absent": 2,
    }


def test_evidence_packets_cover_the_new_proposals():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 31
    assert {p["subject_id"] for p in packets} == {
        p["id"] for p in load("proposals.json")
    }
    new_ids = {p["id"] for p in new_proposals()}
    for packet in packets:
        if packet["subject_id"] not in new_ids:
            continue
        assert {c["field"] for c in packet["claims"]} == {
            "title_and_result",
            "vote_record",
        }
        vote_claim = next(
            c for c in packet["claims"] if c["field"] == "vote_record"
        )
        # The minutes cross-check stays tracked in Issue #706.
        assert "#706" in vote_claim["statement"]
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= source_ids()


def test_no_faction_votes_are_registered():
    # Faction-level tallies are not published for Akita; nothing is
    # aggregated (the stage-4 policy is unchanged).
    assert load("faction_votes.json") == []
