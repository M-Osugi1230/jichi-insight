"""Issue #1127: Kagawa governor election bulletin, stage-3 full search.

Stage 1 registered the 2026 Kagawa gubernatorial election bulletin
as no_stable_primary_source_found: it could not be located on the
prefectural election commission's current official pages, and no
archived copy or digest-verifiable reproduction could be identified.
Stage 3 (2026-11-29) exhausted the remaining routes and closes the
record on the same status. The commission's official site does exist
(pref.kagawa.lg.jp/senkyoi/ — stage 1's statement that no dedicated
section could be confirmed is corrected), but its 2026 governor
election directory (chiji2026) holds only three briefing/enlightenment
pages and no candidate-information or bulletin page. A full Wayback
Machine CDX enumeration of that directory and of the whole /senkyoi/
tree (June–November 2026) shows captures of those three pages only,
all from before the election period, so verification route (2) of
docs/VERIFICATION_CRITERIA.md fails. The MIC results compilation is
published but records results, not the bulletin. NDL Search holds
bibliographic records for the commission's "Kagawa Prefecture
Governor Election Record" series, which records results and does not
reproduce the bulletin; the 2026 edition's details could not be
confirmed because the NDL Search API rate-limited the check, and the
Kagawa Prefectural Library OPAC requires an interactive session, so
holdings could not be verified through text routes. No copy of the
bulletin could be identified on Seijiyama or on go2senkyo either, so
route (3) — a digest-verifiable copy — cannot be satisfied. The NDL
WARP search interface returned 403 and its captures could not be
enumerated; that gap is recorded in the packet's open questions.
The search record therefore closes as no_stable_primary_source_found
with nonexistence_claim false, and no promise records are created.
Checking a paper copy held by the commission or a library remains
an offline route outside this search's scope.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-370002"
TERM_ID = "jp-local-370002-executive-2026-09-05"
SEARCH_ID = "manifesto-source-search-kagawa-pref-2026"
PACKET_ID = "evidence-manifesto-source-search-kagawa-pref-2026"

CHECKED_SOURCE_IDS = [
    "kagawa-pref-governor-term-list",
    "kagawa-pref-governor",
    "kagawa-pref-governor-election-2026-official-section",
    "kagawa-pref-governor-election-2026-wayback-cdx",
    "kagawa-pref-governor-election-2026-mic-results",
    "ndl-search-kagawa-election-records",
]

NEW_SOURCE_URLS = {
    "kagawa-pref-governor-election-2026-official-section": (
        "https://www.pref.kagawa.lg.jp/senkyoi/chiji2026/tijirissetsu.html"
    ),
    "kagawa-pref-governor-election-2026-wayback-cdx": (
        "https://web.archive.org/cdx/search/cdx?url=pref.kagawa.lg.jp/"
        "senkyoi/chiji2026*&output=text&fl=timestamp,original,statuscode,"
        "mimetype,digest&limit=1000"
    ),
    "kagawa-pref-governor-election-2026-mic-results": (
        "https://www.soumu.go.jp/senkyo/senkyo_s/data/chiji/index.html"
    ),
    "ndl-search-kagawa-election-records": (
        "https://ndlsearch.ndl.go.jp/api/opensearch?title="
        "%E9%A6%99%E5%B7%9D%E7%9C%8C%20%E9%81%B8%E6%8C%99%E3%81%AE"
        "%E8%A8%98%E9%8C%B2&cnt=20"
    ),
}


def load_json(path: str) -> Any:
    with (ROOT / path).open(encoding="utf-8") as handle:
        return json.load(handle)


def assert_valid(schema_path: str, instance: Any) -> None:
    validator = Draft202012Validator(
        load_json(schema_path),
        format_checker=FormatChecker(),
    )
    errors = list(validator.iter_errors(instance))
    assert errors == [], "; ".join(error.message for error in errors)


def test_term_registers_no_manifesto_source_and_no_promises() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(record for record in terms if record["id"] == TERM_ID)
    assert term["municipality_id"] == MUNICIPALITY_ID
    assert term["person_name"] == "池田 豊人"
    assert term["term_start"] == "2026-09-05"
    assert term["term_end"] == "2030-09-04"
    assert term["election_date"] == "2026-08-30"
    # No verifiable primary source was secured even in stage 3, so
    # the term stays without a manifesto source and no promise or
    # review records exist for it.
    assert term["manifesto_source_ids"] == []

    promises = load_json("data/entities/executives/promises.json")
    assert [
        record for record in promises if record["executive_term_id"] == TERM_ID
    ] == []

    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    assert [
        record
        for record in reviews
        if record["executive_term_id"] == TERM_ID
    ] == []


def test_search_record_closes_as_no_stable_primary_source() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    assert len(searches) == 101
    search = next(record for record in searches if record["id"] == SEARCH_ID)
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["executive_term_id"] == TERM_ID
    assert search["searched_at"] == "2026-11-29"
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["checked_source_ids"] == CHECKED_SOURCE_IDS
    assert search["nonexistence_claim"] is False
    assert search["review_status"] == "reviewed"
    assert search["confidence"] == "high"
    # The note records the stage-3 routes that were exhausted: the
    # official chiji2026 directory, the full Wayback CDX enumeration,
    # the NDL / prefectural-library bibliographic route, and the
    # private-copy routes (Seijiyama, go2senkyo) all failed to secure
    # the bulletin.
    assert "段階3" in search["review_note"]
    assert "Wayback" in search["review_note"]
    assert "NDLサーチ" in search["review_note"]
    assert "政治山" in search["review_note"]
    assert "選挙ドットコム" in search["review_note"]
    assert "存在しないという主張ではない" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]
    assert search["next_actions"]


def test_search_evidence_packet_supports_the_closure() -> None:
    packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    assert len(packets) == 101
    packet = next(record for record in packets if record["id"] == PACKET_ID)
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["subject_type"] == "manifesto_source_search"
    assert packet["subject_id"] == SEARCH_ID
    assert packet["review_status"] == "reviewed"
    assert packet["open_questions"]

    catalog = load_json("data/catalog/executive_sources.json")
    source_ids = {record["id"] for record in catalog["records"]}
    for claim in packet["claims"]:
        assert set(claim["source_ids"]) <= source_ids
        assert claim["decision"] == "accepted"
    # A dedicated stage-3 claim covers the four newly checked sources.
    stage3_claims = [
        claim
        for claim in packet["claims"]
        if "kagawa-pref-governor-election-2026-wayback-cdx"
        in claim["source_ids"]
    ]
    assert len(stage3_claims) == 1
    assert stage3_claims[0]["source_ids"] == [
        "kagawa-pref-governor-election-2026-official-section",
        "kagawa-pref-governor-election-2026-wayback-cdx",
        "kagawa-pref-governor-election-2026-mic-results",
        "ndl-search-kagawa-election-records",
    ]


def test_new_sources_are_registered_in_the_catalog() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    assert len({record["id"] for record in catalog["records"]}) == 503
    for source_id, url in NEW_SOURCE_URLS.items():
        record = next(r for r in catalog["records"] if r["id"] == source_id)
        assert record["url"] == url
        assert record["municipality_key"] == "kagawa-prefecture"
        assert record["availability"] == "published"
        assert record["review_status"] == "reviewed"
