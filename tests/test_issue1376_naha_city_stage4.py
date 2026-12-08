"""Issue #1376: Naha City assembly (cluster 36 stage 4) checks.

Pins the counts and cross-checks for the Naha City Council data taken
from the Reiwa 8 February regular session (令和8年2月那覇市議会定例会,
2026-02-09 to 2026-03-17) and the Reiwa 8 September regular session
(令和8年9月那覇市議会定例会, 2026-09-01 to 2026-10-06).  The city
publishes a per-member vote table (議案（全会一致を除く）に対する議員の
賛否一覧) for every non-unanimous item: 10 items in these two sessions
(4 in February, 6 in September).  For each of them the extracted member
votes reproduce the printed for/against counts exactly and the totals
are recorded; the vote method could not be cross-checked against the
minutes (the minutes search system is a JavaScript viewer whose text
could not be retrieved), so those 10 votes are method=unknown (tracked
in #706; Ehime Prefecture and Miyazaki City precedents).  The
remaining 110 decided items are unanimous (absent from the table,
whose scope excludes unanimous items, with no 賛成多数 note in the
results) and are registered with method=unanimous and no totals,
because per-item attendance is not published.  The FY2025 settlements
(認定第1号-第8号 plus water and sewerage bills No. 83-84) were all
certified on 2026-10-06.  Political activity expenses are granted to
factions or individual members at 90,000 yen per member per month;
the FY2025 summary table lists 45 units (1 faction and 44 members,
including 9 who retired in August 2025).  Every unit's breakdown sums
to its printed total expenditure; where spending exceeded the grant
the excess is the member's own burden and the printed remainder
equals granted minus min(spent, granted).  Inspection reports are
published (7 trips) but never state costs, so cost_status is
not_published.
"""

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "naha-city" / "assembly"
CATALOG = ROOT / "data" / "catalog" / "naha_city_assembly_sources.json"
ASM = "jp-local-472018-assembly-2025"
FEB_FACTIONS = {
    "なは自民・無所属の会": 9, "公明党": 7, "立憲民主・ニライ": 5,
    "日本共産党": 5, "れいわ那覇ぬちぐくる": 3, "無所属クラブ": 2,
    "みんなの協働！": 2, "うない・にぬふぁ": 2, "無所属": 5,
}
SEP_FACTIONS = {
    "なは自民・無所属の会": 9, "公明党": 7, "立憲民主・社大・ニライ": 6,
    "日本共産党": 5, "那覇ぬちぐくる": 3, "無所属クラブ": 2,
    "みんなの協働！": 2, "うない・にぬふぁ": 2, "無所属": 4,
}
# (session, proposal_number) -> (printed for, printed against)
SPLIT = {
    ("2026-02", "議案第7号"): (31, 7),
    ("2026-02", "議案第22号組み替え動議"): (14, 24),
    ("2026-02", "議案第22号"): (30, 8),
    ("2026-02", "決議案第3号"): (22, 14),
    ("2026-09", "意見書案第4号"): (27, 1),
    ("2026-09", "意見書案第6号"): (18, 1),
    ("2026-09", "意見書案第8号"): (37, 1),
    ("2026-09", "決議案第6号"): (27, 1),
    ("2026-09", "決議案第8号"): (18, 1),
    ("2026-09", "認定第1号"): (33, 5),
}
EXPENSE_CATEGORIES = {
    "調査研究費", "研修費", "広報費", "広聴費", "要請・陳情活動費",
    "会議費", "資料作成費", "資料購入費", "人件費", "事務所費",
}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_schema(name):
    return json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))


def catalog_ids():
    ids = set()
    for path in (ROOT / "data" / "catalog").glob("*.json"):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for record in doc.get("records", []):
            if isinstance(record, dict) and record.get("id"):
                ids.add(record["id"])
    return ids


def session_key(proposal):
    return proposal["session_id"].rsplit("-session-", 1)[1]


def test_catalog_is_valid_and_unique():
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    jsonschema.validate(catalog, load_schema("source_catalog.schema.json"))
    assert catalog["version"] == "0.1.0"
    assert len(catalog["records"]) == 30
    ids = [r["id"] for r in catalog["records"]]
    assert len(ids) == len(set(ids))
    assert all(r["municipality_key"] == "naha-city"
               for r in catalog["records"])


def test_assembly_record():
    records = load("assembly_records.json")
    assert len(records) == 1
    record = records[0]
    jsonschema.validate(record, load_schema("assembly.schema.json"))
    assert record["id"] == ASM
    assert record["seat_count"] == 40
    assert record["term_start"] == "2025-08-04"
    assert record["term_end"] == "2029-08-03"
    factions = {f["name"]: f["member_count"] for f in record["factions"]}
    assert factions == {name: size for name, size in SEP_FACTIONS.items()}
    assert sum(factions.values()) == 40
    assert set(record["sources"]) <= catalog_ids()


def test_sessions():
    sessions = load("sessions.json")
    assert len(sessions) == 2
    by_id = {}
    for session in sessions:
        jsonschema.validate(session, load_schema("session.schema.json"))
        assert session["assembly_id"] == ASM
        by_id[session["id"]] = session
    feb = by_id[f"{ASM}-session-2026-02"]
    assert (feb["start_date"], feb["end_date"]) == ("2026-02-09", "2026-03-17")
    assert feb["name"] == "令和8年2月那覇市議会定例会"
    assert feb["session_type"] == "regular"
    sep = by_id[f"{ASM}-session-2026-09"]
    assert (sep["start_date"], sep["end_date"]) == ("2026-09-01", "2026-10-06")
    assert sep["name"] == "令和8年9月那覇市議会定例会"
    assert sep["session_type"] == "regular"


def test_proposals():
    proposals = load("proposals.json")
    assert len(proposals) == 156
    ids = catalog_ids()
    for proposal in proposals:
        jsonschema.validate(proposal, load_schema("proposal.schema.json"))
        assert proposal["assembly_id"] == ASM
        assert set(proposal["sources"]) <= ids
    per_session = Counter(session_key(p) for p in proposals)
    assert per_session == {"2026-02": 79, "2026-09": 77}
    outcomes = Counter(p["outcome"] for p in proposals)
    assert outcomes == {"approved": 117, "rejected": 3, "pending": 15,
                        "not_assessable": 21}
    kinds = Counter(p["kind"] for p in proposals)
    assert kinds == {"budget": 27, "ordinance": 19, "settlement": 10,
                     "resolution": 18, "personnel": 14, "petition": 24,
                     "amendment": 1, "other": 43}
    by_number = {(session_key(p), p["proposal_number"]): p
                 for p in proposals}
    # FY2025 settlements: all certified on 2026-10-06, none pending.
    settlements = [p for p in proposals if p["kind"] == "settlement"]
    assert len(settlements) == 10
    assert {p["proposal_number"] for p in settlements} == (
        {f"認定第{n}号" for n in range(1, 9)} | {"議案第83号", "議案第84号"})
    for p in settlements:
        assert p["outcome"] == "approved"
        assert p["decided_at"] == "2026-10-06"
    # FY2026 initial budget: bill No. 22, linked to the stage-1 fiscal
    # records; its reorganization motion was rejected 14-24.
    budget = by_number[("2026-02", "議案第22号")]
    assert budget["kind"] == "budget" and budget["outcome"] == "approved"
    assert budget["title"] == "令和8年度那覇市一般会計予算"
    assert budget["decided_at"] == "2026-03-17"
    assert budget["related_fiscal_record_ids"] == [
        "jp-local-472018-fiscal-2026-total-expenditure",
        "jp-local-472018-fiscal-2026-local-tax"]
    motion = by_number[("2026-02", "議案第22号組み替え動議")]
    assert motion["kind"] == "amendment"
    assert motion["outcome"] == "rejected"
    assert motion["parent_proposal_id"] == budget["id"]
    # Reports: not_assessable, no vote (checked in test_votes).
    reports = [p for p in proposals if p["outcome"] == "not_assessable"]
    assert len(reports) == 21
    assert all(p["kind"] == "other" for p in reports)
    # Petitions: 24 registered; 15 stay under continuing review.
    petitions = [p for p in proposals if p["kind"] == "petition"]
    assert len(petitions) == 24
    pending = [p for p in petitions if p["outcome"] == "pending"]
    assert len(pending) == 15
    assert all(p["decided_at"] is None for p in pending)
    decided = Counter(p["outcome"] for p in petitions
                      if p["outcome"] != "pending")
    assert decided == {"approved": 7, "rejected": 2}
    # Petition numbers 67 and 69 never appear in the official records.
    numbers = {p["proposal_number"] for p in proposals}
    assert "陳情第67号" not in numbers and "陳情第69号" not in numbers


def test_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = load("votes.json")
    assert len(votes) == 120
    decided = {pid for pid, p in proposals.items()
               if p["outcome"] not in ("not_assessable", "pending")}
    assert {v["proposal_id"] for v in votes} == decided
    published = 0
    for vote in votes:
        jsonschema.validate(vote, load_schema("vote.schema.json"))
        proposal = proposals[vote["proposal_id"]]
        assert vote["outcome"] == proposal["outcome"]
        assert vote["vote_date"] == proposal["decided_at"]
        key = (session_key(proposal), proposal["proposal_number"])
        if key in SPLIT:
            published += 1
            exp_for, exp_against = SPLIT[key]
            assert vote["method"] == "unknown"
            assert vote["member_vote_availability"] == "published"
            assert len(vote["member_votes"]) == 40
            counted = Counter(m["position"] for m in vote["member_votes"])
            # The extracted member votes reproduce the printed counts.
            assert counted["for"] == exp_for
            assert counted["against"] == exp_against
            assert vote["totals"]["for"] == exp_for
            assert vote["totals"]["against"] == exp_against
            assert vote["totals"]["absent"] == counted["absent"]
            assert vote["totals"]["abstained"] == 0
        else:
            # Unanimous: absent from the published table (which excludes
            # unanimous items); member votes are not reconstructed and
            # totals stay null because attendance is not published.
            assert vote["method"] == "unanimous"
            assert vote["member_vote_availability"] == "not_published"
            assert vote["member_votes"] == []
            assert vote["totals"] is None
    assert published == 10


def test_faction_votes():
    proposals = {p["id"]: p for p in load("proposals.json")}
    votes = {v["id"]: v for v in load("votes.json")}
    faction_votes = load("faction_votes.json")
    assert len(faction_votes) == 90
    ids = catalog_ids()
    by_vote = {}
    for fv in faction_votes:
        jsonschema.validate(fv, load_schema("faction_vote.schema.json"))
        assert set(fv["sources"]) <= ids
        by_vote.setdefault(fv["vote_id"], []).append(fv)
    assert len(by_vote) == 10
    for vote_id, records in by_vote.items():
        vote = votes[vote_id]
        proposal = proposals[vote["proposal_id"]]
        table = FEB_FACTIONS if session_key(proposal) == "2026-02" \
            else SEP_FACTIONS
        assert {r["faction_name"] for r in records} == set(table)
        member_positions = {m["member_name"]: m["position"]
                            for m in vote["member_votes"]}
        for record in records:
            assert record["member_count"] == table[record["faction_name"]]
            # Faction counts aggregate the published member votes.
            assert record["for_count"] + record["against_count"] <= \
                record["member_count"]
            total_for = sum(r["for_count"] for r in records)
            total_against = sum(r["against_count"] for r in records)
            assert total_for == vote["totals"]["for"]
            assert total_against == vote["totals"]["against"]
        # A faction with no for/against votes is recorded as abstained.
        for record in records:
            if record["for_count"] == 0 and record["against_count"] == 0:
                assert record["position"] == "abstained"
            elif record["for_count"] > 0 and record["against_count"] > 0:
                assert record["position"] == "split"
            elif record["for_count"] > 0:
                assert record["position"] == "for"
            else:
                assert record["position"] == "against"
        assert member_positions  # sanity: member votes exist


def test_expenses():
    expenses = load("political_activity_expenses.json")
    assert len(expenses) == 45
    for record in expenses:
        jsonschema.validate(
            record, load_schema("political_activity_expense.schema.json"))
        assert record["fiscal_year"] == 2025
        assert record["report_status"] == "published"
        assert record["receipt_access"] == "online"
        assert {b["category"] for b in record["breakdown"]} == \
            EXPENSE_CATEGORIES
        # The breakdown sums to the printed total expenditure.
        assert sum(b["amount_yen"] for b in record["breakdown"]) == \
            record["spent_yen"]
        # The printed remainder is granted minus the charged amount
        # (spending above the grant is the member's own burden).
        assert record["returned_yen"] == \
            record["granted_yen"] - min(record["spent_yen"],
                                         record["granted_yen"])
    assert sum(r["granted_yen"] for r in expenses) == 42840000
    assert sum(r["spent_yen"] for r in expenses) == 36059035
    assert sum(r["returned_yen"] for r in expenses) == 8238962
    by_name = {r["recipient_name"]: r for r in expenses}
    faction = by_name["日本共産党"]
    assert faction["recipient_type"] == "faction"
    # 6 members for Apr-Jul 2025, 5 members for Aug 2025-Mar 2026.
    assert faction["granted_yen"] == 90000 * (6 * 4 + 5 * 8)
    members = [r for r in expenses if r["recipient_type"] == "member"]
    assert len(members) == 44
    grants = Counter(r["granted_yen"] for r in members)
    assert grants == {1080000: 24, 720000: 11, 360000: 9}


def test_inspection_trips():
    trips = load("inspection_trips.json")
    assert len(trips) == 7
    for trip in trips:
        jsonschema.validate(trip, load_schema("inspection_trip.schema.json"))
        assert trip["assembly_id"] == ASM
        assert trip["report_status"] == "published"
        # Costs are never stated in the published reports.
        assert trip["cost_status"] == "not_published"
        assert trip["total_cost_yen"] is None
        assert trip["cost_per_person_yen"] is None
        assert trip["participant_count"] == len(trip["participants"])
    overseas = [t for t in trips if t["trip_type"] == "overseas"]
    assert len(overseas) == 1
    assert overseas[0]["destinations"] == ["台湾花蓮市", "台湾台北市"]


def test_packets_and_profile():
    packets = load("proposal_vote_evidence_packets.json")
    assert len(packets) == 156
    proposals = {p["id"] for p in load("proposals.json")}
    for packet in packets:
        jsonschema.validate(packet, load_schema("evidence_packet.schema.json"))
        assert packet["subject_id"] in proposals
    assembly_packets = load("assembly_evidence_packets.json")
    assert len(assembly_packets) == 1
    fields = {c["field"] for c in assembly_packets[0]["claims"]}
    assert "election_bulletin_ordinance" in fields
    assert "settlement_fy2025" in fields
    assert len(load("expense_evidence_packets.json")) == 1
    assert len(load("inspection_evidence_packets.json")) == 1
    profile = load("disclosure_profiles.json")
    assert len(profile) == 1
    jsonschema.validate(profile[0], load_schema("disclosure_profile.schema.json"))
    items = {i["item"]: i for i in profile[0]["items"]}
    assert items["member_votes"]["availability"] == "published"
    assert items["member_votes"]["granularity"] == "member"
    assert items["faction_votes"]["availability"] == "published"
    assert items["faction_votes"]["granularity"] == "faction"
    assert "90件" in items["faction_votes"]["note"]
    assert items["political_activity_expense_reports"]["availability"] == \
        "published"
    assert "月額90,000円" in \
        items["political_activity_expense_reports"]["note"]
    assert "45単位" in \
        items["political_activity_expense_reports"]["note"]
    assert items["inspection_trip_reports"]["availability"] == "published"
