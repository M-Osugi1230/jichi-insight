"""Issue #1332 stage 3: Yamaguchi governor promises from the bulletin.

The source is the official 2026 Yamaguchi gubernatorial
election bulletin PDF as published on the prefectural
election commission's special election site (the candidates'
submitted manuscripts printed as submitted), located and
registered at stage 1 and retrieved again at stage 3 (front:
1 page, 2,336,411 bytes, SHA-256
0e87a6f2c96af4a465170a2cdd78b281a6c83e74f746fc88bbef939b08c
8bc5c; back: 1 page, 8,402,130 bytes, SHA-256
14e26d486780a59d48a599a699d8914c9a1b933f8de2f2054efc7bf6e408b290),
byte-identical to the stage-1 record and to the Wayback
Machine capture of election day (8 February 2026). The PDF
carries no text layer, so the texts were transcribed
visually from the printed image and re-checked against
enlarged crops. Governor Muraoka's panel (front page, lower
right) carries the headline "動かす力。守る力。未来をつくる。",
the tagline "稼ぐチカラで、未来をつくる。人生100年を、安心で
支える。", the growth section -- the four boxes of the "four
growth pillars" and the SME box "中小企業を、守り、伸ばす"
with its three bullet items under the vertical banner
"チカラを生み出す土台の強化" -- the security section (the
four numbered "4つの安心" boxes), an achievements list of
five bullet-marked items for his three terms, a photograph,
the candidate name and a career summary. The registration
unit follows the bulletin's own structure (the Shimane
governor precedent): each pillar box, each SME bullet item
and each security box is one record -- 11 records in total.
The headline, tagline, section titles, the vertical banner,
the achievements list (past results), the photograph and
the career summary are stances, labels or apparatus, not
itemised promises; the other two candidates' panels (Arika
Machiko, Okubo Masako) are separate panels on the same
page, and the back page carries only voting information.
No item states a numeric goal, a deadline or a funding
method, so every record is a directional commitment. The
term started on 2026-02-23, but no official progress
evaluation of the individual bulletin items has been
published (the prefecture's progress management grades the
plan's indicators, not the bulletin items), so every record
is not_assessable (the Shimane governor precedent). Stage 2
(PR #1338) had already registered the Yamaguchi Mirai
Ishin Plan's twenty Ishin projects, so all 11 promises were
linked bidirectionally (16 pairs), as inferred links from
the item and project wording. The review and promotion
judgement rests on the owner's 2026-11-15 delegation to
Muse and is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-350001"
TERM_ID = "jp-local-350001-executive-2026-02-23"
FRONT = "yamaguchi-pref-governor-election-2026-bulletin-front"
BACK = "yamaguchi-pref-governor-election-2026-bulletin-back"
REVIEW_ID = "manifesto-review-jp-local-350001-2026"
SEARCH_ID = "manifesto-source-search-yamaguchi-pref-2026"
SHA256 = "0e87a6f2c96af4a465170a2cdd78b281a6c83e74f746fc88bbef939b08c8bc5c"
FRONT_URL = "https://yamaguchi-kenchiji2026.net/wp/wp-content/uploads/2026/01/pdf_senkyokouhou_a.pdf"

P = "jp-local-350001-project-2022-"
PROJ01 = P + "proj01-industry-dx"
PROJ02 = P + "proj02-green-growth"
PROJ03 = P + "proj03-industrial-strength"
PROJ04 = P + "proj04-sme-power"
PROJ05 = P + "proj05-agri-forestry-fisheries"
PROJ07 = P + "proj07-tourism-creation"
PROJ08 = P + "proj08-market-expansion"
PROJ09 = P + "proj09-new-people-flow"
PROJ10 = P + "proj10-marriage-childcare"
PROJ11 = P + "proj11-work-style-reform"
PROJ13 = P + "proj13-rich-living"
PROJ16 = P + "proj16-medical-care"
PROJ17 = P + "proj17-health-promotion"
PROJ20 = P + "proj20-regional-revitalization"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "世界と戦える成長産業を、山口に集積",
    "GXで、世界の投資を呼び込む",
    "農林水産業を、世界で稼げる産業へ",
    "観光で、世界に選ばれる山口へ",
    "従業員の賃上げに取り組む企業を集中的に支援",
    "人材確保・マッチングを強化",
    "事業承継・経営革新・第二創業を後押し",
    "育ち、育てる「安心」\nここで育ちたい、子どもを産み育てたいと思える山口",
    "働ける「安心」\n都会から戻ってきても、ライフステージが変わっても、自分らしく活躍できる山口",
    "豊かに暮らせる「安心」\n住み慣れた地域で、便利に、快適に、安全に暮らし続けられる山口",
    "長く健やかに生きる「安心」\n赤ちゃんからお年寄りまで、誰もが健康で、元気に毎日を送れる山口",
]

EXPECTED_POLICY_AREAS = [
    "industry_and_economy",
    "environment_and_climate",
    "industry_and_economy",
    "urban_development_and_tourism",
    "industry_and_economy",
    "industry_and_economy",
    "industry_and_economy",
    "childcare_and_childrearing",
    "industry_and_economy",
    "urban_development_and_tourism",
    "health_welfare_and_community",
]

EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [PROJ01, PROJ03],
    [PROJ02],
    [PROJ05, PROJ08],
    [PROJ07],
    [PROJ04],
    [PROJ04],
    [PROJ04],
    [PROJ10],
    [PROJ09, PROJ11],
    [PROJ13, PROJ20],
    [PROJ16, PROJ17],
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


def test_all_11_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 12)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [FRONT]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（表面。県選管の選挙特設サイトで公表された候補者提出原稿の印刷イメージPDF）"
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


def test_headlines_achievements_and_other_candidates_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "動かす力",  # the headline slogan
        "稼ぐチカラで、未来をつくる",  # the tagline
        "押し上げる",  # the growth section title
        "しっかり支える",  # the security section title
        "チカラを生み出す土台の強化",  # the vertical banner
        "300件超の企業誘致",  # the achievements list
        "借入金は2,000億円超減少",  # the achievements list
        "有近",  # the other candidate's panel
        "大久保",  # the other candidate's panel
        "上関原発",  # the other candidate's items
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_projects_bidirectionally() -> None:
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/yamaguchi-prefecture/projects.json")
    }
    assert len(projects) == 20
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定であり" in record["extraction_note"]
    assert total_pairs == 16


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-yamaguchi-pref-2026-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert search["manifesto_source_ids_found"] == [FRONT, BACK]
    assert search["nonexistence_claim"] is False
    assert "段階3（Issue #1332）で2026年12月7日に完了し" in search["review_note"]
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
    assert packet["id"] == "evidence-manifesto-source-search-yamaguchi-pref-2026"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1332）で2026年12月7日に完了し" in result_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == FRONT
    assert review["candidate_name"] == "村岡 嗣政"
    assert review["promise_records_created"] == 11
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-07"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-yamaguchi-pref-2026-manifesto-review"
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
    assert terms[TERM_ID]["manifesto_source_ids"] == [FRONT, BACK]
    assert FRONT in terms[TERM_ID]["sources"]


def test_registry_totals_after_stage3() -> None:
    assert len(load_json("data/entities/executives/promises.json")) == 1002
    assert len(load_json("data/entities/executives/promise_evidence_packets.json")) == 1002
    assert len(load_json("data/entities/executives/manifesto_reviews.json")) == 79
    assert (
        len(load_json("data/entities/executives/manifesto_review_evidence_packets.json"))
        == 79
    )


def test_bulletin_sources_registered_at_stage1() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[FRONT]
    assert source["url"] == FRONT_URL
    assert source["organization"] == "山口県選挙管理委員会"
    assert "0e87a6f2" in source["notes"]
    assert "14e26d48" in by_id[BACK]["notes"]


def test_readme_records_stage3() -> None:
    readme = (ROOT / "data" / "reviewed" / "yamaguchi-prefecture" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "## Stage 3 (Issue #1332)" in readme
    assert SHA256 in readme
