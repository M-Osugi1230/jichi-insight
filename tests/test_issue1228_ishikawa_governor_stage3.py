"""Issue #1228: Ishikawa governor promises (cluster 27, stage 3).

The source is the official 2026 Ishikawa gubernatorial election
bulletin itself (four pages), extant on the prefectural election
commission's candidate information page and registered in stage 1
(5,546,230 bytes, SHA-256
d8a5da64f10e96c8b425eddf7d259a7d35dc2b9d355a93b1f5046dcae4a65f43;
the stage-3 retrieval was hash-checked against the stage-1
record). Governor Yamano's panel occupies the whole of page 1:
the headline "まっすぐ県民目線" and an introductory statement at
the top, his name heading with photo at the right end, four
policy groups with icon headings and a "まっすぐ" label (能登の
復興支援に / 豊かな暮らしに / 未来のために / まちづくりに, each
a heading plus three circle-marked items; the first item of the
Noto group is a star-marked emphasis box), a vertical strip
"物価高対策" at the right edge (a heading plus three
circle-marked items in vertical writing), and the band "行政と
民間の経験を武器に、石川に新しい風を吹き込みます" at the bottom
carrying his Kanazawa-mayor and private-sector achievement
lists, three "強み" boxes, and his profile. Page 2 is Candidate
Hase's panel, page 3 Candidate Kuroume's, and page 4 is the
election-day notice only. The registration unit follows the
bulletin's own structure: each policy group and the vertical
strip is one record with its heading and items transcribed
together (the Ibaraki numbered-box / Tokyo labelled-block
precedents) -- five records in total. The headline and the
introductory statement are a slogan and a stance, not records;
the achievement lists present past results, not future
promises, and are not records; the name heading, the photo,
the badge, the strength boxes, the profile, and the LINE
pointer are not records either. No item states a numeric
target or a funding method; the water-charge item of the price
strip prints a period "(6月まで)" without a year, which is kept
as printed in the text with deadline left null, so every
record is a directional commitment. The term started on
2026-03-27, but no official progress evaluation of the
individual bulletin items has been published (the Growth
Strategy's FY2025 implementation status evaluates the
strategy's KPIs, not the bulletin items), so every record is
not_assessable (the Takamatsu mayor / Kochi governor / Gunma
governor precedents). Stage 2 (PR #1237) had already
registered the Growth Strategy's eight strategies as
projects, so the five promises were linked to six strategies
bidirectionally, as inferred links from the item and strategy
wording (the Ibaraki stage-3 pattern): the Noto group to
strategies 6, 3 and 5; the livelihood group to strategy 1,
cross-strategy 1 and strategy 3; the future group to
strategies 5 and 4; the town-building group to strategies 3
and 6; and the price strip to strategies 5 and 1 -- twelve
pairs in total. Strategy 2 (agriculture, forestry and
fisheries) and cross-strategy 2 (carbon neutral) have no
corresponding bulletin item, and the facility-placement item
of the town-building group has no corresponding strategy, so
they stay unlinked with the reason recorded. The panel is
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

MUNICIPALITY_ID = "jp-local-170003"
TERM_ID = "jp-local-170003-executive-2026-03-27"
BULLETIN_ID = "ishikawa-pref-governor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-170003-2026"
SEARCH_ID = "manifesto-source-search-ishikawa-pref-2026"
SHA256 = "d8a5da64f10e96c8b425eddf7d259a7d35dc2b9d355a93b1f5046dcae4a65f43"

# The five registered units of Governor Yamano's panel in the
# official 2026 election bulletin (page 1), in panel order: the
# four policy groups (heading + circle-marked items; the Noto
# group's first item is star-marked) followed by the vertical
# price-measures strip (items in printed right-to-left column
# order). Layout marks (the icons, the "まっすぐ" labels, the
# star and circle marks) are not part of the texts. Any wording
# drift against the bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "能登の復興支援に\n"
    "「奥能登知事室・南加賀知事室」の設置\n"
    "特急サンダーバードを復活。\n"
    "和倉温泉、輪島朝市・輪島温泉の復興\n"
    "奥能登4病院の機能維持、\n"
    "ドクターヘリや医療DXの活用",
    "豊かな暮らしに\n"
    "AIを活用した\n"
    "産業基盤の強化とDXの推進\n"
    "兼六園・金沢城公園における\n"
    "観光客向け二重価格の導入\n"
    "地元就職者には\n"
    "奨学金返済支援制度を導入",
    "未来のために\n"
    "こどもの屋内型遊び場を拡充\n"
    "社会的弱者支援を拡充\n"
    "（障碍児・者、依存症対策者等）\n"
    "ライフステージに寄り添う\n"
    "女性の健康施策を推進",
    "まちづくりに\n"
    "バス路線維持・自動運転等\n"
    "による交通の改善\n"
    "能登・加賀・金沢のバランスを\n"
    "意識した県施設の配置\n"
    "通学路の優先除雪を\n"
    "市町と連携して推進",
    "物価高対策\n"
    "水道料金の基本料金無償化（6月まで）\n"
    "賃上げ・価格転嫁の支援強化\n"
    "月定額の「習い事クーポン」を実施",
]

EXPECTED_POLICY_AREAS = [
    "safety_and_disaster_prevention",
    "industry_and_economy",
    "health_welfare_and_community",
    "transport_infrastructure",
    "industry_and_economy",
]

PROJECT_PREFIX = "jp-local-170003-project-2026-"
STRATEGY_1 = PROJECT_PREFIX + "strategy-1-industry-growth"
STRATEGY_3 = PROJECT_PREFIX + "strategy-3-exchange-region"
STRATEGY_4 = PROJECT_PREFIX + "strategy-4-human-development"
STRATEGY_5 = PROJECT_PREFIX + "strategy-5-warm-society"
STRATEGY_6 = PROJECT_PREFIX + "strategy-6-safety-sustainability"
CROSS_1 = PROJECT_PREFIX + "cross-strategy-1-digital"

# Inferred promise -> project links (no official mapping has
# been published), in first-appearance order of the items.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [STRATEGY_6, STRATEGY_3, STRATEGY_5],
    [STRATEGY_1, CROSS_1, STRATEGY_3],
    [STRATEGY_5, STRATEGY_4],
    [STRATEGY_3, STRATEGY_6],
    [STRATEGY_5, STRATEGY_1],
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
        assert record["source_location"].startswith(
            "選挙公報（全4ページ）・1ページ目・"
        )


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_no_numeric_targets_or_funding() -> None:
    for record in records():
        assert record["baseline"] is None
        assert record["target"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"
    # The price strip's water-charge item prints a period
    # "(6月まで)" without a year; it is kept as printed in the
    # text and does not become a deadline value.
    price = records()[4]
    assert "（6月まで）" in price["original_text"]
    assert "deadline は null" in price["extraction_note"]


def test_achievements_profile_and_other_candidates_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "金沢マラソンの創設",
        "衛星通信によるインフラ復旧",
        "金沢泉丘高校",
        "63年ぶり",
        "まっすぐ県民目線",
        "馳浩",
        "はせ浩",
        "黒梅",
        "医療費免除再開",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2026-03-27, but no official progress
    # evaluation of the individual bulletin items has been
    # published (the Growth Strategy's implementation status
    # evaluates the strategy's KPIs, not the bulletin items),
    # so every record stays not_assessable (the Takamatsu mayor
    # / Kochi governor / Gunma governor precedents).
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_growth_strategy_bidirectionally() -> None:
    # Stage 2 (PR #1237) registered the Growth Strategy's eight
    # strategies as projects before stage 3, so the links were
    # made at registration time: the five promises link to six
    # strategies in twelve pairs, inferred from the item and
    # strategy wording (the Ibaraki stage-3 pattern). No
    # official promise<->project mapping has been published.
    # Strategy 2 and cross-strategy 2 have no bulletin
    # counterpart, and the facility-placement item of the
    # town-building group has no corresponding strategy.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/ishikawa-prefecture/projects.json")
    }
    assert len(projects) == 8
    linked_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定である" in record["extraction_note"]
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
            linked_pairs += 1
    assert linked_pairs == 12
    for slug in (
        "strategy-2-agriculture-forestry-fisheries",
        "cross-strategy-2-carbon-neutral",
    ):
        assert projects[PROJECT_PREFIX + slug]["related_promise_ids"] == []
    assert "未接続である" in items[3]["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-ishikawa-pref-2026-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert "段階3（Issue #1228）で2026年12月2日に完了" in search["review_note"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "山野 之義"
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
    assert packet["id"] == "evidence-ishikawa-pref-2026-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The unlinked strategies and the facility-placement item
    # stay tracked as an open question.
    assert any("未接続" in question for question in packet["open_questions"])

    # The term was registered in stage 1 with the bulletin
    # already connected as its manifesto source.
    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]


def test_bulletin_source_registered_from_the_official_pdf() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == (
        "https://www.pref.ishikawa.lg.jp/senkan/r8chiji/documents/"
        "r8chijisenkyokouhou.pdf"
    )
    assert source["organization"] == "石川県選挙管理委員会"
    assert "d8a5da64" in source["notes"]
