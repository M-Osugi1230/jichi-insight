"""Issue #1129: Ehime governor promises (cluster 22, stage 3).

The source is the official 2026 Ehime gubernatorial election
bulletin itself (two pages), extant on the prefectural election
commission's "previous election bulletin" page and registered in
stage 1 (7,679,064 bytes, SHA-256
173d8efe9029ab28c940ca61f3facd12e4d8150b83f911fa0c255321a8bab6f5;
the stage-3 retrieval was hash-checked against the stage-1
record). Governor Nakamura's panel occupies the upper band of
page 2: the headline "みんなでつくろう、愛顔（えがお）あふれる
愛媛県 〜新ステージ2.0〜" marked 〈公約抜粋〉, his name heading
with photo, the framework header "政策の三本柱とそれを支える
二つの視点" (the three numbered policy pillars plus the two
numbered viewpoints), and four black-bar blocks (地方の時代に
対する挑戦 / 政策課題への挑戦 / 長期課題への挑戦 / 大型イベント
の計画的実施) whose bullet items are printed vertically, right
to left. The registration unit follows the bulletin's own
structure: each numbered pillar of the 三本柱 is one record
(the Aomori numbered-pillar precedent), the 二つの視点 is one
record as the framework statement supporting the pillars (the
Kumamoto principle-statement precedent), and each black-bar
block is one record with its heading and bullets transcribed
together (the Iwate theme-block precedent) -- eight records in
total. The headline is a slogan and is not a record; the name
heading, the photo, the age, and the footer pointer to the
candidate's homepage policy collection (whose details are not
printed in the bulletin) are not records. The panel carries no
achievements section, so no achievement items were excluded.
No item in the panel states a numeric target, a deadline or a
funding method (the years in the events block are the scheduled
years of named events, not deadlines for the item), so every
record is a directional commitment except the viewpoints
record, which is a vision. The new term starts on 2026-12-01
and had not started at registration, so every record is
not_started and the promises reference the term by forward
reference (the Kumamoto City precedent); the term record
itself is registered once the term starts (Issue #706). The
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

MUNICIPALITY_ID = "jp-local-380008"
TERM_ID = "jp-local-380008-executive-2026-12-01"
CURRENT_TERM_ID = "jp-local-380008-executive-2022-12-01"
BULLETIN_ID = "ehime-pref-governor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-380008-2026"
SEARCH_ID = "manifesto-source-search-ehime-pref-2026"

# The eight registered units of Governor Nakamura's panel in the
# official 2026 election bulletin (page 2), in panel order: the
# three numbered pillars, the two viewpoints as one framework
# record, then the four black-bar blocks with heading and
# bullets transcribed together. Layout marks (the bullet dots,
# the circled numbers) are not part of the texts; the ruby
# reading of 愛顔 is written in brackets, matching the
# headline's own notation. Any wording drift against the
# bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "防災・減災対策の更なる強化",
    "人口減少対策",
    "DX／AXの推進による経済の活性化",
    "二つの視点\n官民共創\n若者・女性の視点の重視",
    "地方の時代に対する挑戦\n政策立案型組織への転換\n地方分権の実現・基礎自治体重視\n働きがいと働きやすさを両立した組織づくり",
    "政策課題への挑戦\n愛媛の未来に愛顔（えがお）を（人口減少対策）\n雇用・経済に愛顔（えがお）を\nお年寄りや障がい者に愛顔（えがお）を\n子供たちに愛顔（えがお）を\n観光に愛顔（えがお）を",
    "長期課題への挑戦\n地域の安全・安心に愛顔（えがお）を\n地球に愛顔（えがお）を\n3つのミッシングリンクの早期解消と道路ネットワークの更なる強化\n鉄道輸送の高速化\n四国遍路の世界遺産登録\n肱川の治水対策\n愛媛のプロモーション戦略",
    "大型イベントの計画的実施\n2027年-Velo-city2027Ehime\n"
    "2028年-愛顔えひめの文化祭2028 アートベンチャーエヒメ\n"
    "2029年-第37回日・韓・中ジュニア交流競技会\n2029年-瀬戸内しまのわ2029（仮称）",
]

EXPECTED_POLICY_AREAS = [
    "safety_and_disaster_prevention",
    "health_welfare_and_community",
    "industry_and_economy",
    "fiscal_administrative_reform",
    "fiscal_administrative_reform",
    "health_welfare_and_community",
    "transport_infrastructure",
    "urban_development_and_tourism",
]

PROJECT = "jp-local-380008-project-2025-{}"
EXPECTED_LINKS = {
    f"{TERM_ID}-promise-001": [PROJECT.format("disaster-resilient-town")],
    f"{TERM_ID}-promise-002": [
        PROJECT.format("ehime-fan-migration"),
        PROJECT.format("seamless-childcare-support"),
    ],
    f"{TERM_ID}-promise-003": [
        PROJECT.format("new-technology-rd"),
        PROJECT.format("manufacturing-services-growth"),
    ],
    f"{TERM_ID}-promise-004": [],
    f"{TERM_ID}-promise-005": [PROJECT.format("administrative-reform")],
    f"{TERM_ID}-promise-006": [
        PROJECT.format("ehime-fan-migration"),
        PROJECT.format("elderly-secure-living"),
        PROJECT.format("disability-secure-living"),
        PROJECT.format("inbound-tourism"),
    ],
    f"{TERM_ID}-promise-007": [
        PROJECT.format("regional-transport"),
        PROJECT.format("disaster-resilient-town"),
    ],
    f"{TERM_ID}-promise-008": [PROJECT.format("sports-culture-arts")],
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
        assert record["source_location"].startswith("選挙公報（全2ページ）・2ページ目")


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_no_numeric_targets_deadlines_or_funding() -> None:
    for record in records():
        assert record["baseline"] is None
        assert record["target"] is None
        # The years in the events block are scheduled event
        # years, never the record's deadline.
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        if record["id"] == f"{TERM_ID}-promise-004":
            assert record["statement_type"] == "vision"
            assert record["assessability"] == "not_assessable"
            assert record["controllability"] == "not_assessable"
        else:
            assert record["statement_type"] == "directional_commitment"
            assert record["assessability"] == "partially_assessable"
            assert record["controllability"] == "medium"


def test_headline_and_panel_furniture_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "みんなでつくろう",
        "新ステージ2.0",
        "公約抜粋",
        "詳しくはホームページ掲載の政策集をご覧ください",
        "66歳",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_started_because_term_has_not_begun() -> None:
    for record in records():
        if record["id"] == f"{TERM_ID}-promise-004":
            # The vision record is not progress-tracked.
            assert record["progress_state"] == "not_assessable"
        else:
            assert record["progress_state"] == "not_started"


def test_project_links_are_exact_and_bidirectional() -> None:
    items = {record["id"]: record for record in records()}
    for promise_id, project_ids in EXPECTED_LINKS.items():
        assert items[promise_id]["related_project_ids"] == project_ids

    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/ehime-prefecture/projects.json")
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
            "evidence-ehime-pref-2026-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert "173d8efe9029ab28c940ca61f3facd12e4d8150b83f911fa0c255321a8bab6f5" in (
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
    assert "段階3（Issue #1129）で2026年11月29日に完了" in search["review_note"]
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
    assert review["candidate_name"] == "中村 時広"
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
    assert packet["id"] == "evidence-ehime-pref-2026-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
    }

    # The fourth term is based on the 2022 election, so its
    # manifesto_source_ids stay empty; the fifth term started
    # 2026-12-01 and is registered with the 2026 bulletin
    # connected (Issue #706).
    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[CURRENT_TERM_ID]["manifesto_source_ids"] == []
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]
    assert terms[TERM_ID]["status"] == "current"


def test_bulletin_source_record_points_at_the_official_pdf() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == "https://www.pref.ehime.jp/uploaded/attachment/194809.pdf"
    assert source["organization"] == "愛媛県選挙管理委員会"
    assert "173d8efe" in source["notes"]
