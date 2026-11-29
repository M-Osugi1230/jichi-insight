"""Issue #1168: Kochi governor promises (cluster 24, stage 3).

The source is the official 2023 Kochi gubernatorial election
bulletin itself (two pages), extant on the prefectural election
commission's candidate-information page and registered in
stage 1 (6,428,805 bytes, SHA-256
8e5674dd33416af4721b57e1f78aeeabefad7b3b72fea2c42949bfc9e97e923a;
the stage-3 retrieval was hash-checked against the stage-1
record). Governor Hamada's panel occupies the upper band of
page 1: the headline "共感と前進で、県政の進化に挑戦！", his
name heading with photo, the grey "2期目の主な取り組み方針"
framework box (three ■ items) to the left of the name heading,
the three numbered pillars (①いきいきと仕事ができる高知 /
②いきいきと生活ができる高知 / ③安全・安心な高知, each a
heading plus ● items) running right to left, and at the far
left the "浜田県政 4年間の実績" achievements section (five
blocks) with his profile. The registration unit follows the
bulletin's own structure: the three framework items are one
record as the framework statement supporting the pillars (the
Ehime viewpoints / Kumamoto principle-statement precedents),
and each numbered pillar is one record with its heading and
bullets transcribed together (the Iwate theme-block / Ehime
black-bar precedents) -- four records in total. The headline
and the "県勢浮揚へさらに前進！" slogan are not records; the
achievements blocks are past results, not forward promises,
and are not records; the name heading, the photo, and the
profile are not records. Each ● item carries a speech-balloon
example (an antenna shop in Umeda, Osaka opening in summer
2024; the Kochi University of Technology Data & Innovation
school starting in 2024; an international terminal in 2025;
an animal-welfare centre; the Kochi Tobu Expressway reaching
Geisei-Nishi IC in 2025); the balloons are examples attached
to an item, not units on the bulletin's own boundaries, so
they are recorded in the extraction notes, not in the
original texts (the years are the scheduled opening years of
the named facilities, not deadlines for the items). No item
states a numeric target, a deadline or a funding method (the
"想定死者数0" in pillar 3 is an aspiration printed inside the
item's wording, with no baseline or measurement method, so it
is not cut out as a numeric target), so the framework record
is a vision and the three pillars are directional
commitments. The term started on 2023-12-07, but no official
progress evaluation of the individual promises has been
published, so every record is not_assessable (the Takamatsu
mayor precedent). The panel is image-only, so the texts were
transcribed from renderings (full page at 200 dpi, the panel
at 400 dpi) with collation. The review and promotion
judgement rests on the owner's 2026-11-15 delegation to
Muse and is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-390003"
TERM_ID = "jp-local-390003-executive-2023-12-07"
BULLETIN_ID = "kochi-pref-governor-election-2023-bulletin"
REVIEW_ID = "manifesto-review-jp-local-390003-2023"
SEARCH_ID = "manifesto-source-search-kochi-pref-2023"

# The four registered units of Governor Hamada's panel in the
# official 2023 election bulletin (page 1), in panel order: the
# framework box as one record, then the three numbered pillars
# with heading and bullets transcribed together. Layout marks
# (the ■ and ● bullets, the circled numbers) are not part of
# the texts, and the speech-balloon examples attached to the
# items are not part of the texts either. Any wording drift
# against the bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "人口減少を克服し、元気で豊かな、そしてあったかい高知を実現！\n"
    "『共感』と『前進』の好循環で、県政の進化に挑戦！\n"
    "次世代に向けてデジタル化、グリーン化、グローバル化の潮流を先取り、持続可能な高知へ！",
    "いきいきと仕事ができる高知\n"
    "飛躍への起爆剤、関西圏との経済連携を本格化\n"
    "地産外商とイノベーションを強化し、県産業をさらに高付加価値化\n"
    "高知の強みと溢れる魅力を最大限活用、農林水産業と観光を振興",
    "いきいきと生活ができる高知\n"
    "女性が活躍できる環境整備を目指し、新たな若年人口増加対策の展開\n"
    "中山間対策と少子化対策に一体的に取り組み、地域を再興、次世代に引継ぎ\n"
    "健康で、地域の力で支え合う社会を目指し、高知型地域共生社会を実現\n"
    "確かな学力、健やかな体、豊かな心で未来の希望に、子どもの育成・人づくり\n"
    "心豊かで胸躍らせる社会を実現、文化芸術・スポーツを振興",
    "安全・安心な高知\n"
    "災害に強い強靱な県土づくりをさらに加速\n"
    "想定死者数0へ挑戦、南海トラフ地震対策の深化",
]

EXPECTED_POLICY_AREAS = [
    "fiscal_administrative_reform",
    "industry_and_economy",
    "health_welfare_and_community",
    "safety_and_disaster_prevention",
]

PROJECT = "jp-local-390003-project-2025-{}"
EXPECTED_LINKS = {
    f"{TERM_ID}-promise-001": [],
    f"{TERM_ID}-promise-002": [
        PROJECT.format("income-growth"),
        PROJECT.format("startups-new-business"),
    ],
    f"{TERM_ID}-promise-003": [
        PROJECT.format("women-empowerment"),
        PROJECT.format("chusankan-youth"),
        PROJECT.format("marriage-support"),
        PROJECT.format("birth-support"),
        PROJECT.format("community-childcare"),
    ],
    # Pillar 3 (safety) has no counterpart among the stage-2
    # registration units (the strategy's KPI-published items),
    # so it stays unlinked.
    f"{TERM_ID}-promise-004": [],
}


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
        # The "想定死者数0" in pillar 3 is an aspiration printed
        # inside the item's wording, not a measured target.
        assert record["target"] is None
        # The years in the speech balloons are scheduled
        # opening years of named facilities, never deadlines.
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        if record["id"] == f"{TERM_ID}-promise-001":
            assert record["statement_type"] == "vision"
            assert record["assessability"] == "not_assessable"
            assert record["controllability"] == "not_assessable"
        else:
            assert record["statement_type"] == "directional_commitment"
            assert record["assessability"] == "partially_assessable"
            assert record["controllability"] == "medium"


def test_headline_achievements_and_balloons_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "共感と前進で、県政の進化に挑戦",
        "県勢浮揚へさらに前進",
        "4年間の実績",
        "コロナ禍への迅速な対応",
        "浜田せいじ",
        "アンテナショップ",
        "データ＆イノベーション学群",
        "国際線ターミナル",
        "動物愛護センター",
        "芸西西IC",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2023-12-07, but no official progress
    # evaluation of the individual promises has been
    # published, so every record stays not_assessable (the
    # Takamatsu mayor precedent).
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_are_exact_and_bidirectional() -> None:
    items = {record["id"]: record for record in records()}
    for promise_id, project_ids in EXPECTED_LINKS.items():
        assert items[promise_id]["related_project_ids"] == project_ids

    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/kochi-prefecture/projects.json")
    }
    for promise_id, project_ids in EXPECTED_LINKS.items():
        for project_id in project_ids:
            assert promise_id in projects[project_id]["related_promise_ids"]
    linked = {
        promise_id
        for project in projects.values()
        for promise_id in project["related_promise_ids"]
    }
    assert linked == {
        promise_id for promise_id, ids in EXPECTED_LINKS.items() if ids
    }


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-kochi-pref-2023-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert "8e5674dd33416af4721b57e1f78aeeabefad7b3b72fea2c42949bfc9e97e923a" in (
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
    assert "段階3（Issue #1168）で2026年11月29日に完了" in search["review_note"]
    assert not any(
        action.startswith("段階3で選挙公報") for action in search["next_actions"]
    )

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "濵田 省司"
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
    assert packet["id"] == "evidence-kochi-pref-2023-manifesto-review"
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


def test_bulletin_source_record_points_at_the_official_pdf() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == (
        "https://www.pref.kochi.lg.jp/doc/2023110800122/"
        "file_contents/file_2023111201075_1.pdf"
    )
    assert source["organization"] == "高知県選挙管理委員会"
    assert "8e5674dd" in source["notes"]
