"""Issue #1376 stage 3: Naha City mayor promises from the bulletin.

The source is the official bulletin PDF of the 24th Naha
City mayoral election as published on the city election
commission's official site (the candidates' submitted
manuscripts printed as submitted), located and registered
at stage 1 and retrieved again at stage 3 (2 pages,
5,946,175 bytes, SHA-256
3f608ab475a685b57b8b91b9ee47cdcaf200b5c4f9e724f939ea381f2ab51777),
byte-identical to the stage-1 record. The PDF carries no
text layer, so the texts were transcribed visually from the
printed image and re-checked against enlarged crops. Page
1's upper panel carries Mayor Chinen's panel: the
headlines, a first-term achievements block (five checked
items), the "8 promises" (eight items with circular field
tags, arranged in two columns), a closing message, the "5
seeds for the future" (five leaf-marked items), a career
profile, a portrait and QR / party apparatus. Page 1's
middle and lower panels carry Yoshimine Ryo's and Kudeken
Sachiko's panels; page 2's upper panel carries Yajima
Kento's. The registration unit follows the bulletin's own
structure: the eight "8 promises" items and the five "seeds"
items are one record each -- 13 records in total, the eight
in the panel's row-wise order. The field tags are field
labels and are not part of the promise texts (the Kagoshima
governor precedent for field headings). The headlines, the
closing message, the achievements block (first-term
results, the Sendai City precedent), the profile and the
apparatus are not itemised promises. No item states a
numeric goal, a deadline or a funding method, so every
record is a directional commitment. No official progress
evaluation of the individual bulletin items has been
published, so every record is not_assessable. No project
links are made: the city's 5th Comprehensive Plan is
registered at Phase 15 identity level only, with no stage-2
projects (the Matsue / Yamaguchi / Kagoshima City
precedents), and the prefectural plan belongs to a
different municipality. The mayoral bulletin is an
optional-issuance bulletin under Article 172-2 of the
Public Offices Election Act; its issuance by the city
election commission is confirmed from the bulletin itself,
but the title and text of the authorising city ordinance
could not be identified from official online sources in the
stage-3 check and remain an open question in the packets.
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

MUNICIPALITY_ID = "jp-local-472018"
TERM_ID = "jp-local-472018-executive-2026-11-16"
BULLETIN = "naha-city-mayor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-472018-2026"
SEARCH_ID = "manifesto-source-search-naha-city-2026"
SHA256 = "3f608ab475a685b57b8b91b9ee47cdcaf200b5c4f9e724f939ea381f2ab51777"
BULLETIN_URL = "https://www.city.naha.okinawa.jp/_res/projects/default_project/_page_/001/012/245/senkyokouhou.pdf"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "市民の暮らしを支え地域経済を守る",
    "グローバル教育でこどもたちの未来を拓く",
    "GW2050 PROJECTSで那覇の新たな活力を創出",
    "観光の力を市民の暮らしにも活かす",
    "市役所の手続きをもっと便利にする",
    "高齢者が、住み慣れた地域で安心して暮らせるよう支える",
    "人口減少対策で、子育て世代が住み続けられるまちへ",
    "パークPFIで公園ににぎわいと笑顔を",
    "那覇軍港の早期移設と跡地利用の推進",
    "LRT導入と次世代公共交通の推進",
    "土地の高度利用と都市機能の集積",
    "密集市街地の解消と住環境の向上で安全なまちへ",
    "省エネ・再エネによる脱炭素社会の実現",
]

EXPECTED_POLICY_AREAS = [
    "industry_and_economy",
    "education_and_human_development",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "fiscal_administrative_reform",
    "health_welfare_and_community",
    "childcare_and_childrearing",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "transport_infrastructure",
    "urban_development_and_tourism",
    "safety_and_disaster_prevention",
    "environment_and_climate",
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


def test_all_13_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 14)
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
            "選挙公報（第1ページ上段。市選管公式サイトで公表された候補者提出原稿の印刷イメージPDF）"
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
        "市民のために",  # the headline
        "思いやりと寛容の心で",  # the closing message
        "給食費無償化を実現",  # the achievements block
        "新那覇市立病院を開院",  # the achievements block
        "吉嶺",  # another candidate's panel (page 1, middle)
        "久手堅",  # another candidate's panel (page 1, lower)
        "矢島",  # another candidate's panel (page 2, upper)
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_for_plan_review_level_city() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "事業接続は行っていない" in record["extraction_note"]
        assert "自治体が異なるため接続していない" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-naha-city-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert packet["id"] == "evidence-manifesto-source-search-naha-city-2026"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1376）で2026年12月9日に完了し" in result_claim["statement"]
    assert any("条例" in question for question in packet["open_questions"])

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "知念 覚"
    assert review["review_scope"] == "candidate_panel"
    assert review["promise_records_created"] == 13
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
    assert packet["id"] == "evidence-naha-city-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    assert any("条例" in question for question in packet["open_questions"])

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN]


def test_bulletin_source_registered_at_stage1() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN]
    assert source["url"] == BULLETIN_URL
    assert "3f608ab4" in source["notes"]
