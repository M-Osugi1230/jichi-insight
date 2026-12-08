"""Issue #1247: Fukui City mayor promises (cluster 28, stage 3).

Stage 1 could not confirm the publication format of the
2023 Fukui City mayoral election bulletin from the city's
current official site, search engines, or the Wayback
Machine CDX index, so the manifesto search stayed
no_stable_primary_source_found (no nonexistence claim).
Stage 3 re-checked the city election commission's official
materials and found the bulletin itself reproduced in
chapter 10 "選挙公報" (printed pages 22-23) of the
commission's official election record for the 2023-12-10
election. The record PDF is still reachable from the city's
official election-results page (42 pages, 3,963,873 bytes,
SHA-256
fdfc2751f117c6ab2168bfe5b4bd6198afd141d127c53bc62b7a7491cdee1356,
retrieved 2026-12-02), and the printed masthead (令和5年
12月10日執行 福井市長選挙選挙公報・福井市選挙管理委員会)
confirms it is the commission-issued bulletin. Following
the Kawasaki City precedent, the reproduction in the
official record -- the bulletin content itself, printed
from the candidates' submitted manuscripts -- is registered
as the original source. No standalone bulletin PDF could be
found on the city's current official site at stage 1 or
stage 3.

Mayor Saigyo Shigeru's panel occupies the left half of
printed page 22: the headline 「大交流時代を拓く！」 (with a
"Next Stage!" badge), two slogan lines, an introductory
statement of resolve (strengthening the "scrum" with the
prefecture, business and agriculture/forestry/fisheries
circles), three themes (ふくいは楽しい！ / ふくいは安心！ /
ふくいは元気！) with two exclaimed items each (six items in
total), four pillar headings with subtitles (まちづくり /
しごと / くらし / 教育）, a profile and career block, and
website/social QR codes. The registration unit is the
item under each theme (the Kanazawa and Toyama City stage-3
precedents); the theme headings and the four pillar
headings/subtitles present a vision rather than itemised
commitments, so they are not records and are kept in
source_location grouping and the extraction notes (the
Fukuoka Prefecture pillar-heading precedent). The headline,
slogans, introductory resolve, profile/career and QR codes
are not promises either. The candidate was a newcomer, so
the panel has no itemised achievements section. No item
states a numeric target, a deadline or a funding method,
so every record is a directional commitment. The term
started on 2023-12-23, but no official progress evaluation
of the individual bulletin items has been published, so
every record is not_assessable. Fukui City's 8th
comprehensive plan review is registered, but the plan's
measures and KPIs are not registered as project records,
so no project links are made. The reproduced pages are
images whose text layer is not legible, so the texts were
transcribed from renderings (full page at 110 dpi, the
panel at 300 dpi, enlarged item crops) with collation.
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

MUNICIPALITY_ID = "jp-local-182010"
TERM_ID = "jp-local-182010-executive-2023-12-23"
BULLETIN_ID = "fukui-city-mayor-election-2023-bulletin"
PROFILE_ID = "fukui-city-mayor-profile"
RESULTS_ID = "fukui-city-mayor-election-2023-results"
REVIEW_ID = "manifesto-review-jp-local-182010-2023"
SEARCH_ID = "manifesto-source-search-fukui-city-2023"
SHA256 = "fdfc2751f117c6ab2168bfe5b4bd6198afd141d127c53bc62b7a7491cdee1356"
RECORD_URL = (
    "https://www.city.fukui.lg.jp/sisei/senkyo/kekka/"
    "senkyonokiroku_d/fil/R5sityou.pdf"
)

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "UIターン就職を増やす奨学金返還支援制度！",
    "スポーツ、音楽、ダンスでまちを元気に！",
    "子育て支援機能強化！",
    "子どもの居場所・遊び場づくり！",
    "買い物支援と移動支援で暮らしを支える！",
    "販路拡大と資材高対策で農家支援！",
]

EXPECTED_POLICY_AREAS = [
    "industry_and_economy",
    "urban_development_and_tourism",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "health_welfare_and_community",
    "industry_and_economy",
]

EXPECTED_THEMES = [
    "ふくいは楽しい！",
    "ふくいは楽しい！",
    "ふくいは安心！",
    "ふくいは安心！",
    "ふくいは元気！",
    "ふくいは元気！",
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


def test_all_6_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 7)
    ]
    for record, theme in zip(items, EXPECTED_THEMES, strict=True):
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（福井市選挙管理委員会「選挙の記録」第10章「選挙公報」再録・印刷ページ22）"
            "・左側の西行しげる候補欄"
        )
        assert f"テーマ「{theme}」" in record["source_location"]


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


def test_headline_slogans_pillars_and_profile_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "大交流時代を拓く",
        "ひとりぼっちにしない",
        "スクラム",
        "プロフィール",
        "金沢大学",
        "副市長",
    ):
        assert all(non_promise_line not in text for text in texts)
    # The theme headings and the pillar headings are not records either.
    for heading in (
        "ふくいは楽しい！",
        "ふくいは安心！",
        "ふくいは元気！",
        "まちは夢を描くキャンバス",
        "産業は地域のエンジン",
        "住みやすさは全国トップクラス",
        "こどもは未来のパイオニア",
    ):
        assert heading not in texts


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_city_projects_unregistered() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "第8次総合計画" in record["extraction_note"]
        assert "未登録のため事業接続は行っていない" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-fukui-city-2023-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256 in provenance["statement"]
        assert "選挙の記録" in provenance["statement"]


def test_search_now_source_registered_with_record_reproduction() -> None:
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
    assert "official_document_archive" in search["search_scopes"]
    for checked in (PROFILE_ID, RESULTS_ID, BULLETIN_ID):
        assert checked in search["checked_source_ids"]
    assert SHA256 in search["review_note"]
    assert "選挙の記録" in search["review_note"]
    assert "公約レコード6件" in search["review_note"]
    assert "単独PDF" in search["review_note"]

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
    joined_questions = " ".join(packet["open_questions"])
    assert "未確認であり、段階3で再確認する" not in joined_questions
    assert "選挙の記録" in joined_questions


def test_review_and_term_connection() -> None:
    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "西行 茂"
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
    assert packet["id"] == "evidence-fukui-city-2023-manifesto-review"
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

    term_packets = {
        packet["subject_id"]: packet
        for packet in load_json("data/entities/executives/evidence_packets.json")
    }
    term_packet = term_packets[TERM_ID]
    fields = {claim["field"] for claim in term_packet["claims"]}
    assert "manifesto_source_ids" in fields
    joined_questions = " ".join(term_packet["open_questions"])
    assert "公表形式（市公式サイトへの掲載の有無）は未確認" not in joined_questions


def test_bulletin_source_record_points_at_official_record_pdf() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    by_id = {record["id"]: record for record in catalog["records"]}
    bulletin = by_id[BULLETIN_ID]
    assert bulletin["url"] == RECORD_URL
    assert bulletin["organization"] == "福井市選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "3,963,873バイト" in bulletin["notes"]
    assert "公約レコード6件" in bulletin["notes"]


def test_shared_ledger_totals() -> None:
    promises = load_json("data/entities/executives/promises.json")
    assert len(promises) == 1002
    packets = load_json("data/entities/executives/promise_evidence_packets.json")
    assert len(packets) == 1002
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    assert len(reviews) == 79
    review_packets = load_json(
        "data/entities/executives/manifesto_review_evidence_packets.json"
    )
    assert len(review_packets) == 79
