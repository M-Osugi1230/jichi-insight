"""Issue #1169: Kochi City mayoral election bulletin, stage-3 search.

Stage 1 registered the 2023 Kochi City mayoral election bulletin as
no_stable_primary_source_found after an initial search: the city's
election pages carry no record of the 2023 mayoral election, and the
prefectural commission's "Record of Elections" prints only the
per-candidate vote counts. Stage 3 (2026-11-29) ran the full search
and closes the record on the same status. The city commission's
current official pages link only to per-election-type record pages,
and the mayoral record page has not been updated since 2018-06-07,
so it holds no route to the 2023 election's record or bulletin, and
no announcement page for that election survives. The commission does
publish its "Election Record" volumes on the city site with the
bulletin reproduced as images -- verified for the April 2023 unified
local elections (prefectural assembly and city council) -- but no
equivalent record PDF for the November 2023 mayoral election could
be identified either in the city site's published range or in search
engine indexes, using the title pattern, the candidates' names, and
the attachment-URL pattern. The prefectural candidate-information
page for the November 2023 elections covers the governor election
only. No candidate page or bulletin copy for this race could be
identified on Seijiyama or go2senkyo, so verification route (3) of
docs/VERIFICATION_CRITERIA.md (a digest-verifiable copy) cannot be
satisfied either. Two routes remain unverified rather than
exhausted: the Wayback Machine returned 403 to the fetch route, so
its CDX index could not be enumerated, and the NDL Search query
timed out, so the bibliographic record of a printed mayoral
"Election Record" could not be confirmed; WARP, Common Crawl, and
archive.today were likewise unreachable. Those gaps are recorded in
the packet's open questions, and confidence stays at medium rather
than high for that reason. The search record therefore closes as
no_stable_primary_source_found with nonexistence_claim false, and
no promise records are created. Checking a paper copy held by the
commission or by the Otepia Kochi Library remains an offline route
outside this search's scope.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-392014"
TERM_ID = "jp-local-392014-executive-2023-11-30"
SEARCH_ID = "manifesto-source-search-kochi-city-2023"
PACKET_ID = "evidence-manifesto-source-search-kochi-city-2023"

CHECKED_SOURCE_IDS = [
    "kochi-pref-election-record-2023",
    "kochi-city-mayor-term-expiry-list",
    "kochi-city-election-commission-section",
    "kochi-city-mayor-election-record-page",
    "kochi-city-election-record-2023-unified-local",
]

NEW_SOURCE_URLS = {
    "kochi-city-election-commission-section": (
        "https://www.city.kochi.kochi.jp/soshiki/99/"
    ),
    "kochi-city-mayor-election-record-page": (
        "https://www.city.kochi.kochi.jp/soshiki/99/senkyokekka-shichou.html"
    ),
    "kochi-city-election-record-2023-unified-local": (
        "https://www.city.kochi.kochi.jp/uploaded/attachment/146492.pdf"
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
    assert term["person_name"] == "桑名 龍吾"
    assert term["term_start"] == "2023-11-30"
    assert term["term_end"] == "2027-11-29"
    assert term["election_date"] == "2023-11-26"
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
    # Confidence stays at medium, not high: the Wayback CDX
    # enumeration and the direct NDL Search query could not be
    # completed through the available fetch routes, so two routes
    # remain unverified rather than exhausted.
    assert search["confidence"] == "medium"
    # The note records the stage-3 routes: the commission's stale
    # (2018) mayoral record page, the commission's "Election Record"
    # series that does reproduce bulletins for other elections, the
    # prefectural record and candidate page, the private-copy routes
    # (Seijiyama, go2senkyo), and the unverified archive routes.
    assert "段階3" in search["review_note"]
    assert "2018年6月7日" in search["review_note"]
    assert "選挙記録" in search["review_note"]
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
    # A dedicated stage-3 claim covers the three newly checked sources.
    stage3_claims = [
        claim
        for claim in packet["claims"]
        if "kochi-city-election-record-2023-unified-local"
        in claim["source_ids"]
    ]
    assert len(stage3_claims) == 1
    assert stage3_claims[0]["source_ids"] == [
        "kochi-city-election-commission-section",
        "kochi-city-mayor-election-record-page",
        "kochi-city-election-record-2023-unified-local",
    ]


def test_new_sources_are_registered_in_the_catalog() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    assert len({record["id"] for record in catalog["records"]}) == 503
    for source_id, url in NEW_SOURCE_URLS.items():
        record = next(r for r in catalog["records"] if r["id"] == source_id)
        assert record["url"] == url
        assert record["municipality_key"] == "kochi-city"
        assert record["availability"] == "published"
        assert record["review_status"] == "reviewed"
