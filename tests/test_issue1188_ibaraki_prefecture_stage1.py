"""Issue #1188: Ibaraki cluster stage 1 (Ibaraki Prefecture).

Registers Ibaraki Prefecture's FY2026 general-account initial
budget (total and prefectural tax read directly from Bill No. 1
of the first regular session of 2026, Article 1 and the first
table; the assembly's official voting-attitude document records
the bill as passed — "可決" — on 2026-03-24, and the published
wording is recorded as-is rather than upgraded to "passed as
proposed") and Governor Oikawa Kazuhiko's current term
(2025-09-26 to 2029-09-25; 447,833 votes in the 2025-09-07
election, the three candidates summing to the valid-vote total
768,634).

The official election bulletin survives on the prefectural
election commission's current official candidate page and is
registered as a source; its SHA-256 digest is not yet recorded
because the file is large, and digest capture is left to
stage 3. The term end is stated directly in the federation of
prefectural election commissions' governor list; the term start
is a construction from the previous term's expiry and stays an
open question. The FY2022-FY2024 settlements were registered
afterwards in the stage-1 extension (see
test_issue1188_ibaraki_prefecture_stage1_settlements.py); the
plan review is stage 2.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "ibaraki-prefecture"
MID = "jp-local-080004"
TERM_ID = "jp-local-080004-executive-2025-09-26"
BULLETIN = "ibaraki-pref-governor-election-2025-bulletin"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_municipality_identity() -> None:
    municipality = load_json(PKG / "municipality.json")
    assert municipality["id"] == MID
    assert municipality["official_code"] == "080004"
    assert municipality["name_ja"] == "茨城県"
    assert municipality["municipality_type"] == "prefecture"
    assert municipality["data_status"] == "reviewed"
    assert municipality["fiscal_years"] == [2022, 2023, 2024, 2026]
    assert municipality["last_verified_at"] == "2026-12-01"


def test_fy2026_initial_budget_records() -> None:
    records = load_json(PKG / "fiscal_records.json")
    assert len(records) == 3
    by_metric = {r["metric"]: r for r in records}
    assert by_metric["total_revenue"]["amount_yen"] == 1_359_923_773_000
    assert by_metric["total_expenditure"]["amount_yen"] == 1_359_923_773_000
    assert by_metric["local_tax"]["amount_yen"] == 447_054_900_000
    for record in records:
        assert record["municipality_id"] == MID
        assert record["stage"] == "initial_budget"
        assert record["account_type"] == "general"
        assert record["period_start"] == "2026-04-01"
        assert record["period_end"] == "2027-03-31"
    # The values are read from the bill itself (Article 1 and
    # the first table), at thousand-yen precision.
    assert "第1号議案" in by_metric["total_revenue"]["note"]
    assert "第1表" in by_metric["local_tax"]["note"]
    # The assembly's published wording is "可決" (2026-03-24);
    # it is recorded as-is and not upgraded to 原案可決.
    assert "「可決」" in by_metric["total_revenue"]["note"]
    assert "原案可決" not in by_metric["total_revenue"]["note"].replace(
        "「原案可決」とは公表されていない", ""
    )
    packets = load_json(PKG / "evidence_packets.json")
    assert len(packets) == 3
    assert {p["subject_id"] for p in packets} == {r["id"] for r in records}


def test_governor_term_registration() -> None:
    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    term = next(t for t in terms if t["municipality_id"] == MID)
    assert term["id"] == TERM_ID
    assert term["office"] == "governor"
    assert term["person_name"] == "大井川 和彦"
    assert term["term_start"] == "2025-09-26"
    assert term["term_end"] == "2029-09-25"
    assert term["election_date"] == "2025-09-07"
    assert term["status"] == "current"
    # The 2025 bulletin survives on the election commission's
    # official candidate page and is connected to this term.
    assert term["manifesto_source_ids"] == [BULLETIN]
    assert len(term["sources"]) == 4

    packets = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    packet = next(p for p in packets if p["subject_id"] == term["id"])
    election_claim = next(c for c in packet["claims"] if c["field"] == "election_date")
    # The vote count is printed in the prefectural election
    # commission's official final vote-count report, and the
    # candidates sum to the valid-vote total.
    assert "447,833票" in election_claim["statement"]
    assert "768,634票" in election_claim["statement"]
    term_end_claims = [c for c in packet["claims"] if c["field"] == "term_end"]
    assert len(term_end_claims) == 1
    assert "2029年9月25日" in term_end_claims[0]["statement"]
    # The start date is a construction from the previous term's
    # expiry; the open questions record that no official
    # document printing the start day itself has been located
    # and that the bulletin's digest is still to be captured.
    assert packet["open_questions"]


def test_manifesto_source_search_registration() -> None:
    searches = load_json(
        ROOT / "data" / "entities" / "executives" / "manifesto_source_searches.json"
    )
    search = next(
        s for s in searches if s["id"] == "manifesto-source-search-ibaraki-pref-2025"
    )
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False

    catalog = load_json(ROOT / "data" / "catalog" / "executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN)
    # The bulletin PDF is large and its SHA-256 was not
    # recorded at stage 1; stage 3 (Issue #1188) captured it
    # (7,411,594 bytes; stage-0 open question OQ-3).
    assert "2cc1b552bbeab6a5afebffdd5f0cde4e9b8e3ae236637937c8cd2f18d9909e2e" in record["notes"]


def test_finance_source_catalog_shape() -> None:
    catalog = load_json(ROOT / "data" / "catalog" / "ibaraki_prefecture_finance_sources.json")
    assert catalog["scope"] == "cluster25-ibaraki-deep-dive"
    assert len(catalog["records"]) == 11
    assert all(r["municipality_key"] == "ibaraki-prefecture" for r in catalog["records"])
    assert all(r["review_status"] == "reviewed" for r in catalog["records"])
