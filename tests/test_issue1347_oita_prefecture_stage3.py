"""Issue #1347 stage 3: Oita governor promises from the bulletin.

The source is the official 2023 Oita gubernatorial election
bulletin PDF as published on the prefectural election
commission's official site (the candidates' submitted
manuscripts printed as submitted), located and registered at
stage 1 and retrieved again at stage 3 (2 pages, 2,078,305
bytes, SHA-256
2a5cd852ff2df24a0ee4ca7d228295ac583fd98c3be43a88b6d99aeae7a
4d31b), byte-identical to the stage-1 record. The PDF carries
no text layer, so the texts were transcribed visually from the
printed image and re-checked against enlarged crops. Page 1
carries the other candidate's (Adachi Kiyoshi) panel; page 2
carries Governor Sato's panel: the headline "安心元気
未来創造", a message, the three pillars -- pillar 1 "安心元気"
(4 bullet items), pillar 2 "未来創造" (9 bullet items, 5 in
the left column and 4 in the right), pillar 3 "多様性を受け
入れる、支援を要する人に寄り添う社会" (6 bullet items) -- a
career profile, a banner citing his two terms as Oita City
mayor, and supporter-association / SNS information. The
registration unit follows the bulletin's own structure (the
Yamaguchi and Shimane governor precedents): each bullet item
is one record -- 19 records in total. The headline, the
message, the pillar banners and names, the career profile,
the achievements banner and the SNS information are stances,
labels or apparatus, not itemised promises. No item states a
numeric goal, a deadline or a funding method, so every record
is a directional commitment. No official progress evaluation
of the individual bulletin items has been published (the
prefecture's implementation report grades the plan's policies
and indicators, not the bulletin items), so every record is
not_assessable (the Yamaguchi governor precedent). Stage 2
(PR #1353) had already registered the Vision 2024 plan's
nineteen policies, so all 19 promises were linked
bidirectionally (22 pairs), as inferred links from the item
and policy wording. Oita City Mayor Adachi Shinya was elected
uncontested in 2023, so no bulletin was issued and there is no
stage-3 registration for the city. The review and promotion
judgement rests on the owner's 2026-11-15 delegation to Muse
and is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-440001"
TERM_ID = "jp-local-440001-executive-2023-04-28"
BULLETIN = "oita-pref-governor-election-2023-bulletin"
REVIEW_ID = "manifesto-review-jp-local-440001-2023"
SEARCH_ID = "manifesto-source-search-oita-pref-2023"
SHA256 = "2a5cd852ff2df24a0ee4ca7d228295ac583fd98c3be43a88b6d99aeae7a4d31b"
BULLETIN_URL = "https://www.pref.oita.jp/uploaded/attachment/2181168.pdf"

P = "jp-local-440001-project-2024-"
ANSHIN01 = P + "anshin01-disaster-resilience"
ANSHIN02 = P + "anshin02-environment"
ANSHIN03 = P + "anshin03-childcare"
ANSHIN04 = P + "anshin04-health-longevity"
ANSHIN05 = P + "anshin05-disability"
ANSHIN06 = P + "anshin06-diversity"
GENKI01 = P + "genki01-agri-forestry-fisheries"
GENKI02 = P + "genki02-industry"
GENKI03 = P + "genki03-tourism"
GENKI05 = P + "genki05-active-people"
GENKI06 = P + "genki06-culture"
GENKI07 = P + "genki07-sports"
MIRAI01 = P + "mirai01-transport"
MIRAI03 = P + "mirai03-carbon-neutral"
MIRAI04 = P + "mirai04-digital"
MIRAI05 = P + "mirai05-education"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "危機管理の徹底（新型コロナウイルス感染症・鳥インフルエンザなど）",
    "119番通報の一元化による消防広域ネットワーク（救急出動・搬送の時間短縮）",
    "災害などに強い県土（南海トラフ地震、台風などの降雨災害）",
    "環境保全（持続可能な自然環境）",
    "中小企業・小規模事業者の活性化、スタートアップ支援",
    "DX・デジタル化の推進",
    "地元で働くことができる産業の集積（企業誘致、宇宙港による宇宙産業）",
    "おんせん県おおいたの推進（広域観光、インバウンド）",
    "広域交通網の形成（中九州横断道路など）",
    "チャレンジおおいた（水素・EVなどによるカーボンニュートラル、ホーバークラフト、ドローン、空飛ぶ車、グリーンスローモビリティ）",
    "ブランド力のある農林水産業",
    "歴史文化、スポーツ、芸術振興による地域づくり（魅力ある大分県）",
    "学力・体力の定着と向上、STEAM（スティーム）教育、国際化、デジタル教育（子どもたちの夢を叶える）",
    "子どもを産み育てやすい環境をつくります。",
    "高齢者が元気に暮らせる社会をつくります。",
    "障がい者にやさしい社会をつくります。",
    "女性がしっかりと力を発揮し、生き生きと暮らせる社会をつくります。",
    "人権を尊重し、ともに支えあう優しさあふれる社会をつくります。",
    "誰一人として取り残すことなくひとりひとりを大切にする社会をつくります。",
]

EXPECTED_POLICY_AREAS = [
    "safety_and_disaster_prevention",
    "safety_and_disaster_prevention",
    "safety_and_disaster_prevention",
    "environment_and_climate",
    "industry_and_economy",
    "industry_and_economy",
    "industry_and_economy",
    "urban_development_and_tourism",
    "transport_infrastructure",
    "environment_and_climate",
    "industry_and_economy",
    "urban_development_and_tourism",
    "education_and_human_development",
    "childcare_and_childrearing",
    "health_welfare_and_community",
    "universal_city_and_inclusion",
    "universal_city_and_inclusion",
    "universal_city_and_inclusion",
    "universal_city_and_inclusion",
]

EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [ANSHIN01],
    [ANSHIN01],
    [ANSHIN01],
    [ANSHIN02],
    [GENKI02],
    [MIRAI04],
    [MIRAI01, GENKI02],
    [GENKI03],
    [MIRAI01],
    [MIRAI03, MIRAI04],
    [GENKI01],
    [GENKI06, GENKI07],
    [MIRAI05],
    [ANSHIN03],
    [ANSHIN04],
    [ANSHIN05],
    [GENKI05],
    [ANSHIN06],
    [ANSHIN06],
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


def test_all_19_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 20)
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
            "選挙公報（2ページ目。県選管公式サイトで公表された候補者提出原稿の印刷イメージPDF）"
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


def test_headlines_profile_and_other_candidate_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "力強い推進力",  # the message text
        "大分市政2期8年間の経験と実績",  # the achievements banner
        "佐藤樹一郎プロフィール",  # the career profile heading
        "昭和32年大分市生まれ",  # the career summary
        "安達",  # the other candidate's panel (page 1)
        "誰もが安心して住み続けたい大分県",  # the pillar 1 banner
        "知恵と努力が報われる大分県",  # the pillar 2 banner
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_policies_bidirectionally() -> None:
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/oita-prefecture/projects.json")
    }
    assert len(projects) == 19
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定であり" in record["extraction_note"]
    assert total_pairs == 22


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-oita-pref-2023-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert "段階3（Issue #1347）で2026年12月8日に完了し" in search["review_note"]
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
    assert packet["id"] == "evidence-manifesto-source-search-oita-pref-2023"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1347）で2026年12月8日に完了し" in result_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "佐藤 樹一郎"
    assert review["promise_records_created"] == 19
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
    assert packet["id"] == "evidence-oita-pref-2023-manifesto-review"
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
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "大分県選挙管理委員会"
    assert "2a5cd852" in source["notes"]


def test_city_mayor_has_no_stage3_registration() -> None:
    city_term = "jp-local-442011-executive-2023-04-23"
    assert not any(
        record["executive_term_id"] == city_term
        for record in load_json("data/entities/executives/promises.json")
    )
    searches = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_source_searches.json")
    }
    city_search = searches["manifesto-source-search-oita-city-2023"]
    assert city_search["result_status"] == "no_stable_primary_source_found"
    assert city_search["manifesto_source_ids_found"] == []


def test_readme_records_stage3() -> None:
    readme = (ROOT / "data" / "reviewed" / "oita-prefecture" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "## Stage 3 (governor promises)" in readme
    assert SHA256 in readme
