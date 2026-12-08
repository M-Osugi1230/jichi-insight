"""Issue #1265: Nagano City mayor promises (cluster 29, stage 3).

Stage 1 registered Mayor Ogiwara Kenji's current term
(2025-11-11 to 2029-11-10, re-elected 2025-10-26 with 78,076
votes) but closed the manifesto source search as
no_stable_primary_source_found: the city's current official
site, the search engines and the Wayback CDX index of the
election document folders known at the time
(documents/21740 and 21741, which hold only turnout and
ballot-count files) yielded no bulletin. Stage 3 re-searched
the Wayback Machine CDX index by enumerating the document
files on the city official domain by filename, and
identified the bulletin at the official URL
documents/21680/sichokoho.pdf (the same folder also holds the
city assembly by-election bulletin, sigihokoho.pdf). The
official URL was captured by the Wayback Machine on
2025-10-23, during the election period, with HTTP 200; the
capture (two pages, 2,168,079 bytes, SHA-256
f35858f972ecb30176c631bc00299f6574f72bc0152ab99d6c399c036a8f37da)
carries the printed masthead "Nagano City mayoral election
bulletin, Nagano City Election Commission". The official URL
itself now returns HTTP 404, so provenance rests on
verification-criteria route (2) -- the official URL's
Wayback Machine capture -- and the source record's URL is
that capture, following the Kanazawa City stage-3 precedent.

Mayor Ogiwara's panel occupies the middle of page 2: the
headline "Ogiwara Kenji -- Chapter Two -- policies and
initiatives", an introduction restating the first term's
three principles, a slogan, and four themes. Each theme has
a field label, a slogan, a subtitle, a "first-term
initiatives" column (achievements, not promises) and an
UPDATE column listing the second-term policies as
comma-separated items. The registration unit is one UPDATE
item per record (the Kanazawa, Toyama and Maebashi item
precedents): 13 + 6 + 9 + 8 = 36 records. The theme
headings themselves are not records and are kept in
policy_area grouping and source_location (the Fukuoka
Prefecture precedent). No item states a baseline, a
deadline or a funding method; the inbound item mentions a
figure (one million visitors) without a baseline, deadline
or funding, so no target is set (the Maebashi precedent),
and the childcare-fee item states no scope or start date
(the Kanazawa precedent), so every record is a directional
commitment. The term started on 2025-11-11, but no official
progress evaluation of the individual bulletin items has
been published, so every record is not_assessable. Nagano
City's Fifth Comprehensive Plan review is registered, but
its measures are not registered as project records, so no
project links are made. The first term's promises are out
of scope (the first term itself is not registered). The
panel is image-only (no text layer), so the texts were
transcribed from renderings (full pages at 200 dpi, the
panel at 300 dpi) with collation across resolutions. The
review and promotion judgement rests on the owner's
2026-11-15 delegation to Muse and is not recorded as the
owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-202011"
TERM_ID = "jp-local-202011-executive-2025-11-11"
BULLETIN_ID = "nagano-city-mayor-election-2025-bulletin"
RESULTS_ID = "nagano-city-mayor-election-2025-results"
REVIEW_ID = "manifesto-review-jp-local-202011-2025"
SEARCH_ID = "manifesto-source-search-nagano-city-2025"
SHA256 = "f35858f972ecb30176c631bc00299f6574f72bc0152ab99d6c399c036a8f37da"
OFFICIAL_URL = "https://www.city.nagano.nagano.jp/documents/21680/sichokoho.pdf"
BULLETIN_URL = "https://web.archive.org/web/20251023222937/" + OFFICIAL_URL

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    # Theme 1 (health, welfare, childcare)
    "安心・安全な出産支援",
    "健康増進・ボランティア活動等の支援",
    "5歳児健診の導入",
    "高齢者福祉の充実",
    "初期救急医療体制の維持",
    "医療・福祉・介護関係人材の育成・確保支援",
    "保育料無料化",
    "子どもの権利条例施行",
    "「みらいハッ！ケン」プロジェクトの充実",
    "子ども・若者の居場所づくり",
    "子ども・若者の相談体制の充実",
    "（仮称）こども・若者支援課の設置",
    "教育支援センターの機能強化",
    # Theme 2 (community, transport)
    "持続可能な交通の維持・確保へ向けた抜本的見直し",
    "市内交通の渋滞対策の推進",
    "自動運転等次世代交通システム導入の検討",
    "住民自治リフレッシュプロジェクト",
    "地域コミュニティの活性化",
    "（仮称）憩いと交流の場創出プロジェクト",
    # Theme 3 (economy)
    "産業立地ビジョンの早期実現",
    "大型商業施設の出店条件緩和",
    "遊休地活用・農地集約で強い農業を実現",
    "効率的な農業への機械化推進",
    "市内産品のブランド化推進",
    "（仮称）長野市経済活性化懇話会の設置",
    "インバウンド100万人誘致",
    "松代観光拠点整備",
    "ビッグハット・若里エリアの活性化",
    # Theme 4 (regions, culture, sports)
    "中山間地域の振興・支援",
    "災害に強いまちづくりの推進",
    "公園施設の魅力向上",
    "城山公園の再整備と周辺施設との一体的利用の強化",
    "「（仮称）未来NAGANOまちなか魅力向上プロジェクト」（中心市街地）",
    "南長野運動公園周辺のまちづくりの推進",
    "長野駅前再開発事業の推進",
    "新田町交差点付近再整備",
]

EXPECTED_POLICY_AREAS = [
    "childcare_and_childrearing",
    "health_welfare_and_community",
    "childcare_and_childrearing",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "education_and_human_development",
    "transport_infrastructure",
    "transport_infrastructure",
    "transport_infrastructure",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "industry_and_economy",
    "industry_and_economy",
    "industry_and_economy",
    "industry_and_economy",
    "industry_and_economy",
    "industry_and_economy",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "safety_and_disaster_prevention",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "transport_infrastructure",
]

EXPECTED_THEMES = [
    (1, "医療・福祉・子育て", "未来を育み、今を守り、また未来へ"),
    (2, "まちづくり・交通対策", "人の輪が力を生み、その力が輪を広げる"),
    (3, "経済振興", "地域で稼ぎ、地元へ還す経済"),
    (4, "地域・文化・スポーツ振興", "備えが安心を生み、安心が挑戦を可能にする"),
]

# Record index (1-based) -> (theme number, index within theme)
EXPECTED_THEME_POSITIONS = (
    [(1, i) for i in range(1, 14)]
    + [(2, i) for i in range(1, 7)]
    + [(3, i) for i in range(1, 10)]
    + [(4, i) for i in range(1, 9)]
)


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


def test_all_36_update_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 37)
    ]
    for record, (theme_no, index) in zip(
        items, EXPECTED_THEME_POSITIONS, strict=True
    ):
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        _, field_label, slogan = EXPECTED_THEMES[theme_no - 1]
        assert record["source_location"].startswith(
            "選挙公報（全2ページ）・2ページ目・中段のおぎわら健司候補欄"
        )
        assert (
            f"テーマ{theme_no}【{field_label}】「{slogan}」のUPDATE欄・第{index}項目"
            in record["source_location"]
        )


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
    # The inbound item mentions a figure but states no
    # baseline, deadline or funding, so no target is set.
    inbound = next(
        record
        for record in records()
        if record["original_text"] == "インバウンド100万人誘致"
    )
    assert "target は設定せず" in inbound["extraction_note"]


def test_headline_intro_achievements_and_office_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "おぎわら健司 〜第二章〜",
        "取組む4つのテーマ",
        "市民がキラキラ輝くために",
        # First-term achievement items are not promises.
        "待機児童ゼロの継続",
        "長野市保健所の設置",
        "基本政策はオフィシャルサイト",
        "選挙事務所",
    ):
        assert all(non_promise_line not in text for text in texts)
    # The theme headings themselves are not records either.
    for _, _, slogan in EXPECTED_THEMES:
        assert slogan not in texts


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_plan_projects_unregistered() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "第五次総合計画" in record["extraction_note"]
        assert "未登録のため事業接続は行っていない" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-nagano-city-2025-promise-" + subject_id.rsplit("-", 1)[1]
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


def test_search_is_source_registered_with_official_url_found() -> None:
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
    for checked in (
        "nagano-city-mayor-profile",
        "nagano-city-mayor-term-history",
        RESULTS_ID,
        "nagano-pref-term-expiry-list",
        BULLETIN_ID,
    ):
        assert checked in search["checked_source_ids"]
    assert SHA256 in search["review_note"]
    assert OFFICIAL_URL in search["review_note"]
    assert "公約レコード36件" in search["review_note"]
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
    assert review["candidate_name"] == "荻原 健司"
    assert review["promise_records_created"] == 36
    assert review["statement_boundary"] == "mixed"
    assert review["segmentation_status"] == "segmented"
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
    assert packet["id"] == "evidence-nagano-city-2025-manifesto-review"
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
    nagano_terms = [
        record
        for record in terms.values()
        if record["municipality_id"] == MUNICIPALITY_ID
    ]
    assert len(nagano_terms) == 1


def test_bulletin_source_record_points_at_official_wayback_capture() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    by_id = {record["id"]: record for record in catalog["records"]}
    bulletin = by_id[BULLETIN_ID]
    assert bulletin["url"] == BULLETIN_URL
    assert bulletin["organization"] == "長野市選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "2,168,079バイト" in bulletin["notes"]
    assert OFFICIAL_URL in bulletin["notes"]
    assert "HTTP 404" in bulletin["notes"]
    assert "公約レコード36件" in bulletin["notes"]


def test_shared_ledger_totals() -> None:
    promises = load_json("data/entities/executives/promises.json")
    assert len(promises) == 1018
    packets = load_json("data/entities/executives/promise_evidence_packets.json")
    assert len(packets) == 1018
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    assert len(reviews) == 81
