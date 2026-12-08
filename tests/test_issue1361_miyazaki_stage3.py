"""Issue #1361 stage 3: Miyazaki governor and mayor bulletin re-search.

Stage 1 registered both manifesto source searches as
no_stable_primary_source_found. For the 2022 Miyazaki
gubernatorial election, the bulletin is issued by law, but
no stable primary source (an extant election-commission
copy, a Wayback Machine capture of the official URL, or a
copy verified against an archive digest) could be located.
For the 2026 Miyazaki mayoral election, the city's official
site carries the 2018 mayoral bulletin, so the city does
issue mayoral bulletins, but the 2026 bulletin could not be
located and its issuance itself remains unconfirmed.

Stage 3 (2026-12-08) re-checked the prefectural and city
election commissions' official pages, the official sites and
document archives, the Wayback Machine, WARP / NDL Search,
general web search and election-information sites such as
Senkyo Dot Com. Neither bulletin was secured, so both search
records stay no_stable_primary_source_found with
nonexistence_claim false, no promises or manifesto reviews
are created, and both terms keep empty manifesto_source_ids.
Checking a paper copy held by a commission or a library
remains an offline route outside this search's scope.

The stage-3 re-search also looked again for the Miyazaki
City election commission's final tally for the 2026 mayoral
election. It still could not be located online, so the
reported vote counts (Kiyoyama Tomonori 96,430 votes and
Sato Kenjiro 8,997 votes) remain unregistered and are kept
in the term evidence packet only as an explicitly unadopted
limitation.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

PREFECTURE_TERM_ID = "jp-local-450006-executive-2023-01-21"
CITY_TERM_ID = "jp-local-452017-executive-2026-02-06"
PREFECTURE_SEARCH_ID = "manifesto-source-search-miyazaki-pref-2022"
CITY_SEARCH_ID = "manifesto-source-search-miyazaki-city-2026"
PREFECTURE_PACKET_ID = "evidence-manifesto-source-search-miyazaki-pref-2022"
CITY_PACKET_ID = "evidence-manifesto-source-search-miyazaki-city-2026"

SEARCH_SCOPES = [
    "official_election_result_page",
    "official_site_search",
    "official_document_archive",
    "candidate_publication_search",
    "general_web_search",
]

CHECKED_SOURCE_IDS = {
    PREFECTURE_SEARCH_ID: [
        "miyazaki-pref-governor-term-expiry-list",
        "miyazaki-pref-governor-election-2022-tally",
    ],
    CITY_SEARCH_ID: [
        "miyazaki-city-mayor-term-expiry-list",
    ],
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


def test_terms_register_no_manifesto_sources_promises_or_reviews() -> None:
    terms = load_json("data/entities/executives/executive_terms.json")
    assert len(terms) == 104
    by_id = {record["id"]: record for record in terms}

    governor = by_id[PREFECTURE_TERM_ID]
    assert governor["municipality_id"] == "jp-local-450006"
    assert governor["person_name"] == "河野 俊嗣"
    assert governor["term_start"] == "2023-01-21"
    assert governor["term_end"] == "2027-01-20"
    assert governor["election_date"] == "2022-12-25"
    assert governor["manifesto_source_ids"] == []

    mayor = by_id[CITY_TERM_ID]
    assert mayor["municipality_id"] == "jp-local-452017"
    assert mayor["person_name"] == "清山 知憲"
    assert mayor["term_start"] == "2026-02-06"
    assert mayor["term_end"] == "2030-02-05"
    assert mayor["election_date"] == "2026-01-25"
    assert mayor["manifesto_source_ids"] == []

    # No verifiable primary source was secured even in stage 3,
    # so neither term gains promise or manifesto-review records.
    # The shared-ledger totals below include the Kagoshima stage-3
    # registrations merged after this test was written (Issue #1362).
    promises = load_json("data/entities/executives/promises.json")
    assert len(promises) == 1002
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    assert len(reviews) == 79
    for term_id in (PREFECTURE_TERM_ID, CITY_TERM_ID):
        assert [
            record for record in promises if record["executive_term_id"] == term_id
        ] == []
        assert [
            record for record in reviews if record["executive_term_id"] == term_id
        ] == []


def test_search_records_close_as_no_stable_primary_source() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    assert len(searches) == 101
    by_id = {record["id"]: record for record in searches}

    expected_terms = {
        PREFECTURE_SEARCH_ID: PREFECTURE_TERM_ID,
        CITY_SEARCH_ID: CITY_TERM_ID,
    }
    for search_id, term_id in expected_terms.items():
        search = by_id[search_id]
        assert_valid("schemas/manifesto_source_search.schema.json", search)
        assert search["executive_term_id"] == term_id
        assert search["searched_at"] == "2026-12-08"
        assert search["search_scopes"] == SEARCH_SCOPES
        assert search["result_status"] == "no_stable_primary_source_found"
        assert search["manifesto_source_ids_found"] == []
        assert search["checked_source_ids"] == CHECKED_SOURCE_IDS[search_id]
        assert search["nonexistence_claim"] is False
        assert search["review_status"] == "reviewed"
        assert search["confidence"] == "high"
        # Each note records the stage-3 routes and keeps the
        # review explicitly delegated, never the owner's own.
        assert "段階3（Issue #1361）で同日に再確認" in search["review_note"]
        assert "Wayback Machine" in search["review_note"]
        assert "WARP／NDLサーチ" in search["review_note"]
        assert "選挙ドットコム等の選挙情報サイト" in search["review_note"]
        assert "公報が存在しないとは主張しない" in search["review_note"]
        assert "オフライン経路は本探索の範囲外として残る" in search["review_note"]
        assert "委任レビューであり、所有者本人のレビューではない" in search[
            "review_note"
        ]
        assert search["next_actions"]
        assert not any("段階3で" in action for action in search["next_actions"])

    governor_search = by_id[PREFECTURE_SEARCH_ID]
    # The gubernatorial bulletin is issued by law (Article 167),
    # so its issuance is certain even though no stable primary
    # source could be located.
    assert "公職選挙法第167条により発行が義務付けられており" in governor_search[
        "review_note"
    ]
    assert "発行自体は確実である" in governor_search["review_note"]

    mayor_search = by_id[CITY_SEARCH_ID]
    # The city does issue mayoral bulletins (the 2018 bulletin
    # is extant on the official site), but whether the 2026
    # bulletin was issued stays unconfirmed rather than denied.
    assert "平成30年（2018年）執行の市長選挙の選挙公報が現存" in mayor_search[
        "review_note"
    ]
    assert "発行の有無自体は未確定" in mayor_search["review_note"]
    assert "確定集計も再探索したがオンラインでは特定できなかった" in mayor_search[
        "review_note"
    ]


def test_search_evidence_packets_support_the_closure() -> None:
    packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    assert len(packets) == 101
    by_id = {record["id"]: record for record in packets}

    catalog = load_json("data/catalog/executive_sources.json")
    source_ids = {record["id"] for record in catalog["records"]}

    expected = {
        PREFECTURE_PACKET_ID: PREFECTURE_SEARCH_ID,
        CITY_PACKET_ID: CITY_SEARCH_ID,
    }
    for packet_id, search_id in expected.items():
        packet = by_id[packet_id]
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["subject_type"] == "manifesto_source_search"
        assert packet["subject_id"] == search_id
        assert packet["review_status"] == "reviewed"
        assert packet["open_questions"]
        assert any("オフライン経路" in q for q in packet["open_questions"])
        assert not any("段階3で再確認" in q for q in packet["open_questions"])
        for claim in packet["claims"]:
            assert set(claim["source_ids"]) <= source_ids
            assert claim["decision"] == "accepted"
        found_claim = next(
            claim
            for claim in packet["claims"]
            if claim["field"] == "manifesto_source_ids_found"
        )
        assert "段階3でも" in found_claim["statement"]
        result_claim = next(
            claim for claim in packet["claims"] if claim["field"] == "result_status"
        )
        assert "段階3の再探索でも" in result_claim["statement"]
        assert "no_stable_primary_source_found" in result_claim["statement"]

    city_packet = by_id[CITY_PACKET_ID]
    # The unresolved city tally travels with the search packet:
    # it was re-checked at stage 3 and remains unregistered.
    assert any("確定集計は段階3でも" in q for q in city_packet["open_questions"])


def test_term_evidence_packets_record_stage3_outcome() -> None:
    packets = load_json("data/entities/executives/evidence_packets.json")
    assert len(packets) == 104
    by_id = {record["id"]: record for record in packets}

    governor_packet = by_id["evidence-miyazaki-pref-current-governor-term"]
    assert governor_packet["review_status"] == "reviewed"
    assert any(
        "段階3（2026年12月8日）でも特定できず" in q
        for q in governor_packet["open_questions"]
    )
    assert not any(
        "段階3で再確認" in q for q in governor_packet["open_questions"]
    )

    mayor_packet = by_id["evidence-miyazaki-city-current-mayor-term"]
    assert mayor_packet["review_status"] == "reviewed"
    election_claim = next(
        claim for claim in mayor_packet["claims"] if claim["field"] == "election_date"
    )
    # The city commission's tally was not located even at
    # stage 3, so the reported votes stay explicitly unadopted.
    assert "確定値として採用しない" in election_claim["statement"]
    assert "段階3（2026年12月8日）でも" in election_claim["statement"]
    assert "確定集計は特定できなかった" in election_claim["statement"]
    assert any(
        "段階3（2026年12月8日）でも特定できておらず" in q
        for q in mayor_packet["open_questions"]
    )
    assert not any("段階3で再確認" in q for q in mayor_packet["open_questions"])
