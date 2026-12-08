"""Issue #1346 stage 3: Nagasaki governor promises from the bulletin.

The source is the official 2026 Nagasaki gubernatorial
election bulletin (1 page, the candidates' submitted
manuscripts printed as submitted). The official file linked
from the prefectural election commission's page returns 404
and has no Wayback Machine capture, so the registered copy
is the identical bulletin carried on the Senkyo Dot Com
(Ichini Inc.) CDN, retrieved at stage 1 and again at stage 3
(5,066,338 bytes, SHA-256
95075f97c4b02b2a0bacdf1be63035405fc25e0b2234ddbb2a2f8b82f
6bc09ae), byte-identical to the stage-1 record and to the
Wayback Machine capture of 9 February 2026 (during the
election period). The PDF carries no text layer, so the
texts were transcribed visually from the printed image and
re-checked against enlarged crops. Hirata Ken's panel (top
of the page) carries the black-banner headline "長崎県を
前へ！決める、動く、変わる！", the tagline, the seven
star-numbered items of "平田けんの重点政策 ななつ星", a
middle column of headings ("長崎県政への新たな信頼を創る",
the black band "自らを律するリーダーによる改革実行" and
"西九州新幹線など行き詰まった案件の打開"), SNS information,
a photograph, the candidate name, a career summary,
endorsements, the campaign office address and the bottom
slogan. The registration unit follows the bulletin's own
structure (the Yamaguchi governor precedent): each
star-numbered item is one record -- 7 records in total. The
headline, tagline, bottom slogan, the middle column of
headings (section titles and stances; the Shinkansen
heading points at the same matter as star item 2), the
photograph and the career summary are not itemised
promises; the other two candidates' panels (Oishi Kengo,
Tsutsui Ryosuke) are separate panels on the same page. No
item states a numeric goal, a deadline or a funding method,
so every record is a directional commitment. The term
started on 2026-03-02, but no official progress evaluation
of the individual bulletin items has been published (the
prefecture's progress management grades the plan's
indicators, not the bulletin items), so every record is
not_assessable. Stage 2 had already registered the Minna
no Mirai-zu 2030 plan's 45 measures, so four promises were
linked bidirectionally (7 pairs) as inferred links from the
item and measure wording; items 1, 6 and 7 carry no link
because the plan's measures have no directly corresponding
wording. The review and promotion judgement rests on the
owner's 2026-11-15 delegation to Muse and is not recorded
as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-420000"
TERM_ID = "jp-local-420000-executive-2026-03-02"
SRC = "nagasaki-pref-governor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-420000-2026"
SEARCH_ID = "manifesto-source-search-nagasaki-pref-2026"
SHA256 = "95075f97c4b02b2a0bacdf1be63035405fc25e0b2234ddbb2a2f8b82f6bc09ae"
SRC_URL = (
    "https://prod-cdn.go2senkyo.com/public/senkyo_koho/26097/"
    "20260208%E9%95%B7%E5%B4%8E%E7%9C%8C%E7%9F%A5%E4%BA%8B%E9%81%B8%E6%8C%99.pdf"
)

P = "jp-local-420000-project-2026-"
SHINKANSEN = P + "shinkansen-full-standard"
MARRIAGE = P + "marriage-birth-childcare"
MANNNAKA = P + "kodomo-mannaka"
KODOMO_TIME = P + "kodomo-time-workplace"
WORKABLE = P + "workable-workplace"
CORE = P + "core-industries"
ATTRACTION = P + "business-attraction"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "緊急物価高騰・経済対策の実施",
    "新幹線問題を必ず解決",
    "「長崎こども若者未来ファンド」による子育て支援と人材育成",
    "日本一共働きで子育てしやすい長崎県づくり",
    "経済安全保障関連産業の振興と集積促進",
    "とことん県北振興",
    "県事業を聖域なく大胆に刷新",
]

EXPECTED_POLICY_AREAS = [
    "industry_and_economy",
    "transport_infrastructure",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "industry_and_economy",
    "urban_development_and_tourism",
    "fiscal_administrative_reform",
]

EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [],
    [SHINKANSEN],
    [MARRIAGE, MANNNAKA],
    [KODOMO_TIME, WORKABLE],
    [CORE, ATTRACTION],
    [],
    [],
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


def test_all_7_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 8)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [SRC]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（全1ページ。県選管公式ページがリンクする公式ファイルは404のため"
        )


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_no_numeric_targets_deadlines_or_funding() -> None:
    for record in records():
        assert record["target"] is None
        assert record["baseline"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"


def test_headlines_stances_and_other_candidates_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "長崎県を前へ",  # the headline slogan
        "挑戦者",  # the tagline
        "新たな信頼を創る",  # the middle column heading
        "自らを律するリーダー",  # the middle column black band
        "頑張るけん",  # the bottom slogan
        "大石",  # the other candidate's panel
        "つつい",  # the other candidate's panel
    ):
        assert all(non_promise_line not in text for text in texts)
    # The middle Shinkansen heading is not a separate record:
    # the same matter is registered once, as star item 2.
    assert sum("新幹線" in text for text in texts) == 1


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_measures_bidirectionally() -> None:
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/nagasaki-prefecture/projects.json")
    }
    assert len(projects) == 45
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
        if expected_ids:
            assert "推定して接続した" in record["extraction_note"]
            assert "接続は推定であり" in record["extraction_note"]
        else:
            assert "事業接続は行わなかった" in record["extraction_note"]
    assert total_pairs == 7
    linked = {
        promise_id
        for project in projects.values()
        for promise_id in project["related_promise_ids"]
    }
    assert linked == {record["id"] for record in items if record["related_project_ids"]}


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-nagasaki-pref-2026-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert search["manifesto_source_ids_found"] == [SRC]
    assert search["nonexistence_claim"] is False
    assert "段階3（Issue #1346）で2026年12月8日に完了し" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]
    assert not any("段階3" in action for action in search["next_actions"])

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-nagasaki-pref-2026"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1346）で2026年12月8日に完了し" in result_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == SRC
    assert review["candidate_name"] == "平田 研"
    assert review["promise_records_created"] == 7
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-08"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-nagasaki-pref-2026-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [SRC]
    assert SRC in terms[TERM_ID]["sources"]


def test_registry_totals_after_stage3() -> None:
    assert len(load_json("data/entities/executives/promises.json")) == 1018
    assert len(load_json("data/entities/executives/promise_evidence_packets.json")) == 1018
    assert len(load_json("data/entities/executives/manifesto_reviews.json")) == 81
    assert (
        len(load_json("data/entities/executives/manifesto_review_evidence_packets.json"))
        == 81
    )


def test_bulletin_source_registered_at_stage1() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[SRC]
    assert source["url"] == SRC_URL
    assert source["organization"] == "長崎県選挙管理委員会"
    assert "95075f97" in source["notes"]


def test_readme_records_stage3() -> None:
    readme = (ROOT / "data" / "reviewed" / "nagasaki-prefecture" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "## Stage 3 (Issue #1346)" in readme
    assert SHA256 in readme
