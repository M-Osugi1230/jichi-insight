"""Issue #1284: Mie governor promises (cluster 30, stage 3).

The source is the official 2025 Mie gubernatorial election
bulletin: a single four-page PDF published on the prefectural
election commission's candidate-information page, located and
registered at stage 1 and retrieved again at stage 3
(3,771,963 bytes, SHA-256 4b6cdbd353566e14c3b63bc8cbf3bb422
805a3286fd66659fbf54a2a7aee217f, byte-identical to the
stage-1 record). The PDF carries all three candidates'
panels: Ito Masashi on page 1, Governor Ichimi Katsuyuki on
page 2 and Ishikawa Tsuyoshi on page 3; page 4 is the back
cover with no candidate panel. Governor Ichimi's panel
carries the headline "県民の命を守り 三重の未来を拓く", the
vertical slogan "ひたむきに ふるさと三重のために", a
statement on his first term (about three years and eleven
months) and his resolve, the "今後4年間で実現する三重のすがた
（主なもの）2025〜" section with eight numbered items (items
1-2 under part I "県民の命と尊厳を守る", items 3-8 under
part II "三重の未来を拓く"; each item is a heading plus
sub-headings and bullet points), and the candidate name,
photograph, profile and website notice. The registration
unit follows the bulletin's own structure: each of the eight
items is one record with its heading and body transcribed
together (the Miyagi / Fukui / Nagano heading-plus-body
precedents) -- eight records in total. The headline, slogan,
first-term statement, name, photograph, profile and website
notice are stances or apparatus, not itemised promises, and
the other candidates' panels are out of scope. The bulletin
prints the candidates' submitted manuscripts as-is, so this
PDF is the visual (printed) version itself; it is an image
PDF with no text layer, so the texts were transcribed from
rendered images with the bullets' line wraps joined. Item
5's rideshare bullet prints a numeric expansion (nine
municipalities to fifteen or more), recorded in that
record's target field, but every item as a whole is a
directional commitment (the Kumamoto mayor / Aomori governor
precedents of a target recorded alongside a directional
commitment). The term started on 2025-09-13, but no official
progress evaluation of the individual bulletin items has
been published (the prefecture's FY2026 report grades the
plan's measures, not the bulletin items), so every record is
not_assessable (the Fukui governor / Ishikawa governor /
Toyama governor / Nagano governor precedents). Stage 2
(PR #1293) had already registered the plan's fifty-six
measures as projects, so the eight promises were linked to
twenty-five projects bidirectionally, as inferred links from
the item and measure wording (the Ishikawa / Nagano stage-3
pattern) -- twenty-eight pairs in total. Item 8 (the
round-table dialogues for hearing residents' opinions) has
no corresponding measure and stays unlinked, as does item
5's construction-industry wording in that part; thirty-one
measures have no bulletin counterpart. The review and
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

MUNICIPALITY_ID = "jp-local-240001"
TERM_ID = "jp-local-240001-executive-2025-09-13"
BULLETIN_ID = "mie-pref-governor-election-2025-bulletin"
REVIEW_ID = "manifesto-review-jp-local-240001-2025"
SEARCH_ID = "manifesto-source-search-mie-pref-2025"
SHA256 = "4b6cdbd353566e14c3b63bc8cbf3bb422805a3286fd66659fbf54a2a7aee217f"
BULLETIN_URL = "https://www.pref.mie.lg.jp/common/content/001213831.pdf"

# The eight numbered items of Governor Ichimi's panel, in
# panel order, transcribed from the rendered image of the
# bulletin PDF with the bullets' line wraps joined. Any
# wording drift against the PDF must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "全ての県民の命を守る三重\n"
    "1.防災\n"
    "○災害関連死を防ぐための市町避難所のプライバシー確保・滞在性向上"
    "（「防災・減災総合補助金」の拡充）　等\n"
    "2.医療・介護\n"
    "○地域医療を守る観点から、医師、看護師、薬剤師、介護士確保のための計画を見直し、"
    "地域偏在の是正も含めた施策を推進\n"
    "○口腔衛生を推進するため、歯科診療車両も活用しつつ、在宅医療体制を整備　等",
    "子ども第一の三重\n"
    "1.子ども施策\n"
    "○「みえ子ども・子育て応援総合補助金」による好事例の横展開の実施と支援の強化"
    "（保育士確保策の支援）\n"
    "○5歳児検診又はこれに相当する検診の実施のための市町の支援\n"
    "○学校給食における地産地消実施のための支援　等\n"
    "2.教育\n"
    "○「いじめ対策」のための「学校ADR（裁判手続きによらない紛争解決手続）」の設置　等",
    "産業で発展する三重\n"
    "○米国関税措置等の状況変化に対応するための中小企業支援策の実施\n"
    "○「新みえゼロエミッション化計画（洋上風力発電ウインドファームの"
    "フィージビリティスタディ、ペロブスカイト発電の社会実装等）」の着実な推進\n"
    "○「三重の未来農業ビジョン（仮称）」の策定に向けた農業懇話会での議論の実施"
    "（米づくり、伊勢茶、柑橘、畜産、園芸作物等）\n"
    "○気候変動に対応した「美し海 水産ビジョン（仮称）」の策定　等",
    "観光立県を実現する三重\n"
    "○データに基づいた「インバウンド誘客計画（仮称）」の策定\n"
    "○観光インフラ整備の一層の推進（観光地の整備、宿泊施設の整備と高付加価値化、"
    "2次交通の整備）等",
    "公共交通・社会資本の充実を目指す三重\n"
    "○災害から県民を守り、産業・観光の振興にも寄与する社会資本整備の確実な推進と"
    "そのための地域建設産業の対応力の強化\n"
    "○高齢者や学生の移動を支援する県内公共ライドシェアの展開"
    "（9自治体→15以上の自治体）　等",
    "住みやすく、にぎわいのある三重\n"
    "○県民の尊厳を守るための実効性を伴った「カスタマーハラスメント防止条例」を制定\n"
    "○県内外の企業と連携し、子ども達のための県内での美術品の展示を実施\n"
    "○障がい者スポーツの普及を一層推進するとともに、県民の健康づくりを推進することにも"
    "資するスポーツの振興、競技力の向上の推進　等",
    "人口減少に挑み続ける三重\n"
    "○「ジェンダーギャップ解消基本戦略（仮称）」を策定し、ジェンダーギャップ解消施策を推進\n"
    "○三重県を県外等から応援する「三重県サポーター（仮称）」登録制度を発足させ、"
    "副業等による各自治体の支援を充実するとともに、都市部における移住セミナーを開催　等",
    "主権者である県民本位の行政サービスが提供される三重\n"
    "○県民の意見を聴くための円卓対話の引き続きの実施　等",
]

EXPECTED_POLICY_AREAS = [
    "health_welfare_and_community",
    "childcare_and_childrearing",
    "industry_and_economy",
    "urban_development_and_tourism",
    "transport_infrastructure",
    "health_welfare_and_community",
    "universal_city_and_inclusion",
    "fiscal_administrative_reform",
]

PROJECT_PREFIX = "jp-local-240001-project-2022-"

# Inferred promise -> project links (no official mapping has
# been published). Item 8 has no corresponding measure and
# stays unlinked; item 5's construction-industry wording has
# no corresponding measure either and stays unlinked in that
# part.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [
        PROJECT_PREFIX + "disaster-response-capacity",
        PROJECT_PREFIX + "community-disaster-resilience",
        PROJECT_PREFIX + "regional-medical-system",
        PROJECT_PREFIX + "long-term-care-foundation",
        PROJECT_PREFIX + "health-promotion",
    ],
    [
        PROJECT_PREFIX + "child-rich-environment",
        PROJECT_PREFIX + "early-childhood-education-care",
        PROJECT_PREFIX + "agriculture-promotion",
        PROJECT_PREFIX + "bullying-free-learning",
        PROJECT_PREFIX + "secure-learning-for-all",
    ],
    [
        PROJECT_PREFIX + "sme-promotion",
        PROJECT_PREFIX + "decarbonized-society",
        PROJECT_PREFIX + "agriculture-promotion",
        PROJECT_PREFIX + "fisheries-promotion",
    ],
    [
        PROJECT_PREFIX + "strategic-tourism-attraction",
        PROJECT_PREFIX + "sustainable-tourism-destinations",
        PROJECT_PREFIX + "public-transport",
    ],
    [
        PROJECT_PREFIX + "disaster-resilient-land",
        PROJECT_PREFIX + "roads-ports-infrastructure",
        PROJECT_PREFIX + "public-transport",
    ],
    [
        PROJECT_PREFIX + "human-rights-society",
        PROJECT_PREFIX + "culture-lifelong-learning",
        PROJECT_PREFIX + "community-and-para-sports",
        PROJECT_PREFIX + "competitive-sports",
        PROJECT_PREFIX + "health-promotion",
    ],
    [
        PROJECT_PREFIX + "diversity-womens-advancement",
        PROJECT_PREFIX + "migration-promotion",
        PROJECT_PREFIX + "municipal-collaboration-regional-revitalization",
    ],
    [],
]

UNLINKED_PROJECT_SLUGS = [
    "infectious-disease-control",
    "crime-safe-community",
    "traffic-safety",
    "consumer-safety",
    "food-safety-hygiene",
    "circular-society",
    "natural-environment",
    "living-environment",
    "mie-appeal-communication",
    "forestry-promotion",
    "farming-mountain-fishing-villages",
    "manufacturing-industry",
    "business-attraction-reinvestment",
    "international-expansion",
    "youth-employment-retention",
    "diverse-flexible-workstyles",
    "southern-region-revitalization",
    "higashi-kishu-revitalization",
    "societal-dx",
    "administrative-dx",
    "safe-comfortable-housing-towns",
    "stable-water-supply-land-use",
    "multicultural-coexistence",
    "community-welfare",
    "disability-welfare",
    "foundational-skills",
    "future-creating-skills",
    "special-needs-education",
    "learning-environment",
    "child-abuse-prevention-social-care",
    "marriage-pregnancy-childbirth-support",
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


def test_all_8_units_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 9)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith("選挙公報（県選管の候補者情報")
        assert "「今後4年間で実現する三重のすがた（主なもの）2025〜」の項目" in (
            record["source_location"]
        )


def test_transcription_from_rendered_image() -> None:
    # The bulletin is an image PDF with no text layer; the
    # original texts were transcribed from the rendered image
    # and the bullets' line wraps joined.
    for record in records():
        assert "画像PDFでテキスト層を持たないため" in record["extraction_note"]
        assert "描画画像から転記し" in record["extraction_note"]


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_targets_deadlines_and_funding() -> None:
    items = records()
    for record in items:
        assert record["baseline"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"
    # Only item 5's rideshare bullet prints a numeric target.
    assert [record["target"] for record in items] == [
        None,
        None,
        None,
        None,
        "県内公共ライドシェアの展開（9自治体→15以上の自治体）",
        None,
        None,
        None,
    ]


def test_headline_statement_and_other_candidates_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "県民の命を守り",  # headline (the section heading is not an item)
        "ひたむきに",  # vertical slogan
        "約3年11ヵ月",  # first-term statement
        "同胞",  # first-term statement
        "伊藤",  # another candidate's panel (page 1)
        "石川",  # another candidate's panel (page 3)
        "減税",  # another candidate's item wording
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2025-09-13, but no official progress
    # evaluation of the individual bulletin items has been
    # published (the prefecture's FY2026 report grades the
    # plan's measures), so every record stays not_assessable.
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_measures_bidirectionally() -> None:
    # Stage 2 (PR #1293) registered the plan's fifty-six
    # measures as projects before stage 3, so the links were
    # made at registration time: eight promises link to
    # twenty-five projects (twenty-eight pairs), inferred from
    # the item and measure wording (the Ishikawa / Nagano
    # stage-3 pattern). No official promise<->project mapping
    # has been published.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/mie-prefecture/projects.json")
    }
    assert len(projects) == 56
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
    assert total_pairs == 28
    for record in items[:7]:
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定である" in record["extraction_note"]
    # Item 8 (round-table dialogues) has no corresponding
    # measure and stays unlinked; so does item 5's
    # construction-industry wording in that part.
    assert items[7]["related_project_ids"] == []
    assert "計画接続を行っていない" in items[7]["extraction_note"]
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
            "evidence-mie-pref-2025-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert "段階3（Issue #1284）で2026年12月6日に完了" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]
    assert all(
        "公約を抽出・登録する" not in action for action in search["next_actions"]
    )

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-mie-pref-2025"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1284）で2026年12月6日に完了" in result_claim["statement"]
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
    assert review["candidate_name"] == "一見 勝之"
    assert review["promise_records_created"] == 8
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
    assert packet["id"] == "evidence-mie-pref-2025-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The unlinked item and wording stay tracked as an open
    # question.
    assert any("未接続" in question for question in packet["open_questions"])

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]
    assert BULLETIN_ID in terms[TERM_ID]["sources"]


def test_bulletin_source_registered_from_the_official_pdf() -> None:
    # The bulletin source was registered at stage 1; stage 3
    # adds no catalog record (the shared ledger stays at 394).
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.111.0"
    assert len(catalog["records"]) == 494
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "三重県選挙管理委員会"
    assert "4b6cdbd3" in source["notes"]
