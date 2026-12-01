"""Issue #1208: Gunma governor promises (cluster 26, stage 3).

The source is the official 2023 Gunma gubernatorial election
bulletin itself (two pages), extant on the prefectural election
commission's candidate information page and registered in stage 1
(2,618,670 bytes, SHA-256
b1b6aebd96f429dbb49f2dd872a73643d10015f083d69ea35fe52a501aa82b36;
the stage-3 retrieval was hash-checked against the stage-1
record). Governor Yamamoto's panel occupies the lower band of
page 1: two numbered series in horizontal writing --
"山本県政の基本姿勢" (postures 1-3, each a heading, a slogan line,
and one body paragraph) and "山本県政の基本政策" (policies 1-3,
each a heading, three sub-lines, and one concrete example
introduced by the printed label 「例えば」) -- with the
"過去4年間の成果（例）" list and his profile at the right side of
the panel, and his name heading with photo (65 years old) at the
right end. Page 2 carries only the election-day notice.
The registration unit follows the bulletin's own structure:
each numbered item of the two series is one record with its
constituent parts transcribed together (the Tochigi
numbered-pillar precedent) -- six records in total. The
"過去4年間の成果（例）" list states the previous term's results,
not forward-looking promises, so it is not a record; the name
heading, the photo, and the profile are not records either.
No item states a numeric target, a deadline, or a funding
method (the policy examples are printed as illustrations
introduced by 「例えば」), so every record is a directional
commitment. The term started on 2023-07-28, but no official
progress evaluation of the individual bulletin items has been
published (the prefecture's five-year review of the
comprehensive plan evaluates the plan's pillars and KPIs, not
the bulletin items), so every record is not_assessable (the
Takamatsu mayor / Kochi governor / Tochigi governor
precedents). Stage 2 (PR #1216) had already registered the
plan's seven pillars as projects, so four promises were linked
to four projects bidirectionally, as inferred links from the
item and pillar wording (the Ibaraki stage-3 pattern):
posture 2 to "官民共創コミュニティの育成", policy 1 to
"県民総活躍社会の実現", policy 2 to "災害レジリエンスNo.1の実現"
and "官民共創コミュニティの育成", and policy 3 to
"地域経済循環の形成". Postures 1 and 3 are stances on running
the prefectural administration and have no corresponding
pillar, so they stay unlinked with the reason recorded; the
digital-transformation, medical-care and education-innovation
pillars have no corresponding bulletin item. The panel is
image-only, so the texts were transcribed from renderings
(full page at 150 dpi, the panel at 400 dpi) with collation.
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

MUNICIPALITY_ID = "jp-local-100005"
TERM_ID = "jp-local-100005-executive-2023-07-28"
BULLETIN_ID = "gunma-pref-governor-election-2023-bulletin"
REVIEW_ID = "manifesto-review-jp-local-100005-2023"
SEARCH_ID = "manifesto-source-search-gunma-pref-2023"

# The six registered units of Governor Yamamoto's panel in the
# official 2023 election bulletin (page 1, lower band), in panel
# order: the three postures (heading + slogan + body) followed
# by the three policies (heading + sub-lines + the example
# introduced by the printed label 「例えば」). Layout marks
# (the item numbers and the 「姿勢」 label) are not part of the
# texts. Any wording drift against the bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "「県民全体」のための、透明な県政\n"
    "お天道様の下でできないことは、やらない！\n"
    "県民からの直接の負託に応え、いかなる時も、一部の偏った利益のためではなく「県民全体のためになるかどうか？」を第一に考える県政を追求する。常に県民への説明責任を重視し、透明性のある判断と政策形成を貫く。",
    "政治・行政・民間による、オール群馬体制\n"
    "県庁を舞台に、政官民の叡智を結集する！\n"
    "県内外を問わず、県政に関わる政治・行政関係者、様々な業種の民間企業・団体等から幅広く知恵と意見を募り、群馬の産業・社会の未来像を描く。",
    "日本をリードする挑戦と改革\n"
    "群馬から日本を変え、元気にしていく！\n"
    "すべての県職員が持つ潜在力を十二分に引き出し、不断の事業見直しを進め、前例踏襲による停滞した行政を打破する。",
    "県民の幸福度向上\n"
    "誰一人取り残さない群馬\n"
    "幸福度指標の引き上げ\n"
    "ワイズスペンディングと未来投資\n"
    "県庁に「こどもまんなか推進監」を新設！",
    "新群馬の創造\n"
    "リトリートの聖地\n"
    "クリエイティブの発信源\n"
    "レジリエンスの拠点\n"
    "「ONSEN」をユネスコの無形文化遺産に登録！",
    "群馬モデルの発信\n"
    "「群馬を開く」\n"
    "「群馬で創る」\n"
    "「群馬が動かす」\n"
    "世界的なデジタル企業の拠点誘致を推進！",
]

EXPECTED_POLICY_AREAS = [
    "fiscal_administrative_reform",
    "fiscal_administrative_reform",
    "fiscal_administrative_reform",
    "childcare_and_childrearing",
    "urban_development_and_tourism",
    "industry_and_economy",
]

PROJECT_PREFIX = "jp-local-100005-project-2026-"

# Inferred promise -> project links (no official mapping has
# been published). Postures 1 and 3 stay unlinked.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [],
    [PROJECT_PREFIX + "co-creation-community"],
    [],
    [PROJECT_PREFIX + "citizen-activity-society"],
    [
        PROJECT_PREFIX + "disaster-resilience",
        PROJECT_PREFIX + "co-creation-community",
    ],
    [PROJECT_PREFIX + "regional-economic-circulation"],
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
            "選挙公報（全2ページ）・1ページ目・下段の山本一太候補欄"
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


def test_achievements_profile_and_other_candidates_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "過去4年間",
        "首相・大臣との直接面会",
        "ワクチン接種センター開設",
        "山本一太プロフィール",
        "草津温泉出身",
        "石田清人",
        "清水澄",
        "廃県",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2023-07-28, but no official progress
    # evaluation of the individual bulletin items has been
    # published (the plan's five-year review evaluates the
    # plan's pillars and KPIs, not the bulletin items), so
    # every record stays not_assessable (the Takamatsu mayor /
    # Kochi governor / Tochigi governor precedents).
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_pillars_bidirectionally() -> None:
    # Stage 2 (PR #1216) registered the 新・群馬県総合計画
    # pillars as seven projects before stage 3, so the links
    # were made at registration time: four promises link to
    # four projects, inferred from the item and pillar wording
    # (the Ibaraki stage-3 pattern). No official
    # promise<->project mapping has been published. Postures 1
    # and 3 are administration stances with no corresponding
    # pillar and stay unlinked with the reason recorded.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/gunma-prefecture/projects.json")
    }
    assert len(projects) == 7
    linked: list[str] = []
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        if expected_ids:
            assert "推定して接続した" in record["extraction_note"]
            assert "接続は推定である" in record["extraction_note"]
            for project_id in expected_ids:
                assert record["id"] in projects[project_id]["related_promise_ids"]
                linked.append(project_id)
        else:
            assert "事業接続は行っていない" in record["extraction_note"]
    # The co-creation pillar is linked from two promises; the
    # digital-transformation, medical-care and
    # education-innovation pillars have no bulletin counterpart.
    assert projects[PROJECT_PREFIX + "co-creation-community"][
        "related_promise_ids"
    ] == [items[1]["id"], items[4]["id"]]
    for slug in (
        "digital-transformation",
        "medical-care-system",
        "education-innovation",
    ):
        assert projects[PROJECT_PREFIX + slug]["related_promise_ids"] == []
    assert sorted(set(linked)) == sorted(
        {
            PROJECT_PREFIX + "co-creation-community",
            PROJECT_PREFIX + "citizen-activity-society",
            PROJECT_PREFIX + "disaster-resilience",
            PROJECT_PREFIX + "regional-economic-circulation",
        }
    )


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-gunma-pref-2023-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert "b1b6aebd96f429dbb49f2dd872a73643d10015f083d69ea35fe52a501aa82b36" in (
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
    assert "段階3（Issue #1208）で2026年12月2日に完了" in search["review_note"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "山本 一太"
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
    assert packet["id"] == "evidence-gunma-pref-2023-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The unlinked postures and pillars stay tracked as an
    # open question.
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
    assert source["url"] == "https://www.pref.gunma.jp/uploaded/attachment/160801.pdf"
    assert source["organization"] == "群馬県選挙管理委員会"
    assert "b1b6aebd" in source["notes"]
