"""Issue #1227: Toyama governor promises (cluster 27, stage 3).

The source is the official 2024 Toyama gubernatorial election
bulletin itself (two pages). Stage 1 could not locate the
bulletin PDF from the current official site structure, so the
search stayed follow_up_required; stage 3 enumerated the
prefectural domain's election files through the Wayback
Machine CDX index and identified the official URL
(documents/13804/2024_toyamakenchiji.pdf). The file is extant
on the prefecture's official site (retrieved directly on
2026-12-02, 1,350,858 bytes, SHA-256
907b8e581eb27f9746e708cfe851ce782733bc2f8af40d3b7acf15a62ba7ee39)
and is byte-identical to the 2026-02-15 Wayback capture of the
same URL. Governor Nitta's panel occupies the left half of
page 1: the "改革前進！" headline, a "1期目の成果" achievements
block (the 90.9% achievement claim for the first term's
manifesto and three check-marked past results), and the
"2期目の政策" presenting the growth-strategy action plan
"2つの富山八策" in two groups -- "未来に向けた人づくり「八策」"
and "新しい社会経済システム「八策」" -- each group with two
numbered items (a heading, a boxed priority label, and one
check-marked concrete measure) and a "その他の主な" box
listing three further items separated by slashes and closed
with "など", plus his name heading with photo and the vertical
slogan at the right end. The registration unit follows the
bulletin's own structure: each numbered item is one record
with its heading and measure transcribed together, and each
"その他の主な" box is one record with its three items
transcribed together (the Gunma numbered-item and Tokyo
labelled-block precedents) -- six records in total. The
achievements block states the previous term's results, not
forward-looking promises, so it is not a record; the headline,
the slogan, the name heading, and the photo are not records
either; the unprinted remainder of each "八策" (the boxes end
with "など") is not registered. No item states a numeric
target, a deadline, or a funding method, so every record is a
directional commitment. The term started on 2024-11-09, but
no official progress evaluation of the individual bulletin
items has been published (the comprehensive plan's policy
evaluation addresses the plan's policy fields and indicators,
and its first evaluation is unpublished), so every record is
not_assessable (the Takamatsu mayor / Kochi governor / Tochigi
governor precedents). Stage 2 (PR #1234) had already
registered the comprehensive plan's twelve policy fields as
projects, so all six promises were linked to eight projects
bidirectionally, as inferred links from the item and field
wording (the Ibaraki stage-3 pattern): item 1 to
"こども・子育て", item 2 to "教育", item 3 to "人材活躍・共生"
and "健康・医療・福祉", item 4 to "インフラ・県土強靭化",
item 5 to "まちづくり・交通", and item 6 to "環境" and
"農林水産". The digital-administration aspect of item 6 has
no corresponding policy field among the twelve and stays
unlinked with the reason recorded; the culture/sports,
startup, industry/GX, and tourism fields have no bulletin
counterpart. The panel is image-only (the text layer carries
only the bulletin's statutory note), so the texts were
transcribed from renderings (full page at 150 dpi, the panel
at 300 dpi) with collation. The review and promotion judgement
rests on the owner's 2026-11-15 delegation to Muse and is
not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-160008"
TERM_ID = "jp-local-160008-executive-2024-11-09"
BULLETIN_ID = "toyama-pref-governor-election-2024-bulletin"
REVIEW_ID = "manifesto-review-jp-local-160008-2024"
SEARCH_ID = "manifesto-source-search-toyama-pref-2024"
SHA256 = "907b8e581eb27f9746e708cfe851ce782733bc2f8af40d3b7acf15a62ba7ee39"
BULLETIN_URL = "https://www.pref.toyama.jp/documents/13804/2024_toyamakenchiji.pdf"

# The six registered units of Governor Nitta's panel in the
# official 2024 election bulletin (page 1, left half), in panel
# order: the two numbered items of the "未来に向けた人づくり
# 「八策」" group, that group's "その他の主な" box, then the
# same for the "新しい社会経済システム「八策」" group. Layout
# marks (the item numbers, the check marks, and the boxed
# priority labels) are not part of the texts; the slash
# separators of the "その他の主な" boxes are rendered as line
# breaks and the trailing "など" is kept as printed. Any
# wording drift against the bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "こどもまんなか社会の実現\n"
    "「こどもまんなか条例（仮称）」を制定",
    "教育改革\n"
    "誰一人取り残さず、全てのこどもに学ぶ場所と居る場所を確保する",
    "その他の主な「未来に向けた人づくり・八策」\n"
    "新しい経済を支える人材を育成\n"
    "医療・福祉人材の確保を強化\n"
    "在留外国人との共生社会を実現するための条例（仮称）を制定 など",
    "インフラ・県土強靭化\n"
    "能登半島地震で被災した方々に対する継続支援の実施",
    "まちづくり・公共交通\n"
    "北陸新幹線の大阪までの早期開業の推進",
    "その他の主な「新しい社会経済システム・八策」\n"
    "「デジタルによる変革推進条例」に基づく行政サービスの向上\n"
    "富山県カーボンニュートラル戦略の着実な達成\n"
    "水田フル活用と高収益作物生産の振興 など",
]

EXPECTED_POLICY_AREAS = [
    "childcare_and_childrearing",
    "education_and_human_development",
    "education_and_human_development",
    "safety_and_disaster_prevention",
    "transport_infrastructure",
    "industry_and_economy",
]

PROJECT_PREFIX = "jp-local-160008-project-2025-"

# Inferred promise -> project links (no official mapping has
# been published). Every promise is linked; the
# digital-administration aspect of item 6 has no policy field
# and stays unlinked at the aspect level.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [PROJECT_PREFIX + "children-and-childcare"],
    [PROJECT_PREFIX + "education"],
    [
        PROJECT_PREFIX + "talent-and-coexistence",
        PROJECT_PREFIX + "health-medical-welfare",
    ],
    [PROJECT_PREFIX + "infrastructure-and-resilience"],
    [PROJECT_PREFIX + "community-and-transport"],
    [
        PROJECT_PREFIX + "environment",
        PROJECT_PREFIX + "agriculture-forestry-fisheries",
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


def test_all_6_units_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 7)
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
            "選挙公報（全2ページ）・1ページ目・左半分の新田八朗候補欄"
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


def test_achievements_slogan_and_other_candidate_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "90.9%",
        "大学発スタートアップの増加率全国1位",
        "移住者数は過去最高の966人",
        "改革前進",
        "あなたと創る、ワクワク富山",
        "ひゃくづか",
        "百塚",
        "学校給食の無償化",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_priority_labels_recorded_outside_original_texts() -> None:
    # The boxed priority labels are layout elements: they are
    # kept out of the original texts but recorded in the
    # source locations and extraction notes.
    items = records()
    for record, label in zip(
        items, ["最重要", "重要", None, "最重要", "経済発展", None], strict=True
    ):
        if label is not None:
            assert f"優先ラベル「{label}」" in record["source_location"]
            assert f"優先ラベル「{label}」" in record["extraction_note"]


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2024-11-09, but no official progress
    # evaluation of the individual bulletin items has been
    # published (the comprehensive plan's policy evaluation
    # addresses the plan's fields and indicators, and its first
    # evaluation is unpublished), so every record stays
    # not_assessable.
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_fields_bidirectionally() -> None:
    # Stage 2 (PR #1234) registered the comprehensive plan's
    # twelve policy fields as projects before stage 3, so the
    # links were made at registration time: all six promises
    # link to eight projects, inferred from the item and field
    # wording (the Ibaraki stage-3 pattern). No official
    # promise<->project mapping has been published. The
    # digital-administration aspect of item 6 has no field and
    # stays unlinked with the reason recorded.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/toyama-prefecture/projects.json")
    }
    assert len(projects) == 12
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定である" in record["extraction_note"]
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
    assert "その側面は未接続とした" in items[5]["extraction_note"]
    # The fields with no bulletin counterpart stay unlinked.
    for slug in ("culture-and-sports", "startup", "industry-and-gx", "tourism"):
        assert projects[PROJECT_PREFIX + slug]["related_promise_ids"] == []
    # Item 3 and item 6 each feed two fields.
    assert projects[PROJECT_PREFIX + "talent-and-coexistence"][
        "related_promise_ids"
    ] == [items[2]["id"]]
    assert projects[PROJECT_PREFIX + "environment"]["related_promise_ids"] == [
        items[5]["id"]
    ]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-toyama-pref-2024-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert search["nonexistence_claim"] is False
    assert "段階3（2026年12月2日）" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-toyama-pref-2024"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    found_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "manifesto_source_ids_found"
    )
    assert SHA256 in found_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "新田 八朗"
    assert review["promise_records_created"] == 6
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
    assert packet["id"] == "evidence-toyama-pref-2024-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The unlinked digital aspect and fields stay tracked as
    # an open question.
    assert any("未接続" in question for question in packet["open_questions"])

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]
    assert BULLETIN_ID in terms[TERM_ID]["sources"]


def test_bulletin_source_registered_from_the_official_pdf() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.104.0"
    assert len(catalog["records"]) == 452
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "富山県選挙管理委員会"
    assert "907b8e58" in source["notes"]
