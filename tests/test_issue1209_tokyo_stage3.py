"""Issue #1209: Tokyo governor promises (cluster 26, stage 3).

The source is the official 2024 Tokyo gubernatorial election
bulletin itself (14 pages in four PDFs), extant on the
metropolitan election commission's previous-bulletin page and
registered in stage 1 with the four files' SHA-256 digests;
the stage-3 retrieval was hash-checked against the stage-1
record (all four digests matched). Governor Koike's panel
occupies the lower band of page 3 of the first file: the
headline "これからも、都民のために。都民とともに。", her name
heading with photo and career summary at the right end, the
"東京大改革3.0" round badge and a handwritten message below
it, an achievements box at the lower left (the header
"政策目標139項目／164項目中 9割超推進!!" and three
check-marked past results), and three policy blocks with
black round labels (セーフシティ / ダイバーシティ /
スマートシティ), each a heading plus leaf-marked items (4, 4
and 5 items). The registration unit follows the bulletin's
own structure: each labelled block is one record with its
heading and items transcribed together (the Ibaraki
numbered-box / Kochi numbered-pillar precedents) -- three
records in total. The headline is a slogan and is not a
record; the achievements box presents past results, not
future promises, and is not a record (the Ibaraki
achievement-panel precedent); the badge, the handwritten
message, the name heading, the photo, the career summary,
and the official-site pointer are not records. No block
states a numeric target, a deadline, or a funding method
(the "900万人" in the Safe City block is a population
descriptor), so every record is a directional commitment.
The term started on 2024-07-31, but no official progress
evaluation of the individual bulletin blocks has been
published, so every record is not_assessable (the Takamatsu
mayor / Kochi governor precedents). Stage 2 registered the
2050 Tokyo Strategy's 100 policies, so the three promises
are linked bidirectionally to the 23 policies whose wording
corresponds to the block items, as inferred links (the
Ibaraki stage-3 pattern); the price/wage item and the
municipal-grant item of the Smart City block had no
corresponding policy at the target list's policy unit, so
those aspects stay unlinked with the reason recorded. The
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

MUNICIPALITY_ID = "jp-local-130001"
TERM_ID = "jp-local-130001-executive-2024-07-31"
BULLETIN_ID = "tokyo-governor-election-2024-bulletin"
REVIEW_ID = "manifesto-review-jp-local-130001-2024"
SEARCH_ID = "manifesto-source-search-tokyo-governor-2024"

# The three registered units of Governor Koike's panel in the
# official 2024 election bulletin (first file, page 3), in
# panel order: each labelled block with its heading and
# leaf-marked items transcribed together. Layout marks (the
# leaf marks) are not part of the texts. Any wording drift
# against the bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "首都防衛 あらゆる危機から もっと！都民の命と生活を守る\n"
    "地震・火災から命を守る木造密集地域の解消促進\n"
    "新たな「調節池」の整備で水害に強いまちづくり\n"
    "災害時、道路を活かし命を守る「無電柱化」の推進\n"
    "900万人が暮らす「マンション防災」の強化",
    "多様なひとが もっと！輝く東京へ\n"
    "保育の第一子無償化など子育て教育施策の無償化と所得制限撤廃を推進\n"
    "海外留学支援や大学給付型奨学金制度など多様な学びとグローバル人材育成を支援\n"
    "特養やグループホームなど介護基盤整備と介護人材の勤務環境をさらに充実\n"
    "どんな人も自分らしく生きるインクルーシブな東京へ",
    "もっと！安心で、活力あふれるまちへ\n"
    "家計を応援する物価高騰対策の推進と賃上げ支援\n"
    "観光・芸術・文化世界一都市の実現\n"
    "世界をリードする脱炭素の取り組みを加速\n"
    "東京のみどりを守り、活かす取り組みの加速\n"
    "多摩地域の給食費補助や医療費助成にも使える「市町村総合交付金」の更なる充実",
]

EXPECTED_POLICY_AREAS = [
    "safety_and_disaster_prevention",
    "universal_city_and_inclusion",
    "urban_development_and_tourism",
]

EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [
        "storm-flood-measures",
        "collapse-resistant-city",
        "fire-resistant-city",
        "utility-pole-free",
        "community-disaster-capacity",
    ],
    [
        "childrearing-environment",
        "global-talent-education",
        "long-term-care",
        "human-rights",
        "disability-inclusion",
        "multicultural-coexistence",
    ],
    [
        "tourism-development",
        "arts-culture-city",
        "green-preservation",
        "green-utilization",
        "renewable-energy-mainstream",
        "energy-efficiency",
        "zero-emission-mobility",
        "hydrogen-energy",
        "gx-foundation",
        "circular-economy",
        "fluorocarbon-measures",
        "metropolitan-government-leadership",
    ],
]

PROJECT_PREFIX = "jp-local-130001-project-2025-"
SHA256_FILE1 = "66aacc91e58864c40cef20bc532a39314b409091dbfae899763bb0eaa8532262"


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


def test_all_3_blocks_registered_verbatim_in_panel_order() -> None:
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
            "選挙公報（全14ページ・4ファイル）・第1ファイル3ページ目"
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


def test_headline_achievements_badge_message_and_profile_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "これからも、都民のために",
        "政策目標139項目",
        "首都直下地震の被害想定",
        "知事給与を半減",
        "借金を都民1人あたり",
        "東京大改革3.0",
        "東京の進化を止めないため",
        "カイロ大学",
        "yuriko.or.jp",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2024-07-31, but no official progress
    # evaluation of the individual bulletin blocks has been
    # published, so every record stays not_assessable (the
    # Takamatsu mayor / Kochi governor precedents).
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_strategy_wording_bidirectionally() -> None:
    # Stage 2 (PR #1217) registered the 2050 Tokyo Strategy's
    # 100 policies before stage 3, so the links were made at
    # registration: 23 policies are linked from exactly one
    # promise each, inferred from the block items' wording
    # (the Ibaraki stage-3 pattern). No official
    # promise<->project mapping has been published.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/tokyo-prefecture/projects.json")
    }
    assert len(projects) == 100
    linked: list[str] = []
    for record, slugs in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        expected_ids = [PROJECT_PREFIX + slug for slug in slugs]
        assert record["related_project_ids"] == expected_ids
        assert "接続は推定である" in record["extraction_note"]
        for project_id in expected_ids:
            assert projects[project_id]["related_promise_ids"] == [record["id"]]
            linked.append(project_id)
    assert len(linked) == 23
    assert len(set(linked)) == 23
    # The Smart City block's price/wage and municipal-grant
    # items had no corresponding policy at the target list's
    # policy unit, so those aspects stay unlinked and the
    # reason is recorded on the promise itself.
    assert "接続していない" in items[2]["extraction_note"]
    unlinked = [p for p in projects.values() if not p["related_promise_ids"]]
    assert len(unlinked) == 77


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-tokyo-governor-2024-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256_FILE1 in provenance["statement"]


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
    assert "段階3（Issue #1209）で2026年12月2日に完了" in search["review_note"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "小池 百合子"
    assert review["promise_records_created"] == 3
    assert review["review_status"] == "reviewed"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]
    assert "双方向接続した" in review["review_note"]
    # The achievements box was excluded as past results, not
    # future promises (the Ibaraki achievement-panel
    # precedent), and the exclusion is on the record.
    assert "実績欄の3件は過去の実績の提示" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-tokyo-governor-2024-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    links_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "related_project_ids"
    )
    assert "23件" in links_claim["statement"]
    assert "接続していない" in links_claim["statement"]

    # The term was registered in stage 1 with the bulletin
    # already connected as its manifesto source.
    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]


def test_bulletin_source_record_points_at_the_official_landing_page() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == (
        "https://www.senkyo.metro.tokyo.lg.jp/election/senkyo-kouhou/tochiji-kouhou"
    )
    assert source["organization"] == "東京都選挙管理委員会"
    for digest_prefix in ("66aacc91", "efe928bd", "cdde7c31", "aa343ee1"):
        assert digest_prefix in source["notes"]
