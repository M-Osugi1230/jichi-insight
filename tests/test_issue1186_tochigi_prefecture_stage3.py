"""Issue #1186: Tochigi governor promises (cluster 25, stage 3).

The source is the official 2024 Tochigi gubernatorial election
bulletin itself (two pages), extant on the prefectural election
commission's special election site and registered in stage 1
(3,556,528 bytes, SHA-256
a9278043346394a8031e5fe5d241f87ee31a63ed2571c0e11ddcc35a9157e5a8;
the stage-3 retrieval was hash-checked against the stage-1
record). Governor Fukuda's panel occupies the upper band of
page 1: the headline "未来への投資" with the subtitle
"〜共に創る とちぎの明日〜", his name heading with photo
(無所属, born 1953-05-21) at the right end, the five numbered
pillars (1 「人への投資」と少子化トレンドの反転 /
2 「女性・若者の活躍」を全力応援 / 3 「健康・安心なとちぎ」の実現 /
4 「稼ぐ力」を伸ばして更なる「豊かな県」へ /
5 「X（トランスフォーメーション）」で「とちぎの未来創造」, each a
heading plus one body paragraph, in vertical columns running
right to left), and the campaign office contact block below.
The registration unit follows the bulletin's own structure:
each numbered pillar is one record with its heading and body
transcribed together (the Kochi numbered-pillar / Iwate
theme-block precedents) -- five records in total. The headline
is a slogan and is not a record; the name heading, the photo,
the profile, and the office contact block are not records.
No pillar states a numeric target, a deadline, or a funding
method, so every record is a directional commitment. The
term started on 2024-12-09, but no official progress
evaluation of the individual bulletin items has been
published, so every record is not_assessable (the Takamatsu
mayor / Kochi governor precedents). At the stage-3
registration itself no project links were made because
Tochigi's stage 2 (plan item registration) was still
outstanding; after stage 2 registered the plan's fifteen
projects, a follow-up change linked every project to one of
the five promises bidirectionally, as inferred links from the
pillar / strategy wording (the Ibaraki stage-3 pattern). The
panel is image-only, so the
texts were transcribed from renderings (full page at 200 dpi,
the panel at 400 dpi) with collation. The review and
promotion judgement rests on the owner's 2026-11-15
delegation to Muse and is not recorded as the owner's own
review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-090000"
TERM_ID = "jp-local-090000-executive-2024-12-09"
BULLETIN_ID = "tochigi-pref-governor-election-2024-bulletin"
REVIEW_ID = "manifesto-review-jp-local-090000-2024"
SEARCH_ID = "manifesto-source-search-tochigi-pref-2024"

# The five registered units of Governor Fukuda's panel in the
# official 2024 election bulletin (page 1), in panel order:
# each numbered pillar with its heading and body paragraph
# transcribed together. Layout marks (the item numbers) are
# not part of the texts. Any wording drift against the
# bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "「人への投資」と少子化トレンドの反転\n"
    "「人への投資」を積極的に行い、「なりたい自分になれる」教育環境の整備を進めます。"
    "さらに、結婚、妊娠・出産、子育てまで切れ目ない支援による人口減少対策を展開し、"
    "すべての人が輝く「人づくりとちぎ」を目指します。",
    "「女性・若者の活躍」を全力応援\n"
    "G7男女共同参画・女性活躍担当大臣会合の成果を活かし、男女が共に輝ける社会づくりを進めるとともに、"
    "地域課題の解決に取り組む若者をサポートするなど、「女性・若者活躍とちぎ」を全力で推進します。",
    "「健康・安心なとちぎ」の実現\n"
    "新型コロナウイルス対策の経験を踏まえ、医療・福祉の体制を整備します。"
    "併せて、防災・減災対策や暮らしの安全を推進し、「健康・安心なとちぎ」を実現します。",
    "「稼ぐ力」を伸ばして更なる「豊かな県」へ\n"
    "先端産業の企業誘致、農林業の成長産業化、インバウンドなどの観光誘客に取り組むことで、"
    "「稼ぐ力」を伸ばし、一人ひとりが豊かさを実感できる、更なる「豊かなとちぎ」を目指します。",
    "「X（トランスフォーメーション）」で「とちぎの未来創造」\n"
    "デジタル・グリーン（環境）・ローカル（地域）、3つの分野で「変革」を推し進め、"
    "持続可能な明日につながる「未来創造とちぎ」を実現します。",
]

EXPECTED_POLICY_AREAS = [
    "childcare_and_childrearing",
    "universal_city_and_inclusion",
    "health_welfare_and_safety",
    "industry_and_economy",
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


def test_all_5_units_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 6)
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


def test_headline_profile_and_office_contact_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "未来への投資",
        "共に創る",
        "福田とみかず選挙事務所",
        "戸祭町",
        "針川さくま",
        "冷たい県政チェンジ",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2024-12-09, but no official progress
    # evaluation of the individual bulletin items has been
    # published, so every record stays not_assessable (the
    # Takamatsu mayor / Kochi governor precedents).
    for record in records():
        assert record["progress_state"] == "not_assessable"


EXPECTED_PROJECT_LINKS: list[tuple[list[str], list[str]]] = [
    (
        ["kodomo-gyutto-tochigi", "future-talent-education"],
        ["重点戦略1「人づくり戦略」", "重点戦略1「人づくり戦略」"],
    ),
    (
        ["women-youth-activity"],
        ["重点戦略1「人づくり戦略」"],
    ),
    (
        [
            "healthy-longevity",
            "medical-care-community",
            "inclusive-community",
            "crisis-disaster-management",
            "safe-land-infrastructure",
            "community-safety",
        ],
        [
            "重点戦略3「健康・共生戦略」",
            "重点戦略3「健康・共生戦略」",
            "重点戦略3「健康・共生戦略」",
            "重点戦略4「安全・安心戦略」",
            "重点戦略4「安全・安心戦略」",
            "重点戦略4「安全・安心戦略」",
        ],
    ),
    (
        [
            "industry-creation-growth",
            "agriculture-forestry-vitality",
            "tourism-international-strategy",
        ],
        ["重点戦略2「産業成長戦略」"] * 3,
    ),
    (
        [
            "hometown-charm-creation",
            "smart-livable-town",
            "environment-next-generation",
        ],
        ["重点戦略5「地域・環境戦略」"] * 3,
    ),
]

PROJECT_PREFIX = "jp-local-090000-project-2026-"


def test_project_links_follow_the_plan_strategies_bidirectionally() -> None:
    # Stage 2 (PR #1199) registered the 新とちぎ未来創造プラン
    # projects after stage 3, so the links were added as a
    # follow-up: every one of the fifteen projects is linked
    # from exactly one promise, inferred from the pillar and
    # strategy wording (the Ibaraki stage-3 pattern). No
    # official promise<->project mapping has been published.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/tochigi-prefecture/projects.json")
    }
    assert len(projects) == 15
    linked: list[str] = []
    for record, (slugs, strategies) in zip(
        items, EXPECTED_PROJECT_LINKS, strict=True
    ):
        expected_ids = [PROJECT_PREFIX + slug for slug in slugs]
        assert record["related_project_ids"] == expected_ids
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定である" in record["extraction_note"]
        for project_id, strategy in zip(expected_ids, strategies, strict=True):
            assert projects[project_id]["related_promise_ids"] == [record["id"]]
            assert projects[project_id]["parent_policy"] == strategy
            linked.append(project_id)
    assert sorted(linked) == sorted(projects)


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-tochigi-pref-2024-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert "a9278043346394a8031e5fe5d241f87ee31a63ed2571c0e11ddcc35a9157e5a8" in (
            provenance["statement"]
        )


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
    assert "段階3（Issue #1186）で2026年12月1日に完了" in search["review_note"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "福田 富一"
    assert review["promise_records_created"] == 5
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
    assert packet["id"] == "evidence-tochigi-pref-2024-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The stage-2 open question was resolved by the follow-up
    # bidirectional linking of all fifteen projects.
    assert all("段階2" not in question for question in packet["open_questions"])
    assert "双方向接続を追加した" in review["review_note"]

    # The term was registered in stage 1 with the bulletin
    # already connected as its manifesto source.
    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]


def test_bulletin_source_record_points_at_the_official_pdf() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == (
        "https://www.pref.tochigi.lg.jp/senkyo/r06chiji/kouho/chijikouhou.pdf"
    )
    assert source["organization"] == "栃木県選挙管理委員会"
    assert "a9278043" in source["notes"]
