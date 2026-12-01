"""Issue #1209: Shinjuku City mayor promises (cluster 26, stage 3).

Stage 1 already located the 2026 Shinjuku mayoral election
bulletin on the ward's current official site and registered it
as the manifesto source (the PDF is still live; a fresh download
on 2026-12-02 reproduced the registered digest exactly: two
pages, 1,408,237 bytes, SHA-256
14f45e58db29ea0b43c527eab845522d963a7a49210204b9279f4385417053a7).
Mayor Yoshizumi Kenichi's panel occupies the right half of
page 1: under the headline slogan and an introductory
paragraph, beside the endorsing parties / endorsers' message
and the profile, the panel states "Yoshizumi Kenichi's three
basic policies" -- three pillars (安全な新宿 with two numbered
items, 安心な新宿 with three, 元気な新宿 with three), each a
heading plus numbered items carrying parenthetical details.
The registration unit follows the bulletin's own structure:
each pillar is one record with its heading and items
transcribed together (the Mito / Tochigi / Kochi
numbered-pillar precedents) -- three records in total. The
headline slogan, the umbrella heading, the introduction, the
endorsements, and the profile are not records. Items name
concrete means (more security cameras, expanded purchase
subsidies, an ordinance amendment with fines) but no pillar
states a single target, deadline, or funding method as a
whole, so every record is a directional commitment. The term
started on 2026-11-24 and no official progress evaluation of
the individual bulletin items has been published, so every
record is not_assessable. Shinjuku's individual plan projects
(the basic plan's 33 measures and the third action plan's 65
projects) are not registered: the plan review's next_action
keeps their promotion conditional on official sources with
stable record-level locators, so no project links are made.
The panel is image-only, so the texts were transcribed from
renderings (full page at 150 dpi, the panel at 300 dpi) with
collation. The review and promotion judgement rests on the
owner's 2026-11-15 delegation to Muse and is not recorded
as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-131040"
TERM_ID = "jp-local-131040-executive-2026-11-24"
BULLETIN_ID = "shinjuku-mayor-election-2026-bulletin"
INDEX_ID = "shinjuku-mayor-election-2026-index"
RESULTS_ID = "shinjuku-mayor-election-2026-results"
REVIEW_ID = "manifesto-review-jp-local-131040-2026"
SEARCH_ID = "manifesto-source-search-shinjuku-mayor-2026"
SHA256 = "14f45e58db29ea0b43c527eab845522d963a7a49210204b9279f4385417053a7"
BULLETIN_URL = "https://www.city.shinjuku.lg.jp/content/000470521.pdf"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "安全な新宿\n"
    "1 防犯対策の強化（防犯カメラ増設、歌舞伎町対策）\n"
    "2 防災対策の推進（感震ブレーカー、止水板等の購入補助拡充）",
    "安心な新宿\n"
    "1 少子化対策（不妊治療への支援、産後ケアの充実）\n"
    "2 高齢者支援（おひとり様サポート事業を開始）\n"
    "3 清潔なまち（ポイ捨て禁止条例を改正し過料徴収開始）",
    "元気な新宿\n"
    "1 新宿ブランドの確立（自動車のご当地ナンバー、新宿キャラ）\n"
    "2 飲食店応援（食品の消費税減税による飲食店のダメージ低減）\n"
    "3 区立公園のルール見直し（花火やボール遊び、ドッグラン増設）",
]

EXPECTED_POLICY_AREAS = [
    "safety_and_disaster_prevention",
    "health_welfare_and_community",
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


def test_all_3_pillars_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 4)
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
            "選挙公報（全2ページ）・1ページ目・右段の吉住健一候補欄"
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


def test_non_policy_panel_content_was_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "区民と共に創造する新宿の未来",
        "吉住健一の3つの基本方策",
        "新宿区長の吉住健一です",
        "自由民主党",
        "中山弘子",
        "遠藤直哉",
        "プロフィール",
        "54歳",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_city_projects_unregistered() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "新宿区の計画プロジェクトは未登録" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-shinjuku-city-2026-promise-" + subject_id.rsplit("-", 1)[1]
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
    search = searches[SEARCH_ID]
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert search["nonexistence_claim"] is False
    assert search["confidence"] == "high"
    for checked in (INDEX_ID, RESULTS_ID, BULLETIN_ID):
        assert checked in search["checked_source_ids"]
    assert SHA256 in search["review_note"]
    assert "公約レコード3件" in search["review_note"]

    packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert {claim["field"] for claim in packet["claims"]} == {
        "checked_source_ids",
        "manifesto_source_ids_found",
        "result_status",
    }
    assert any("計画プロジェクト" in question for question in packet["open_questions"])


def test_review_and_term_connection() -> None:
    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "吉住 健一"
    assert review["promise_records_created"] == 3
    assert review["review_status"] == "reviewed"
    assert "除外した実績項目は0件" in review["review_note"]
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-shinjuku-city-2026-manifesto-review"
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


def test_bulletin_source_record_points_at_the_live_official_pdf() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    bulletin = by_id[BULLETIN_ID]
    assert bulletin["url"] == BULLETIN_URL
    assert bulletin["organization"] == "新宿区選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "1,408,237バイト" in bulletin["notes"]
