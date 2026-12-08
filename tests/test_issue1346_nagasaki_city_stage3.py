"""Issue #1346 stage 3: Nagasaki mayor election bulletin, re-search.

Stage 1 registered the 2023 Nagasaki mayoral election
bulletin as no_stable_primary_source_found: Nagasaki City
is a core city, so a mayoral bulletin would require a city
ordinance under Article 172-2 of the Public Offices
Election Act, and neither such an ordinance nor an issuance
record could be confirmed in the city election commission's
pages, the city's ordinances, the city site, general web
search or election-information sites. Stage 3 (2026-12-08)
exhausted the remaining routes. A site search of the city
site returns no page for the bulletin; the city's ordinance
database (g-reiki) and ordinance-name searches surface no
bulletin-issuance ordinance; the Wayback Machine CDX index
of the Senkyo Dot Com CDN bulletin directory (4,785
captures) carries, for Nagasaki in 2023, only prefecture-run
elections (the prefectural assembly election of 9 April
2023 and the House of Representatives by-election of 22
October 2023) and no Nagasaki City mayoral or city assembly
bulletin; the Wayback Machine CDX index of the city site
(32,268 captures from 2023-2024) contains no bulletin
resource; and neither NDL Search nor election-information
sites yielded a bibliographic record or a copy. The search
record therefore stays no_stable_primary_source_found with
nonexistence_claim false -- whether a bulletin was issued
at all remains unconfirmed -- and no promise records are
created. Checking a paper copy held by the commission or a
library remains an offline route outside this search's
scope.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-422011"
TERM_ID = "jp-local-422011-executive-2023-04-26"
SEARCH_ID = "manifesto-source-search-nagasaki-city-2023"
PACKET_ID = "evidence-manifesto-source-search-nagasaki-city-2023"

CHECKED_SOURCE_IDS = [
    "nagasaki-city-mayor-profile",
    "nagasaki-city-mayor-election-2023-results",
    "nagasaki-pref-mayor-term-list",
]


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
    assert term["person_name"] == "鈴木 史朗"
    assert term["term_start"] == "2023-04-26"
    assert term["term_end"] == "2027-04-25"
    assert term["election_date"] == "2023-04-23"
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
        record for record in reviews if record["executive_term_id"] == TERM_ID
    ] == []


def test_search_record_closes_as_no_stable_primary_source() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    assert len(searches) == 101
    search = next(record for record in searches if record["id"] == SEARCH_ID)
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["executive_term_id"] == TERM_ID
    assert search["searched_at"] == "2026-12-08"
    assert search["result_status"] == "no_stable_primary_source_found"
    assert search["manifesto_source_ids_found"] == []
    assert search["checked_source_ids"] == CHECKED_SOURCE_IDS
    assert search["nonexistence_claim"] is False
    assert search["review_status"] == "reviewed"
    assert search["confidence"] == "high"
    # The note records the stage-3 routes that were exhausted: the
    # ordinance database, the Senkyo Dot Com CDN's Wayback index,
    # the city site's Wayback index and NDL Search all failed to
    # secure the bulletin, and the issuance itself stays
    # unconfirmed rather than denied.
    assert "段階3（Issue #1346）で同日に再確認" in search["review_note"]
    assert "選挙ドットコムCDN" in search["review_note"]
    assert "NDLサーチ" in search["review_note"]
    assert "公報が存在しないとは主張しない" in search["review_note"]
    assert "発行有無自体は未確定" in search["review_note"]
    assert search["next_actions"]
    assert not any("段階3で" in action for action in search["next_actions"])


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
    assert any("オフライン経路" in q for q in packet["open_questions"])

    catalog = load_json("data/catalog/executive_sources.json")
    source_ids = {record["id"] for record in catalog["records"]}
    for claim in packet["claims"]:
        assert set(claim["source_ids"]) <= source_ids
        assert claim["decision"] == "accepted"
    found_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "manifesto_source_ids_found"
    )
    assert "段階3" in found_claim["statement"]
    assert "4,785件" in found_claim["statement"]
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "no_stable_primary_source_found" in result_claim["statement"]
