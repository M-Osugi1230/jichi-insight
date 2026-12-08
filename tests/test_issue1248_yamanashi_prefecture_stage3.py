"""Issue #1248: Yamanashi governor promises (cluster 28, stage 3).

The source is the official 2023 Yamanashi gubernatorial election
bulletin itself (two pages), extant on the prefectural election
commission's election page and registered in stage 1 (2,773,289
bytes, SHA-256
a0926a8fa20b94751d9040c275520ddb43143687a777d171aa7f9c3cde909e91;
the stage-3 retrieval was hash-checked against the stage-1
record). Governor Nagasaki's panel occupies the lower band of
page 1 (the upper band is Candidate Kurashima's panel, the
middle band Candidate Shimura's): photos at the left and upper
right, his name heading and the headline "夢と挑戦に満ちた
「令和の雄藩」へ" at the top centre, a name plate with his
birth date at the lower right, his profile at the lower left,
and two policy groups with black-pill headings -- 「ふるさと
強靭化」 (a heading plus one body line of three comma-separated
items) and 「開の国」プロジェクト (a heading plus a body of six
comma-separated items printed over three lines). The
registration unit follows the bulletin's own structure: each
policy group is one record with its heading and items
transcribed together (the Ibaraki numbered-box / Tokyo
labelled-block precedents) -- two records in total. The
headline is a slogan, not a record; the profile, the name
plate, the photos, and the name heading are not records
either. The second group's body is a single comma-chained
sentence, so its printed line wraps are joined into one line
(the Gunma body-paragraph precedent). No item states a numeric
target, a deadline, or a funding method, so every record is a
directional commitment. The term started on 2023-02-17, but
no official progress evaluation of the individual bulletin
items has been published (the comprehensive plan's
implementation-status reports evaluate the plan's outcome
indicators, not the bulletin items), so every record is
not_assessable (the Takamatsu mayor / Kochi governor / Gunma
governor precedents). Stage 2 (PR #1254) had already
registered the comprehensive plan's 16 unique policies as
projects, so the two promises were linked to nine policies
bidirectionally, as inferred links from the item and policy
wording (the Ibaraki stage-3 pattern): the resilience group
to "防災・減災、県土の強靱化", "地域経済基盤の強靱化",
"地域経済の収益力向上" and "生活基盤の保障"; the open-country
group to "「自然首都圏」創出のための基盤整備", "海と空に開かれた
「開の国」交通ネットワークの充実", "地域経済の収益力向上",
"共生社会化の推進", "教育の充実" and "困難からの脱却・再挑戦に
開かれた社会づくり" -- ten pairs in total. The remaining
seven policies have no corresponding bulletin item and stay
unlinked with the reason recorded. The bulletin prints
「強靭化」 (U+976D) while the plan's policy titles print
「強靱化」 (U+9771); each document's spelling is kept as
printed. The panel is image-only, so the texts were
transcribed from renderings (full page at 150 dpi, the panel
at 300 dpi) and collated against the candidate-submitted
audio-readable data the election commission publishes (only
Governor Nagasaki submitted one; stage 1 confirmed its content
matches the paper panel). The review and promotion judgement
rests on the owner's 2026-11-15 delegation to Muse and is
not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-190004"
TERM_ID = "jp-local-190004-executive-2023-02-17"
BULLETIN_ID = "yamanashi-pref-governor-election-2023-bulletin"
REVIEW_ID = "manifesto-review-jp-local-190004-2023"
SEARCH_ID = "manifesto-source-search-yamanashi-pref-2023"
SHA256 = "a0926a8fa20b94751d9040c275520ddb43143687a777d171aa7f9c3cde909e91"

# The two registered units of Governor Nagasaki's panel in the
# official 2023 election bulletin (page 1, lower band), in panel
# order: the two policy groups (black-pill heading + body). The
# second group's body is one comma-chained sentence, so its
# printed wraps are joined. Layout marks (the black pills) are
# not part of the texts. Any wording drift against the bulletin
# must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "「ふるさと強靭化」\n"
    "自然災害に対する強靭化、産業基盤の強靭化と収益力向上、地域福祉の強靭化",
    "「開の国」プロジェクト\n"
    "自然首都圏構想の推進、交通ネットワークの充実、世界とつながり世界と豊かさを共創、"
    "個性に対して開かれた共生社会の実現、すべての子どもの可能性を開く教育の充実、"
    "困難な状況からの脱却・再挑戦に対して開かれた社会",
]

EXPECTED_POLICY_AREAS = [
    "safety_and_disaster_prevention",
    "urban_development_and_tourism",
]

PROJECT_PREFIX = "jp-local-190004-project-2023-"
DISASTER = PROJECT_PREFIX + "strategy-1-disaster-resilience"
ECON_RES = PROJECT_PREFIX + "strategy-1-regional-economy-resilience"
PROFIT = PROJECT_PREFIX + "strategy-5-regional-economy-profitability"
LIVELIHOOD = PROJECT_PREFIX + "strategy-2-livelihood-infrastructure"
NATURAL = PROJECT_PREFIX + "strategy-3-natural-capital-region"
TRANSPORT = PROJECT_PREFIX + "strategy-3-transport-network"
INCLUSIVE = PROJECT_PREFIX + "strategy-2-inclusive-society"
EDUCATION = PROJECT_PREFIX + "strategy-4-education"
RECOVERY = PROJECT_PREFIX + "strategy-2-recovery-rechallenge"

# Inferred promise -> project links (no official mapping has
# been published), in item order within each group.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [DISASTER, ECON_RES, PROFIT, LIVELIHOOD],
    [NATURAL, TRANSPORT, PROFIT, INCLUSIVE, EDUCATION, RECOVERY],
]

UNLINKED_PROJECT_SLUGS = [
    "strategy-1-infectious-disease-resilience",
    "strategy-1-safe-community",
    "strategy-2-childrearing-support",
    "strategy-2-human-resources",
    "strategy-3-quality-space",
    "strategy-5-culture-arts",
    "strategy-5-sports",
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


def test_all_2_units_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 3)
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
            "選挙公報（全2ページ）・1ページ目・"
        )


def test_bulletin_and_plan_spellings_kept_as_printed() -> None:
    # The bulletin prints 強靭化 (U+976D); the plan's policy
    # titles print 強靱化 (U+9771). Neither is normalised into
    # the other.
    resilience = records()[0]
    assert "強靭化" in resilience["original_text"]
    assert "強靱化" not in resilience["original_text"]
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/yamanashi-prefecture/projects.json")
    }
    assert "強靱化" in projects[DISASTER]["official_title"]
    assert "強靱化" in projects[ECON_RES]["official_title"]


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


def test_slogan_profile_and_other_candidates_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "令和の雄藩",
        "東京大学法学部卒",
        "大蔵省",
        "衆議院議員",
        "昭和四十三年",
        "くらしま",
        "清次",
        "志村",
        "なおき",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2023-02-17, but no official progress
    # evaluation of the individual bulletin items has been
    # published (the comprehensive plan's implementation-status
    # reports evaluate the plan's outcome indicators, not the
    # bulletin items), so every record stays not_assessable
    # (the Takamatsu mayor / Kochi governor / Gunma governor
    # precedents).
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_comprehensive_plan_bidirectionally() -> None:
    # Stage 2 (PR #1254) registered the comprehensive plan's 16
    # unique policies as projects before stage 3, so the links
    # were made at registration time: the two promises link to
    # nine policies in ten pairs, inferred from the item and
    # policy wording (the Ibaraki stage-3 pattern). No official
    # promise<->project mapping has been published. Seven
    # policies have no bulletin counterpart.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/yamanashi-prefecture/projects.json")
    }
    assert len(projects) == 16
    linked_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定である" in record["extraction_note"]
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
            linked_pairs += 1
    assert linked_pairs == 10
    for slug in UNLINKED_PROJECT_SLUGS:
        assert projects[PROJECT_PREFIX + slug]["related_promise_ids"] == []


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-yamanashi-pref-2023-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert "段階3（Issue #1248）で2026年12月2日に完了" in search["review_note"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "長崎 幸太郎"
    assert review["promise_records_created"] == 2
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
    assert packet["id"] == "evidence-yamanashi-pref-2023-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The seven unlinked policies stay tracked as an open question.
    assert any("未接続" in question for question in packet["open_questions"])

    # The term was registered in stage 1 with the bulletin
    # already connected as its manifesto source.
    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]


def test_totals_grew_by_two_promises_and_one_review() -> None:
    assert len(load_json("data/entities/executives/promises.json")) == 1018
    assert (
        len(load_json("data/entities/executives/promise_evidence_packets.json"))
        == 1018
    )
    assert len(load_json("data/entities/executives/manifesto_reviews.json")) == 81
    assert (
        len(
            load_json(
                "data/entities/executives/manifesto_review_evidence_packets.json"
            )
        )
        == 81
    )


def test_bulletin_source_registered_from_the_official_pdf() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == (
        "https://www.pref.yamanashi.jp/documents/107001/web144_tiji.pdf"
    )
    assert source["organization"] == "山梨県選挙管理委員会"
    assert "a0926a8f" in source["notes"]
