"""Issue #1188: Ibaraki governor promises (cluster 25, stage 3).

The source is the official 2025 Ibaraki gubernatorial election
bulletin itself (two pages), extant on the prefectural election
commission's candidate page. The stage-1 registration had left
the bulletin's SHA-256 unrecorded because the large PDF
(7,411,594 bytes) had not finished downloading at that stage;
stage 3 completed the download and recorded the digest
(SHA-256
2cc1b552bbeab6a5afebffdd5f0cde4e9b8e3ae236637937c8cd2f18d9909e2e),
resolving the stage-0 open question OQ-3. Governor Oigawa's
panel occupies the middle band of page 1: the headline
"活力があり県民が日本一幸せな県を目指して。", the four
numbered boxes (01 新しい豊かさ / 02 新しい安心安全 /
03 新しい人財育成 / 04 新しい夢・希望, each a heading plus
circle-marked items), the "主な実績" block of four past
achievement panels below, and his name heading with photo
and profile at the right end. The registration unit follows
the bulletin's own structure: each numbered box is one record
with its heading and items transcribed together (the Kochi
numbered-pillar / Iwate theme-block precedents) -- four
records in total. The headline is a slogan and is not a
record; the achievement panels present past results, not
future promises, and are not records; the name heading, the
photo, and the profile are not records. No box states a
numeric target, a deadline, or a funding method, so every
record is a directional commitment. The term started on
2025-09-26, but no official progress evaluation of the
individual bulletin items has been published, so every
record is not_assessable (the Takamatsu mayor / Kochi
governor precedents). The four boxes carry the same names
as the four challenges of the 3rd Ibaraki Comprehensive Plan
registered in stage 2, so each promise is linked to the five
policies of its challenge (a correspondence by the plan's
own structure, recorded as inferred), bidirectionally. The
panel is image-only, so the texts were transcribed from
renderings (full page at 200 dpi, the panel at 400 dpi) with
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

MUNICIPALITY_ID = "jp-local-080004"
TERM_ID = "jp-local-080004-executive-2025-09-26"
BULLETIN_ID = "ibaraki-pref-governor-election-2025-bulletin"
REVIEW_ID = "manifesto-review-jp-local-080004-2025"
SEARCH_ID = "manifesto-source-search-ibaraki-pref-2025"
PROJECT_PREFIX = "jp-local-080004-project-2026-"
SHA256 = "2cc1b552bbeab6a5afebffdd5f0cde4e9b8e3ae236637937c8cd2f18d9909e2e"

# The four registered units of Governor Oigawa's panel in the
# official 2025 election bulletin (page 1), in panel order:
# each numbered box with its heading and items transcribed
# together. Layout marks (the circles) are not part of the
# texts. Any wording drift against the bulletin must fail
# here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "新しい豊かさ\n戦略的な企業誘致\n中小企業における賃上げの促進\nベンチャー企業の創出・育成",
    "新しい安心安全\n医療人材・提供体制の更なる充実\n先手先手の防災対策\n原子力安全対策の徹底",
    "新しい人財育成\n次世代を担う人財の育成\n魅力ある教育環境\n多様な人財の活躍推進",
    "新しい夢・希望\nつくばエクスプレスの延伸\n茨城空港の利便性向上と利活用促進",
]

EXPECTED_POLICY_AREAS = [
    "industry_and_economy",
    "safety_and_disaster_prevention",
    "education_and_human_development",
    "transport_infrastructure",
]

EXPECTED_PROJECT_SLUGS: list[list[str]] = [
    [
        "quality-employment",
        "new-industry-sme-growth",
        "strong-agriculture-forestry-fisheries",
        "ibaraki-to-the-world",
        "nature-conservation",
    ],
    [
        "community-health-medical-welfare",
        "healthy-longevity",
        "disability-inclusive-society",
        "safe-daily-life",
        "disaster-resilient",
    ],
    [
        "next-generation-talent",
        "attractive-education",
        "childrearing",
        "diversity",
        "foreign-talent-coexistence",
    ],
    [
        "charm-dissemination",
        "visit-ibaraki-tourism",
        "youth-lively-ibaraki",
        "dx-promotion",
        "infrastructure-livable-towns",
    ],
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


def test_all_4_units_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 5)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith("選挙公報（全2ページ）・1ページ目")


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


def test_headline_achievements_profile_and_other_candidates_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "活力があり県民が日本一幸せな県を目指して",
        "企業誘致の飛躍的上昇",
        "農産物の輸出額",
        "県民所得",
        "社会増加数",
        "大井川かずひこプロフィール",
        "田中しげひろ",
        "内田まさひこ",
        "いのちとくらし最優先",
        "いばらき県民ファースト",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2025-09-26, but no official progress
    # evaluation of the individual bulletin items has been
    # published, so every record stays not_assessable (the
    # Takamatsu mayor / Kochi governor precedents).
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_challenges_bidirectionally() -> None:
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/ibaraki-prefecture/projects.json")
    }
    for index, (record, slugs) in enumerate(
        zip(items, EXPECTED_PROJECT_SLUGS, strict=True)
    ):
        expected_ids = [PROJECT_PREFIX + slug for slug in slugs]
        assert record["related_project_ids"] == expected_ids
        for project_id in expected_ids:
            assert projects[project_id]["related_promise_ids"] == [record["id"]]
            assert projects[project_id]["parent_policy"].startswith(
                f"チャレンジ{'ⅠⅡⅢⅣ'[index]}"
            )


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-ibaraki-pref-2025-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert "段階3（Issue #1188）で2026年12月1日に完了" in search["review_note"]
    assert "OQ-3の解消" in search["review_note"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "大井川 和彦"
    assert review["promise_records_created"] == 4
    assert review["review_status"] == "reviewed"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-ibaraki-pref-2025-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
    }

    # The term was registered in stage 1 with the bulletin
    # already connected as its manifesto source.
    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]


def test_bulletin_source_record_now_carries_the_stage3_digest() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.109.0"
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == (
        "https://www.pref.ibaraki.jp/somu/shichoson/senkyo/senkan/2025tizi/documents/tijisenkyokouhou.pdf"
    )
    assert source["organization"] == "茨城県選挙管理委員会"
    assert SHA256 in source["notes"]
    assert "7,411,594バイト" in source["notes"]
