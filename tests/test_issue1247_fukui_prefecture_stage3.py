"""Issue #1247: Fukui governor promises (cluster 28, stage 3).

The source is the official 2026 Fukui gubernatorial election
bulletin as published per candidate on the prefectural election
commission's special election site: Governor Ishida's panel is
an audio-readable text page (page ID 062572, last updated
2026-01-10), located and registered at stage 1 and retrieved
again at stage 3 (26,451 bytes, SHA-256
db9e683e30238a78f6f53d74f51fcb4fbf7fb2e14077d64d5c6def6abb4ea
3d9, byte-identical to the stage-1 record). The page carries
the candidate name heading ("いしだ　たかと　３５さい"), an
introductory statement of intent (the responsibility to hand
Fukui over to the next generation, gratitude to his home
prefecture, dialogue on stalled issues, and the resolve to
execute with the coordination and communication skills built
in national and overseas negotiation posts), the "POLICY
せいさく" section with seven items (each a heading ending in
"ふくい" plus a two-sentence body closed by "!"), and a career
profile. The registration unit follows the bulletin's own
structure: each POLICY item is one record with its heading and
body transcribed together (the Miyagi heading-plus-body
precedent) -- seven records in total. The introductory
statement is a stance, not itemised promises, and the name
heading and the profile are not records either. No visual
(printed-image) version of the bulletin was located on the
official site at stage 1 or at stage 3 (the special site and
the prefectural site search were re-checked), so the
registered texts rest on this text page itself. The text page
is written entirely in kana for screen readers, with
full-width spaces separating the words; the original texts
are transcribed with those separator spaces removed and the
body's line wraps joined, and no kanji conversion was applied,
because the printed panel's kanji orthography cannot be
verified from the official site -- the kanji reading is given
in each record's plain summary instead. No item states a
numeric target, a deadline, or a funding method, so every
record is a directional commitment. The term started on
2026-01-25, but no official progress evaluation of the
individual bulletin items has been published (the long-term
vision's annual-results volumes evaluate the plan's policies
and KPIs, not the bulletin items), so every record is
not_assessable (the Ishikawa governor / Toyama governor
precedents). Stage 2 (PR #1253) had already registered the
execution plan's eighteen policies as projects, so six
promises were linked to eleven projects bidirectionally, as
inferred links from the item and policy wording (the Ishikawa
stage-3 pattern): item 1 to "北陸新幹線効果を最大化・持続化"
and "交流を広げる基盤整備", item 3 to "文化芸術・スポーツ力の
強化", item 4 to "ふく育県の推進", "教育の推進" and "医療・
介護・福祉の充実" (the body names education, medical care and
support explicitly), item 5 to "未来志向型の産業革新" and
"創業・新事業展開の推進", item 6 to "稼げる農林水産業で農山
漁村の活性化", and item 7 to "ふくいの産業・社会を支える
人づくり" and "共生社会の実現". Item 2 (coexistence with
nuclear power) has no corresponding policy among the eighteen
-- none of them treats nuclear power as its subject -- and
stays unlinked with the reason recorded; the seven policies on
global fans, migration/settlement, fulfilling later life, the
environment, disaster prevention/safety, team-Fukui
administration and wide-area cooperation have no bulletin
counterpart. The review and promotion judgement rests on the
owner's 2026-11-15 delegation to Muse and is not recorded as
the owner's own review.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-180009"
TERM_ID = "jp-local-180009-executive-2026-01-25"
BULLETIN_ID = "fukui-pref-governor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-180009-2026"
SEARCH_ID = "manifesto-source-search-fukui-pref-2026"
SHA256 = "db9e683e30238a78f6f53d74f51fcb4fbf7fb2e14077d64d5c6def6abb4ea3d9"
BULLETIN_URL = (
    "https://www.pref.fukui.lg.jp/doc/senkan/r8tijikengihosen/"
    "ishidatakatosenkyokoho.html"
)

# The seven POLICY items of Governor Ishida's panel on the
# official audio-readable bulletin page, in panel order,
# transcribed from the page's kana text with the word-separating
# full-width spaces removed and the body's line wraps joined.
# Any wording drift against the page must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "ほくりくしんかんせんでつながるふくい\n"
    "ひとのながれをちいきのちからに。しんかんせんのこーかをけんないぜんいきにひろげます!",
    "げんしりょくときょーそーするふくい\n"
    "あんぜんをさいゆーせんに。くらしとさんぎょーをまもり、くに・じぎょーしゃ・ちいきとのていねいなたいわをすすめます!",
    "にぎわいをうむありーなふくい\n"
    "すぽーつとぶんかでひとがつどう。ぜんせだいがたのしめる、にちじょーにひらかれたしせつをめざします!",
    "こどもをそだてやすいふくい\n"
    "きょーいく・いりょー・しえんをきれめなくじゅーじつ。ぜんせだいがあんしんできるかんきょーをととのえます!",
    "あきない・ものづくり・くらしがつづくふくい\n"
    "しごととくらしをりょーりつできるちいきづくりを。ちいきにねづくせいちょーをじつげんします!",
    "のーりんぎょぎょーがかがやくふくい\n"
    "あんぜんでおいしいふくいのしょくを。のーぎょーりっけん、ふくいののーりんすいさんぎょーをしっかりささえます!",
    "ひとのちからをいかすふくい\n"
    "ぜんせだい、だれもがかつやくできるふくい。ふくいのこーどなじんざいとけいけんを、ちいきづくりにいかします!",
]

EXPECTED_POLICY_AREAS = [
    "urban_development_and_tourism",
    "safety_and_disaster_prevention",
    "urban_development_and_tourism",
    "childcare_and_childrearing",
    "industry_and_economy",
    "industry_and_economy",
    "education_and_human_development",
]

PROJECT_PREFIX = "jp-local-180009-project-2025-"

# Inferred promise -> project links (no official mapping has
# been published). Item 2 (nuclear coexistence) has no
# corresponding policy among the eighteen and stays unlinked.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [
        PROJECT_PREFIX + "shinkansen-tourism",
        PROJECT_PREFIX + "exchange-infrastructure",
    ],
    [],
    [PROJECT_PREFIX + "culture-arts-sports"],
    [
        PROJECT_PREFIX + "fukuiku-child-rearing",
        PROJECT_PREFIX + "education-dreams",
        PROJECT_PREFIX + "medical-care-welfare",
    ],
    [
        PROJECT_PREFIX + "industrial-innovation",
        PROJECT_PREFIX + "startups-new-business",
    ],
    [PROJECT_PREFIX + "agriculture-forestry-fisheries"],
    [
        PROJECT_PREFIX + "human-resources",
        PROJECT_PREFIX + "inclusive-society",
    ],
]

UNLINKED_PROJECT_SLUGS = [
    "global-fukui-fans",
    "migration-settlement",
    "healthy-fulfilling-life",
    "environment-heritage",
    "disaster-prevention-safety",
    "team-fukui-administration",
    "wide-area-cooperation",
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
        assert record["source_location"].startswith(
            "選挙公報（音声読み上げ用テキスト版"
        )
        assert "「POLICY せいさく」の項目" in record["source_location"]


def test_kana_transcription_conventions() -> None:
    # The bulletin page is written entirely in kana with
    # full-width spaces separating the words. The original
    # texts keep the kana as published (no kanji conversion,
    # which the official site cannot verify) and drop the
    # separator spaces.
    for record in records():
        text = record["original_text"]
        assert "　" not in text
        assert not re.search(r"[\u4e00-\u9fff]", text)
        assert "漢字への変換は行っておらず" in record["extraction_note"]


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


def test_intro_profile_and_other_candidates_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "せだいをつなぎ",  # introductory statement
        "ふるさとふくいえの",  # introductory statement (kana as published)
        "ぷろふぃーる",  # profile heading
        "がいむしょー",  # career history
        "やまだ",  # the other candidates' panels are separate pages
        "かねもと",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2026-01-25, but no official progress
    # evaluation of the individual bulletin items has been
    # published (the plan's annual-results volumes evaluate the
    # plan's policies and KPIs), so every record stays
    # not_assessable.
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_policies_bidirectionally() -> None:
    # Stage 2 (PR #1253) registered the execution plan's
    # eighteen policies as projects before stage 3, so the
    # links were made at registration time: six promises link
    # to eleven projects (eleven pairs), inferred from the item
    # and policy wording (the Ishikawa stage-3 pattern). No
    # official promise<->project mapping has been published.
    # Item 2 (nuclear coexistence) has no policy and stays
    # unlinked with the reason recorded.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/fukui-prefecture/projects.json")
    }
    assert len(projects) == 18
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
    assert total_pairs == 11
    for record in items:
        if record["related_project_ids"]:
            assert "推定して接続した" in record["extraction_note"]
            assert "接続は推定である" in record["extraction_note"]
    assert items[1]["related_project_ids"] == []
    assert "事業接続は行っていない" in items[1]["extraction_note"]
    # The policies with no bulletin counterpart stay unlinked.
    for slug in UNLINKED_PROJECT_SLUGS:
        assert projects[PROJECT_PREFIX + slug]["related_promise_ids"] == []


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-fukui-pref-2026-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256 in provenance["statement"]
    # The unlinked nuclear item keeps its open question.
    nuclear_packet = packets[records()[1]["id"]]
    assert any("未接続" in question for question in nuclear_packet["open_questions"])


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
    assert "段階3（Issue #1247）で2026年12月2日に完了" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-fukui-pref-2026"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1247）で2026年12月2日に完了" in result_claim["statement"]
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
    assert review["candidate_name"] == "石田 嵩人"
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
    assert packet["id"] == "evidence-fukui-pref-2026-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The unlinked item and policies stay tracked as an open
    # question.
    assert any("未接続" in question for question in packet["open_questions"])

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]
    assert BULLETIN_ID in terms[TERM_ID]["sources"]


def test_bulletin_source_registered_from_the_official_page() -> None:
    # The bulletin source was registered at stage 1; prefecture
    # stage 3 adds no catalog record. (The Fukui City stage 3
    # added one record, bringing the shared ledger to 354.)
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.103.0"
    assert len(catalog["records"]) == 440
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "福井県選挙管理委員会"
    assert "db9e683e" in source["notes"]
