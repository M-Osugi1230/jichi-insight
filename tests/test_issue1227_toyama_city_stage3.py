"""Issue #1227: Toyama City mayor promises (cluster 27, stage 3).

Stage 1 could not locate the 2025 Toyama City mayoral election
bulletin from the city's current official site (the ballot-count
results and the mayor profile carry no link to it) and left the
manifesto search follow_up_required. The full stage-3 search
enumerated the city official domain's election-related
attachments through the Wayback Machine CDX index and identified
the official URL (_page_/001/016/982/2025_mayor.pdf), filed in
the same official page group as the election results PDFs, as
the bulletin itself (one page, two candidates, 863,574 bytes,
SHA-256
0235bb3b3e8da34f5293473ad6cdb5814e1c42a939fe5238ce632af7adcbb782).
The PDF is still live on the city's current official site
(retrieved with HTTP 200 on 2026-12-02) and is byte-identical
to the Wayback Machine capture of 2025-04-20, taken on the
election day itself, so the provenance rests on the current
official page itself (verification-criteria route 1) with the
archive capture as corroboration. Mayor Fujii Hirohisa's panel
occupies the upper half of the page: the headline
「幸せ日本一富山へ、さらに前進！」, a lead paragraph stating
his governing approach, a 「緊急政策」 box (two items), a
「最重要政策」 box (two items), a first-term achievement
display (「富山市長1期目の成果 99.4%達成！または実行中！」),
a 「3つの最重点政策」 section (three numbered themes with
five sub-items in total), a profile block and a QR-code note.
The registration unit follows the bulletin's own structure:
each policy item printed in the boxes and under the numbered
themes is one record (the Maebashi City bullet precedent) --
nine records in total. The theme headlines are group labels,
not records; the headline slogan, the lead paragraph, the
achievement display (a record of the first term, not forward
promises), the profile and the QR code are not records either.
No item states a numeric target, a deadline or a funding
method as a whole (item 5's 「20年先」 is the horizon of the
plan to be drafted, not a deadline), so every record is a
directional commitment. No official progress evaluation of
the individual bulletin items has been published, so every
record is not_assessable. Toyama City's comprehensive plan
review is registered, but the city has no registered plan
projects, so no project links are made. The panel is
image-only, so the texts were transcribed from renderings
(full page at 110 dpi, the panel at 300 dpi) with collation.
The review and promotion judgement rests on the owner's
2026-11-15 delegation to Muse and is not recorded as the
owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-162019"
TERM_ID = "jp-local-162019-executive-2025-04-24"
BULLETIN_ID = "toyama-city-mayor-election-2025-bulletin"
PROFILE_ID = "toyama-city-mayor-profile"
RESULTS_ID = "toyama-city-mayor-election-2025-results"
REVIEW_ID = "manifesto-review-jp-local-162019-2025"
SEARCH_ID = "manifesto-source-search-toyama-city-2025"
SHA256 = "0235bb3b3e8da34f5293473ad6cdb5814e1c42a939fe5238ce632af7adcbb782"
BULLETIN_URL = (
    "https://www.city.toyama.lg.jp/_res/projects/default_project/"
    "_page_/001/016/982/2025_mayor.pdf"
)

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "令和6年能登半島地震・令和5年豪雨からの早期復旧・復興",
    "防災士の育成、消防団、地域防犯組織、自主防災会による防災・防犯力強化",
    "子どもたちにとって最良な「こどもまんなか社会」の実現",
    "地域・企業・行政などが連携して取り組む「子育て日本一とやま」の実現",
    "20年先を見据えた、次期「富山市都市マスタープラン」の策定",
    "沿岸部や中山間地域、公共交通不便地域での域内交通手段の実証実験と実装",
    "サーキュラーエコノミー（循環経済）の実現",
    "産学官連携によるくすり関連展示施設の整備や薬業人材の育成など、くすりのまち富山の振興",
    "国・県や市町村、各種団体や民間企業、市民等との連携による、将来市民に責任の持てる持続可能なまちづくり",
]

EXPECTED_POLICY_AREAS = [
    "safety_and_disaster_prevention",
    "safety_and_disaster_prevention",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "urban_development_and_tourism",
    "transport_infrastructure",
    "environment_and_climate",
    "industry_and_economy",
    "urban_development_and_tourism",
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


def test_all_9_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 10)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（全1ページ）・上段の藤井ひろひさ候補欄"
        )


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_no_numeric_targets_deadlines_or_funding() -> None:
    for record in records():
        assert record["baseline"] is None
        assert record["target"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"


def test_headline_achievement_display_and_profile_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "幸せ日本一富山へ",
        "さらに前進",
        "99.4%",
        "1期目の成果",
        "守る未来",
        "育む未来",
        "持続可能な未来",
        "稼げる未来",
        "繋がる未来",
        "富山東高校",
        "県議会議員初当選",
        "ホームページよりご覧ください",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_city_projects_unregistered() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "富山市の計画プロジェクトは未登録" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-toyama-city-2025-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256 in provenance["statement"]


def test_search_closed_as_source_registered() -> None:
    searches = {
        record["id"]: record
        for record in load_json(
            "data/entities/executives/manifesto_source_searches.json"
        )
    }
    assert len(searches) == 101
    search = searches[SEARCH_ID]
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert search["nonexistence_claim"] is False
    assert search["confidence"] == "high"
    for checked in (PROFILE_ID, RESULTS_ID, BULLETIN_ID):
        assert checked in search["checked_source_ids"]
    assert SHA256 in search["review_note"]
    assert "公約レコード9件" in search["review_note"]

    packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    assert len(packets) == 101
    packet = packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-toyama-city-2025"
    assert {claim["field"] for claim in packet["claims"]} == {
        "checked_source_ids",
        "manifesto_source_ids_found",
        "result_status",
    }
    assert any(
        "計画プロジェクトは未登録" in question
        for question in packet["open_questions"]
    )


def test_review_and_term_connection() -> None:
    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    assert len(reviews) == 79
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "藤井 裕久"
    assert review["promise_records_created"] == 9
    assert review["review_status"] == "reviewed"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    assert len(review_packets) == 79
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-toyama-city-2025-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
    }

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    term = terms[TERM_ID]
    assert term["manifesto_source_ids"] == [BULLETIN_ID]
    assert BULLETIN_ID in term["sources"]
    assert RESULTS_ID in term["sources"]


def test_new_source_record() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    by_id = {record["id"]: record for record in catalog["records"]}
    bulletin = by_id[BULLETIN_ID]
    assert bulletin["url"] == BULLETIN_URL
    assert bulletin["organization"] == "富山市選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "863,574バイト" in bulletin["notes"]
    assert "現存" in bulletin["notes"]
