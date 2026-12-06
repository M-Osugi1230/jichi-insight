"""Issue #1265: Nagano governor promises (cluster 29, stage 3).

The source is the official 2026 Nagano gubernatorial election
bulletin: a single two-page PDF published on the prefectural
election commission's special election site (candidate
information page), located and registered at stage 1 and
retrieved again at stage 3 (1,870,217 bytes, SHA-256
5c737f1726053e75ca36b4f0d27dbc23b48c26e7bb41eb862a61d7722
f41840d, byte-identical to the stage-1 record). Both
candidates' panels are printed on page 1 and page 2 carries
voting information only. Governor Abe's panel carries the
headline "ともに創る、希望と安心。", a subtitle, the vertical
slogan "暮らしを守り、未来に投資する。", the "7つの未来
信州2030ビジョン" section with seven numbered items (each a
heading ending in "への投資" plus a body), a closing
statement, and the candidate name, photograph and website
notice. The registration unit follows the bulletin's own
structure: each of the seven items is one record with its
heading and body transcribed together (the Miyagi / Fukui
heading-plus-body precedents) -- seven records in total. The
headline, subtitle, slogan and closing statement are stances,
not itemised promises, and the name, photograph and website
notice are not records either. The bulletin prints the
candidates' submitted manuscripts as-is, so this PDF is the
visual (printed) version itself; it is an image PDF with no
text layer, so the texts were transcribed from rendered
images with the bodies' line wraps joined. No item states a
numeric target, a deadline, or a funding method, so every
record is a directional commitment. The term started on
2026-09-01, but no official progress evaluation of the
individual bulletin items has been published (the
prefecture's FY2026 policy evaluation grades the plan's
achievement targets, not the bulletin items), so every record
is not_assessable (the Fukui governor / Ishikawa governor /
Toyama governor precedents). Stage 2 (PR #1274) had already
registered the plan's thirty-four measures as projects, so
the seven promises were linked to nineteen projects
bidirectionally, as inferred links from the item and measure
wording (the Ishikawa stage-3 pattern): item 1 to "一人ひとりが
自分にとっての幸せを実現できる学びの推進", "一人の子どもも
取り残されない「多様性を包み込む」学びの環境の創出" and
"学びの共創による地域づくりの推進と生涯を通じた多様な学びの
創造", item 2 to "成長産業の創出・振興", "稼ぐ力とブランド力の
向上" and "産業人材の育成・確保", item 3 to "年齢、性別、国籍、
障がいの有無や経済状況等が障壁とならない公正な社会の創出",
"女性が自分らしく輝ける環境づくり", "高齢者の活躍の支援" and
"子ども・若者が夢を持てる社会の創造", item 4 to "充実した
医療・介護提供体制の構築", "公共交通の充実をはじめ移動の
利便性・快適性の向上" and "災害に強い県づくりの推進", item 5
to "成長産業の創出・振興", "人と自然が共生する社会の実現" and
"地域活力の維持・発展" (the plan carries agriculture and
forestry targets inside "成長産業の創出・振興"; item 5's
culture-and-landscape wording has no corresponding measure
and stays unlinked in that part), item 6 to "持続可能な脱炭素
社会の創出" and "人と自然が共生する社会の実現", and item 7 to
"文化芸術の振興と文化芸術の力の様々な分野への活用", "「信州
やまなみ国スポ・全障スポ」の開催を契機としたスポーツ振興の
推進" and "世界水準の山岳高原観光地づくりの推進" -- twenty-one
pairs in total. Fifteen measures have no bulletin
counterpart. The review and promotion judgement rests on the
owner's 2026-11-15 delegation to Muse and is not recorded as
the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-200000"
TERM_ID = "jp-local-200000-executive-2026-09-01"
BULLETIN_ID = "nagano-pref-governor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-200000-2026"
SEARCH_ID = "manifesto-source-search-nagano-pref-2026"
SHA256 = "5c737f1726053e75ca36b4f0d27dbc23b48c26e7bb41eb862a61d7722f41840d"
BULLETIN_URL = (
    "https://www.pref.nagano.lg.jp/senkan/chiji2026/documents/kouhou_chiji.pdf"
)

# The seven numbered items of Governor Abe's panel, in panel
# order, transcribed from the rendered image of the bulletin
# PDF with the bodies' line wraps joined. Any wording drift
# against the PDF must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "学びへの投資\n"
    "一人ひとりに合った学びを実現し、子どもから大人まで何度でも挑戦できる信州を目指します。",
    "豊かさへの投資\n"
    "企業が成長し、新たな産業や雇用が生まれる。働く人の賃金が上がり、豊かさを実感できる信州を目指します。",
    "共生への投資\n"
    "一人ひとりが尊重され、力を発揮できる。誰にでも居場所と出番があり、希望を実現できる共生社会を創ります。",
    "安心への投資\n"
    "医療・福祉・交通・防災を強化し、どこに住んでいても安心して暮らし続けられる信州を次世代へつなぎます。",
    "地域への投資\n"
    "農林業が成長産業として発展し、文化や景観、自然が守られる、農山村に誇りと活力がある信州を目指します。",
    "地球への投資\n"
    "気候変動対策やゼロカーボン社会の実現を先導し、自然環境の保全と地域の発展を両立させます。",
    "信州の魅力への投資\n"
    "文化芸術やスポーツの振興、国際交流などを通じて地域の価値を磨き、世界から選ばれる信州を目指します。",
]

EXPECTED_POLICY_AREAS = [
    "education_and_human_development",
    "industry_and_economy",
    "universal_city_and_inclusion",
    "health_welfare_and_community",
    "industry_and_economy",
    "environment_and_climate",
    "urban_development_and_tourism",
]

PROJECT_PREFIX = "jp-local-200000-project-2023-"

# Inferred promise -> project links (no official mapping has
# been published). Item 5's culture-and-landscape wording has
# no corresponding measure and stays unlinked in that part.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [
        PROJECT_PREFIX + "self-directed-learning",
        PROJECT_PREFIX + "inclusive-learning",
        PROJECT_PREFIX + "lifelong-learning",
    ],
    [
        PROJECT_PREFIX + "growth-industries",
        PROJECT_PREFIX + "earning-power-brand",
        PROJECT_PREFIX + "industrial-human-resources",
    ],
    [
        PROJECT_PREFIX + "fair-society",
        PROJECT_PREFIX + "women-empowerment",
        PROJECT_PREFIX + "senior-participation",
        PROJECT_PREFIX + "children-youth-dreams",
    ],
    [
        PROJECT_PREFIX + "medical-care-system",
        PROJECT_PREFIX + "public-transport",
        PROJECT_PREFIX + "disaster-resilience",
    ],
    [
        PROJECT_PREFIX + "growth-industries",
        PROJECT_PREFIX + "nature-coexistence",
        PROJECT_PREFIX + "regional-vitality",
    ],
    [
        PROJECT_PREFIX + "decarbonization",
        PROJECT_PREFIX + "nature-coexistence",
    ],
    [
        PROJECT_PREFIX + "culture-arts",
        PROJECT_PREFIX + "sports-promotion",
        PROJECT_PREFIX + "mountain-tourism",
    ],
]

UNLINKED_PROJECT_SLUGS = [
    "living-environment",
    "infrastructure-maintenance",
    "health-promotion",
    "public-safety",
    "circular-economy",
    "local-economic-circulation",
    "construction-workforce",
    "service-industry-vitality",
    "attractive-spaces",
    "digital-living",
    "wide-area-exchange",
    "migration-exchange",
    "marriage-childrearing",
    "work-style-reform",
    "higher-education",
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


def test_all_7_units_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 8)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith("選挙公報（県選管の知事選特設ページ")
        assert "「7つの未来 信州2030ビジョン」の項目" in record["source_location"]


def test_transcription_from_rendered_image() -> None:
    # The bulletin is an image PDF with no text layer; the
    # original texts were transcribed from the rendered image
    # and the bodies' line wraps joined.
    for record in records():
        assert "画像PDFでテキスト層を持たないため" in record["extraction_note"]
        assert "描画画像から転記し" in record["extraction_note"]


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


def test_headline_closing_and_other_candidate_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "ともに創る",  # headline
        "暮らしを守り",  # vertical slogan
        "誠心誠意",  # closing statement
        "信州2030ビジョン",  # section heading itself is not an item
        "たけだ",  # the other candidate's panel is separate
        "チェンジ",  # the other candidate's headline
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2026-09-01, but no official progress
    # evaluation of the individual bulletin items has been
    # published (the prefecture's policy evaluation grades the
    # plan's achievement targets), so every record stays
    # not_assessable.
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_measures_bidirectionally() -> None:
    # Stage 2 (PR #1274) registered the plan's thirty-four
    # measures as projects before stage 3, so the links were
    # made at registration time: seven promises link to
    # nineteen projects (twenty-one pairs), inferred from the
    # item and measure wording (the Ishikawa stage-3 pattern).
    # No official promise<->project mapping has been published.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/nagano-prefecture/projects.json")
    }
    assert len(projects) == 34
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
    assert total_pairs == 21
    for record in items:
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定である" in record["extraction_note"]
    # Item 5's culture-and-landscape wording stays unlinked.
    assert "その部分は未接続である" in items[4]["extraction_note"]
    # The measures with no bulletin counterpart stay unlinked.
    for slug in UNLINKED_PROJECT_SLUGS:
        assert projects[PROJECT_PREFIX + slug]["related_promise_ids"] == []


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-nagano-pref-2026-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert "段階3（Issue #1265）で2026年12月2日に完了" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-nagano-pref-2026"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1265）で2026年12月2日に完了" in result_claim["statement"]
    found_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "manifesto_source_ids_found"
    )
    assert SHA256 in found_claim["statement"]
    assert SHA256 in found_claim["review_note"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "阿部 守一"
    assert review["promise_records_created"] == 7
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
    assert packet["id"] == "evidence-nagano-pref-2026-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The partly unlinked item and measures stay tracked as an
    # open question.
    assert any("未接続" in question for question in packet["open_questions"])

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]
    assert BULLETIN_ID in terms[TERM_ID]["sources"]


def test_bulletin_source_registered_from_the_official_pdf() -> None:
    # The bulletin source was registered at stage 1; stage 3
    # adds no catalog record (shared ledger is at 376 after the city stage 3 added one record).
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.101.0"
    assert len(catalog["records"]) == 416
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "長野県選挙管理委員会"
    assert "5c737f17" in source["notes"]
