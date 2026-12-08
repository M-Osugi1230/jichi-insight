"""Issue #1362 stage 3: Kagoshima City mayor promises from the bulletin.

The source is the official 2024 Kagoshima City mayoral
election bulletin PDF as published on the city election
commission's official site (the candidates' submitted
manuscripts printed as submitted), located and registered
at stage 1 and retrieved again at stage 3 (4 pages,
1,212,632 bytes, SHA-256
afb186e45cbf0126eaff58cd5561174dd38a1d40e92669e28a8057b
9c779da3d), byte-identical to the stage-1 record. The PDF
carries no text layer, so the texts were transcribed
visually from the printed image and re-checked against
enlarged crops. Page 1's upper panel carries the other
candidate's (Katsurada Michiko) panel; the lower panel
carries Mayor Shimozuru's panel: the headline, the banner
"Manifesto 111 items", the four city images -- image 1
(5 square-bullet items), image 2 (4 items), image 3
(3 items), image 4 (2 items) -- a closing sentence on
price-rise measures, a first-term achievements block, a
career profile, and office / QR / SNS information. Page 2
carries only empty panel frames; pages 3-4 are voting
guidance. The registration unit follows the bulletin's own
structure (the Yamaguchi City and Matsue City mayor
precedents): each square-bullet item is one record -- 14
records in total. The headlines, the city-image names, the
closing sentence, the achievements block, the career
profile and the SNS information are stances, labels or
apparatus, not itemised promises. No item states a numeric
goal, a deadline or a funding method, so every record is a
directional commitment. No official progress evaluation of
the individual bulletin items has been published, so every
record is not_assessable. No project links are made: the
Sixth Kagoshima City Comprehensive Plan is registered at
plan-review level only, with no stage-2 projects (the
Matsue City precedent), and the prefectural vision's
fifteen pillars belong to a different municipality (the
prefecture). The review and promotion judgement rests on
the owner's 2026-11-15 delegation to Muse and is not
recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-462012"
TERM_ID = "jp-local-462012-executive-2024-12-23"
BULLETIN = "kagoshima-city-mayor-election-2024-bulletin"
REVIEW_ID = "manifesto-review-jp-local-462012-2024"
SEARCH_ID = "manifesto-source-search-kagoshima-city-2024"
SHA256 = "afb186e45cbf0126eaff58cd5561174dd38a1d40e92669e28a8057b9c779da3d"
BULLETIN_URL = "https://www.city.kagoshima.lg.jp/senkyokanri/senkyokanri/shise/senkyo/kekka/documents/r6shichokouhou-cleaned.pdf"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "「稼ぐ力」の向上",
    "妊娠・出産、子育て支援の充実",
    "こどもまんなか社会の実現",
    "スポーツを中心としたエンターテインメントの促進",
    "若者、女性が活躍できる環境整備",
    "高齢者が安心して住み続けられる環境整備",
    "誰もが主役、ウェルビーイングなまちづくり",
    "災害に強い安心安全なまちづくり",
    "市民にわかりやすい、より便利な市政運営",
    "地域の魅力のエンタメ化やアミューズメント機能の充実",
    "体験型観光の充実や国内外との交流促進",
    "国内外に向けての鹿児島市の魅力発信",
    "環境にやさしいまちづくり",
    "官民連携による持続可能な行財政運営の推進",
]

EXPECTED_POLICY_AREAS = [
    "industry_and_economy",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "urban_development_and_tourism",
    "universal_city_and_inclusion",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "safety_and_disaster_prevention",
    "fiscal_administrative_reform",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "city_image_and_public_relations",
    "environment_and_climate",
    "fiscal_administrative_reform",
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


def records() -> list[dict[str, Any]]:
    return [
        record
        for record in load_json("data/entities/executives/promises.json")
        if record["executive_term_id"] == TERM_ID
    ]


def packets_by_subject() -> dict[str, dict[str, Any]]:
    packets = load_json("data/entities/executives/promise_evidence_packets.json")
    return {
        packet["subject_id"]: packet
        for packet in packets
        if packet["subject_id"].startswith(TERM_ID)
    }


def test_all_14_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 15)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（第1ページ下段。市選管公式サイトで公表された候補者提出原稿の印刷イメージPDF）"
        )


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_no_numeric_targets_deadlines_or_funding() -> None:
    for record in records():
        assert record["target"] is None
        assert record["baseline"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"


def test_headlines_achievements_and_other_candidate_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "進め!! 鹿児島市",  # the headline
        "マニフェスト111項目",  # the banner
        "物価高騰対策などにも全力で取り組みます",  # the closing sentence
        "待機児童ゼロ",  # the achievements block
        "桂田",  # the other candidate's panel (page 1, upper)
        "選ばれるまち鹿児島市",  # the banner's city-image phrase
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_for_plan_review_level_city() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "事業接続は行っていない" in record["extraction_note"]
        assert "自治体が異なるため接続していない" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-kagoshima-city-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256 in provenance["statement"]


def test_search_review_and_term_connection() -> None:
    searches = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_source_searches.json")
    }
    search = searches[SEARCH_ID]
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False
    assert "段階3（Issue #1362）で2026年12月8日に完了し" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]
    assert not any("段階3で" in action for action in search["next_actions"])

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-kagoshima-city-2024"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1362）で2026年12月8日に完了し" in result_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "下鶴 隆央"
    assert review["review_scope"] == "candidate_panel"
    assert review["promise_records_created"] == 14
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-08"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-kagoshima-city-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN]


def test_bulletin_source_registered_at_stage1() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "鹿児島市選挙管理委員会"
    assert "afb186e4" in source["notes"]
