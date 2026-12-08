"""Issue #1376 stage 3: Okinawa governor promises from the bulletin.

The source is the official 2026 Okinawa gubernatorial election
bulletin PDF as published on the prefectural election
commission's official site (the candidates' submitted
manuscripts printed as submitted), located and registered at
stage 1 and retrieved again at stage 3 (2 pages, 4,366,712
bytes, SHA-256
765e47691b9246a5107c4ad87126a8c63de9e2abdf074452517ca16847bebadf),
byte-identical to the stage-1 record. The PDF carries no text
layer, so the texts were transcribed visually from the printed
image and re-checked against enlarged crops. Page 1 carries
the panels of Yara Chosuke, Tamaki Denny and Sueyoshi
Masahiro; page 2 carries Kaneshima Shun (middle), Higa
Takashi (lower) and, in the upper panel, Governor Koja
Genta's panel: the headline "Okinawa wo, mae ni.", the
subtitle "three pillars", the three pillars (pillar name,
catchphrase and description), the three right-side appeals
("take-home pay x2", "child-rearing support x2", "tourism
consumption x2"), a profile block, a portrait and the party
recommendations. The registration unit follows the bulletin's
own structure: each pillar is one record (heading plus body,
the Yamagata City / Shizuoka City precedents) -- 3 records in
total. The headline, the subtitle, the profile and the party
apparatus are not itemised promises; the three "x2" appeals
carry numbers but sit outside the pillar structure as catch
copy summarising pillars 1-2, so they are not registered
(the Sendai City precedent for catch copy), a boundary
judgement kept in the review packet's open questions. No
pillar states a numeric goal, a deadline or a funding
method, so every record is a directional commitment. No
official progress evaluation of the individual bulletin
items has been published, so every record is
not_assessable. Seven inferred links connect pillars 1-2 to
the stage-2 basic measures on the strength of the plan's own
wording; pillar 3 (dialogue itself) has no corresponding
basic measure and stays unlinked. The links are inferences;
no official mapping has been published. The review and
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

MUNICIPALITY_ID = "jp-local-470007"
TERM_ID = "jp-local-470007-executive-2026-09-30"
BULLETIN = "okinawa-pref-governor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-470007-2026"
SEARCH_ID = "manifesto-source-search-okinawa-pref-2026"
SHA256 = "765e47691b9246a5107c4ad87126a8c63de9e2abdf074452517ca16847bebadf"
BULLETIN_URL = "https://www.pref.okinawa.lg.jp/_res/projects/default_project/_page_/001/040/303/r8chiji-senkyokoho2.pdf"
MEASURE = "jp-local-470007-project-2022-basic-measure-"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "沖縄をまもる\n県民所得向上と生活支援で暮らしを豊かに！\n沖縄県民の暮らし、命、健康、文化を守ります。歴史的な物価高による生活苦、健康寿命の悪化、自然災害のリスク、安全保障環境の厳しさなど、今沖縄が直面している、そして今後想定されるあらゆる危機から沖縄をまもります。",
    "沖縄をひらく\n沖縄を世界の最先端技術が開く島へ！\n沖縄の強みを生かし、経済を世界にひらきます。世界に誇る沖縄の自然、文化、広大な海、地理的特性、その可能性を生かします。未来を見据えた技術革新をとりいれ、交通ネットワークの充実、離島・過疎地域振興を進めます。",
    "沖縄をつなぐ\n沖縄県政史上もっとも対話するリーダーへ！\n沖縄をひとつにつなぎます。県政と県民、県政と経済界、県政と市町村、県政と中央政府、十分に連携ができていないところを「つなぐ」ことによって、沖縄の力を未来に向けてひとつにまとめます。",
]

EXPECTED_POLICY_AREAS = [
    "health_welfare_and_safety",
    "industry_and_economy",
    "fiscal_administrative_reform",
]

EXPECTED_LINKS = {
    f"{TERM_ID}-promise-001": [MEASURE + "1-4", MEASURE + "2-3", MEASURE + "2-4", MEASURE + "3-1"],
    f"{TERM_ID}-promise-002": [MEASURE + "2-8", MEASURE + "3-5", MEASURE + "3-12"],
    f"{TERM_ID}-promise-003": [],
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


def test_all_3_pillars_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 4)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（第2ページ上段。県選管公式サイトで公表された候補者提出原稿の印刷イメージPDF）"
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


def test_headline_appeals_and_other_candidates_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "沖縄を、前に。",  # the headline
        "手取りを2倍",  # catch-copy appeal (pillar structure's outside)
        "子育て支援を2倍",  # catch-copy appeal
        "観光消費を2倍",  # catch-copy appeal
        "げんたってどんな人",  # the profile block
        "玉城",  # another candidate's panel (page 1)
        "兼島",  # another candidate's panel (page 2, middle)
        "比嘉",  # another candidate's panel (page 2, lower)
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_measures_bidirectionally() -> None:
    for record in records():
        assert record["related_project_ids"] == EXPECTED_LINKS[record["id"]]
        if record["related_project_ids"]:
            assert "推定して接続した" in record["extraction_note"]
            assert "接続は推定であり" in record["extraction_note"]
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/okinawa-prefecture/projects.json")
    }
    linked = {
        project_id
        for links in EXPECTED_LINKS.values()
        for project_id in links
    }
    assert len(linked) == 7
    for promise_id, project_ids in EXPECTED_LINKS.items():
        for project_id in project_ids:
            assert projects[project_id]["related_promise_ids"] == [promise_id]
    for project_id, project in projects.items():
        if project_id not in linked:
            assert project["related_promise_ids"] == []


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-okinawa-pref-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert search["nonexistence_claim"] is False
    assert "段階3（Issue #1376）で2026年12月9日に完了し" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]
    assert not any("段階3で" in action for action in search["next_actions"])

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-okinawa-pref-2026"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1376）で2026年12月9日に完了し" in result_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "古謝 玄太"
    assert review["review_scope"] == "candidate_panel"
    assert review["promise_records_created"] == 3
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-09"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-okinawa-pref-manifesto-review"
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
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN]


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
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN]
    assert source["url"] == BULLETIN_URL
    assert "765e4769" in source["notes"]


def test_readme_records_stage3() -> None:
    readme = (ROOT / "data" / "reviewed" / "okinawa-prefecture" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "## Stage 3: governor and mayor promises (2026-12-09)" in readme
    assert SHA256 in readme
