"""Issue #1188: Mito City mayor promises (cluster 25, stage 3).

Stage 1 could not locate the 2023 Mito mayoral election
bulletin on the city's current official pages and left the
manifesto search follow_up_required. The full stage-3 search
enumerated the city official site's attachment PDFs captured
by the Wayback Machine during the election period
(2023-04-16 to 2023-04-24) and identified the capture of
2023-04-18 of the official URL (uploaded/attachment/30553.pdf)
as the bulletin itself (two pages, 1,551,294 bytes, SHA-256
82e54be53eafb9a3a62abee9d964f5d08a0c05d0e7d18a3dfb619e43f21204ee);
the digest matches the copy published on the go2senkyo CDN,
which anchors the original under the verification criteria
(an official URL preserved in the Wayback Machine). The URL
is 404 on the current site. Mayor Takahashi Yasushi's panel
occupies the upper band of page 1: under the headline slogan
and an introductory paragraph, three numbered pillars
(1 安心してこどもを生み育てやすい環境をつくる /
2 働く場を創り、豊かなくらしを実現する / 3 命と健康、生活を守る),
each a heading plus ten numbered items, in vertical columns
running right to left. The registration unit follows the
bulletin's own structure: each pillar is one record with its
heading and ten items transcribed together (the Tochigi /
Kochi numbered-pillar precedents) -- three records in total.
The headline slogan and the introduction are not records.
Pillars contain item-level figures (30,000 yen per new
student, zero waiting children, 365-day operation, one new
centre, a 30 percent flood-damage reduction) but no pillar
states a single target, deadline, or funding method as a
whole, so every record is a directional commitment. The term
started on 2023-05-29, but no official progress evaluation of
the individual bulletin items has been published, so every
record is not_assessable. Mito City has no registered plan
projects, so no project links are made.

The stage-3 search also confirmed that the city's official
results page (candidate vote counts included) exists on the
current official site; it was registered as a source record
as search evidence. The mayor's vote count itself is not
registered in any record created or updated by this change:
the work order for this stage forbids treating the reported
67,194 votes as an officially confirmed value, so the count
stays only where stage 1 already carried it (the newspaper
source records and the term evidence packet, as a reported
figure). A later follow-up change (2026-12-02) rechecked the
city's official results page directly and upgraded the term
evidence packet to treat the count as officially confirmed;
that upgrade is outside this stage's records and
assertions. The panel is image-only, so the texts were
transcribed from renderings (full page at 200 dpi, the panel
at 300 and 400 dpi) with collation. The review and promotion
judgement rests on the owner's 2026-11-15 delegation to Muse
and is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-082015"
TERM_ID = "jp-local-082015-executive-2023-05-29"
BULLETIN_ID = "mito-city-mayor-election-2023-bulletin"
RESULTS_ID = "mito-city-mayor-election-2023-results"
COPY_ID = "mito-city-mayor-election-2023-bulletin-copy-go2senkyo"
REVIEW_ID = "manifesto-review-jp-local-082015-2023"
SEARCH_ID = "manifesto-source-search-mito-city-2023"
SHA256 = "82e54be53eafb9a3a62abee9d964f5d08a0c05d0e7d18a3dfb619e43f21204ee"
BULLETIN_URL = (
    "https://web.archive.org/web/20230418022112/"
    "https://www.city.mito.lg.jp/uploaded/attachment/30553.pdf"
)

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "安心してこどもを生み育てやすい環境をつくる\n"
    "①中学生の学校給食費無償化（小学生は段階的に実施）\n"
    "②第2子以降の保育料無償化（さらなる拡充も検討）\n"
    "③小中学校新入生応援金支給（一人3万円）\n"
    "④18歳までの医療費助成制度継続（さらなる拡充も検討）\n"
    "⑤子育て世帯に対する訪問型支援及び手続きのデジタル化\n"
    "⑥保育所待機児童ゼロの達成\n"
    "⑦低所得世帯の子どもの学習支援の拡充\n"
    "⑧水戸ならではの魅力ある教育の推進（学力向上、英会話力向上等）\n"
    "⑨学校施設の長寿命化型大規模改造及び体育館への空調設備\n"
    "⑩放課後学級待機児童ゼロの継続",
    "働く場を創り、豊かなくらしを実現する\n"
    "①企業誘致のための補助制度拡充\n"
    "②本社機能移転、サテライトオフィス等の誘致促進\n"
    "③起業支援、スタートアップ支援体制の強化\n"
    "④産業活性化コーディネーターの活用による中小企業支援\n"
    "⑤新たな誘致先用地確保のための制度づくり（条例の制定）\n"
    "⑥女性が活躍できる就業環境の創出\n"
    "⑦DX化による働き方改革及び生産性向上の推進\n"
    "⑧中心市街地活性化（MitoriOなどまちなか交流拠点を活用した"
    "にぎわい創出等）\n"
    "⑨観光振興（インバウンド観光、観光交流拠点の魅力づくり等）\n"
    "⑩農業の担い手育成による新規就農者数増",
    "命と健康、生活を守る\n"
    "①地域医療体制の維持・確保（公的病院等との連携強化）\n"
    "②休日夜間緊急診療所365日運営維持\n"
    "③感染症対策の強化（水戸市保健所組織及び人員体制強化等）\n"
    "④地域包括ケアシステムの構築（高齢者支援センターの運営充実）\n"
    "⑤介護予防・生活支援サービス等の推進\n"
    "⑥いきいき交流センター新設1か所\n"
    "⑦総合的防災体制強化（避難所・備蓄物資・情報連絡・要配慮者支援"
    "強化等）\n"
    "⑧那珂川緊急治水対策プロジェクトの推進\n"
    "⑨雨水排水施設整備促進（浸水被害30％軽減）\n"
    "⑩実効性のある広域避難計画の早期策定",
]

EXPECTED_POLICY_AREAS = [
    "childcare_and_childrearing",
    "industry_and_economy",
    "health_welfare_and_safety",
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
        assert record["target"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"


def test_headline_and_introduction_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "こども育む",
        "魁のまち・水戸",
        "すべての市民が安心と豊かさを実感できるまちへ",
        "若い世代から選ばれるまちとしていくためには",
        "政策の詳細及び公約の進捗状況はホームページへ",
        "昭和40年",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_city_projects_unregistered() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "水戸市の計画プロジェクトは未登録" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-mito-city-2023-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256 in provenance["statement"]


def test_search_closed_as_source_registered() -> None:
    searches = {
        record["id"]: record
        for record in load_json(
            "data/entities/executives/manifesto_source_searches.json"
        )
    }
    search = searches[SEARCH_ID]
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert search["nonexistence_claim"] is False
    assert search["confidence"] == "high"
    for checked in (BULLETIN_ID, RESULTS_ID, COPY_ID):
        assert checked in search["checked_source_ids"]
    assert SHA256 in search["review_note"]
    assert "公約レコード3件" in search["review_note"]

    packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert {claim["field"] for claim in packet["claims"]} == {
        "checked_source_ids",
        "manifesto_source_ids_found",
        "result_status",
    }
    assert any(
        "令和5年度事務報告書" in question for question in packet["open_questions"]
    )


def test_review_and_term_connection() -> None:
    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "高橋 靖"
    assert review["promise_records_created"] == 3
    assert review["review_status"] == "reviewed"
    assert "除外した実績項目は0件" in review["review_note"]
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-mito-city-2023-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
    }

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    term = terms[TERM_ID]
    assert term["manifesto_source_ids"] == [BULLETIN_ID]
    assert BULLETIN_ID in term["sources"]
    assert RESULTS_ID in term["sources"]


def test_new_source_records() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    bulletin = by_id[BULLETIN_ID]
    assert bulletin["url"] == BULLETIN_URL
    assert bulletin["organization"] == "水戸市選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "1,551,294バイト" in bulletin["notes"]

    results = by_id[RESULTS_ID]
    assert results["url"] == "https://www.city.mito.lg.jp/page/41017.html"
    assert "現存" in results["notes"]

    copy = by_id[COPY_ID]
    assert SHA256 in copy["notes"]
    assert "原典として採用しない" in copy["notes"]


def test_vote_count_not_registered_as_official_value() -> None:
    # The reported 67,194 votes must not appear in any record
    # this change created or rewrote (it remains only in the
    # stage-1 newspaper records / term evidence packet, as a
    # reported figure).
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    for source_id in (BULLETIN_ID, RESULTS_ID, COPY_ID):
        assert "67,194" not in by_id[source_id]["notes"]
    for record in records():
        assert "67,194" not in record["original_text"]
        assert "67,194" not in record["extraction_note"]
    searches = {
        record["id"]: record
        for record in load_json(
            "data/entities/executives/manifesto_source_searches.json"
        )
    }
    assert "67,194" not in searches[SEARCH_ID]["review_note"]
    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    assert "67,194" not in reviews[REVIEW_ID]["review_note"]
