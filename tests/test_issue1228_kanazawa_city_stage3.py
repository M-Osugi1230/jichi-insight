"""Issue #1228: Kanazawa City mayor promises (cluster 27, stage 3).

Stage 1 registered Mayor Murayama Takashi's current term and
obtained the 2026 Kanazawa City mayoral election bulletin
(two pages, issued by the city election commission) from the
public bulletin archive (go2senkyo), because no route to the
bulletin PDF could be found on the city's current official
site; the copy's authenticity was confirmed from the printed
masthead and its SHA-256 was recorded
(ded55947173addc643a4f7634ba337ac96377e0145f23d4fab530974e8533071,
7,343,545 bytes). Stage 3 re-checked the official URL:
enumerating the city official domain's attachments through
the Wayback Machine CDX index identified the official URL
(material/files/group/100/R8_senkyokoho_shichosen.pdf), whose
election-period capture of 2 March 2026 is byte-identical to
the archived copy (same SHA-256), while the official URL
itself now returns HTTP 404. Provenance therefore rests on
verification-criteria route (2) -- the official URL's Wayback
Machine capture with a matching digest -- and the source
record's URL was switched to that capture, keeping the
archive copy's URL in the record notes.

Mayor Murayama's panel occupies the lower half of page 1:
the headline 「新しく、金沢らしく。」 with a 「金沢市長・現職」
badge, an introductory statement of resolve, five policy
framework boxes (2 + 3 + 2 + 3 + 2 = 12 bulleted items), a
QR-code pointer to his record and policies, a profile block
and the campaign office address. The registration unit is
the bullet (the Tokushima City precedent); the framework
headings themselves are not records and are kept in
policy_area grouping and source_location (the Fukuoka
Prefecture precedent). Records follow the panel's row order:
the frameworks sit in two columns whose rows align (culture
and children on the first row, bustle and disaster on the
second, community on the third). The headline, the
introductory resolve, the QR pointer, the profile and the
office address are not promises. The panel has no itemised
achievements section (the introduction only refers to the
first term's work in prose), so no achievement items were
excluded. No item states a numeric target, a deadline or a
funding method (item 4 states the covered group and scope --
up to high-school students, including outpatient care -- but
no start date or funding), so every record is a directional
commitment. The Bank of Japan site appears in two frameworks
and is registered once per framework, following the printed
boundaries. The term started on 2026-03-13, but no official
progress evaluation of the individual bulletin items has
been published, so every record is not_assessable. Kanazawa
City's Future Co-Creation Plan review is registered, but the
plan's measures and major projects are not registered as
project records, so no project links are made. The first
term's promises are out of scope (the first term itself is
not registered). The panel is image-only (no text layer),
so the texts were transcribed from renderings (full page at
150 dpi, the panel at 300 dpi) with collation. The review
and promotion judgement rests on the owner's 2026-11-15
delegation to Muse and is not recorded as the owner's own
review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-172014"
TERM_ID = "jp-local-172014-executive-2026-03-13"
BULLETIN_ID = "kanazawa-city-mayor-election-2026-bulletin"
RESULTS_PAGE_ID = "kanazawa-city-mayor-election-2026-results-page"
RESULTS_ID = "kanazawa-city-mayor-election-2026-results"
REVIEW_ID = "manifesto-review-jp-local-172014-2026"
SEARCH_ID = "manifesto-source-search-kanazawa-city-2026"
SHA256 = "ded55947173addc643a4f7634ba337ac96377e0145f23d4fab530974e8533071"
OFFICIAL_URL = (
    "https://www4.city.kanazawa.lg.jp/material/files/group/100/"
    "R8_senkyokoho_shichosen.pdf"
)
BULLETIN_URL = "https://web.archive.org/web/20260302060541/" + OFFICIAL_URL
GO2SENKYO_URL = (
    "https://prod-cdn.go2senkyo.com/public/senkyo_koho/26436/"
    "20260308%E9%87%91%E6%B2%A2%E5%B8%82%E9%95%B7%E9%81%B8%E6%8C%99.pdf"
)

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "文化・スポーツ施設の利用や文化体験の市民負担を軽減",
    "日本銀行跡地や金沢駅もてなしドーム地下を市民の広場に",
    "テーマ別の「全天候型あそび場」を市内各所に整備",
    "高校生までの医療費（通院含む）を原則無償化",
    "さらなる子育て世代の負担軽減を検討",
    "日本銀行跡地を「マチ（にぎわい）の玄関口」として再生",
    "ナイトタイムエコノミーの強化で観光・地元消費拡大",
    "残る復旧事業を加速し、完全復旧を早期に実現",
    "帰宅困難者対策を強化",
    "豪雨時に排水ポンプを遠隔で稼働させる体制を構築",
    "地域コミュニティの中で、学生が学べる仕組みをつくる",
    "若者の「金沢への愛着」を高め、「住みたい」まちへ",
]

EXPECTED_POLICY_AREAS = [
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "safety_and_disaster_prevention",
    "safety_and_disaster_prevention",
    "safety_and_disaster_prevention",
    "education_and_human_development",
    "health_welfare_and_community",
]

EXPECTED_FRAMEWORKS = [
    "文化が暮らしに根付くまち・金沢へ",
    "文化が暮らしに根付くまち・金沢へ",
    "子どもの笑顔があふれるまち・金沢へ",
    "子どもの笑顔があふれるまち・金沢へ",
    "子どもの笑顔があふれるまち・金沢へ",
    "北陸随一のにぎわいのまち・金沢へ",
    "北陸随一のにぎわいのまち・金沢へ",
    "災害から命と暮らしを守るまち・金沢へ",
    "災害から命と暮らしを守るまち・金沢へ",
    "災害から命と暮らしを守るまち・金沢へ",
    "地域コミュニティが活発なまち・金沢へ",
    "地域コミュニティが活発なまち・金沢へ",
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


def test_all_12_bullets_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 13)
    ]
    for record, framework in zip(items, EXPECTED_FRAMEWORKS, strict=True):
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（全2ページ）・1ページ目・下段の村山たかし候補欄"
        )
        assert f"政策枠組み「{framework}」" in record["source_location"]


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


def test_headline_intro_profile_and_office_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "新しく、金沢らしく",
        "さらなる飛躍を目指します",
        "金沢市長・現職",
        "実績・政策について",
        "プロフィール",
        "慶應義塾大学",
        "選挙事務所",
        "問屋町",
    ):
        assert all(non_promise_line not in text for text in texts)
    # The framework headings themselves are not records either.
    for framework in set(EXPECTED_FRAMEWORKS):
        assert framework not in texts


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_city_projects_unregistered() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "未来共創計画" in record["extraction_note"]
        assert "未登録のため事業接続は行っていない" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-kanazawa-city-2026-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256 in provenance["statement"]
        assert OFFICIAL_URL in provenance["statement"]


def test_search_stays_source_registered_with_official_url_found() -> None:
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
    for checked in (RESULTS_PAGE_ID, RESULTS_ID, BULLETIN_ID):
        assert checked in search["checked_source_ids"]
    assert SHA256 in search["review_note"]
    assert OFFICIAL_URL in search["review_note"]
    assert "公約レコード12件" in search["review_note"]
    assert "HTTP 404" in search["review_note"]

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
    assert "未確認である（段階3で再確認する）" not in joined_questions
    assert "HTTP 404" in joined_questions


def test_review_and_term_connection() -> None:
    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "村山 卓"
    assert review["promise_records_created"] == 12
    assert review["review_status"] == "reviewed"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]
    assert "第1期" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-kanazawa-city-2026-manifesto-review"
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
    # The first term remains unregistered.
    kanazawa_terms = [
        record
        for record in terms.values()
        if record["municipality_id"] == MUNICIPALITY_ID
    ]
    assert len(kanazawa_terms) == 1


def test_bulletin_source_record_points_at_official_wayback_capture() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.111.0"
    assert len(catalog["records"]) == 494
    by_id = {record["id"]: record for record in catalog["records"]}
    bulletin = by_id[BULLETIN_ID]
    assert bulletin["url"] == BULLETIN_URL
    assert bulletin["organization"] == "金沢市選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "7,343,545バイト" in bulletin["notes"]
    assert OFFICIAL_URL in bulletin["notes"]
    assert GO2SENKYO_URL in bulletin["notes"]
    assert "HTTP 404" in bulletin["notes"]
    assert "公約レコード12件" in bulletin["notes"]


def test_shared_ledger_totals() -> None:
    promises = load_json("data/entities/executives/promises.json")
    assert len(promises) == 1002
    packets = load_json("data/entities/executives/promise_evidence_packets.json")
    assert len(packets) == 1002
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    assert len(reviews) == 79
