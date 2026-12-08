"""Issue #1266: Gifu governor promises (cluster 29, stage 3).

The source is the official 2025 Gifu gubernatorial election
bulletin PDF as published on the prefectural election
commission's result page as the "record of the election
bulletin" (the candidates' submitted manuscripts printed as
submitted), located and registered at stage 1 and retrieved
again at stage 3 (3,283,589 bytes, SHA-256
01508f86fef991e975f62021e58518ad03a1f2a98bef554ea415009416420dda,
byte-identical to the stage-1 record). The PDF carries no
text layer, so the texts were transcribed visually from the
printed image and re-checked against enlarged crops.
Governor Ezaki's panel (page 1, lower half) carries the five
endorsing organisations, the slogan "安心と挑戦の岐阜県
共に未来を創る場所", an introductory statement (turning
around the deepening population decline so that Gifu is full
of security and excitement and draws people and goods, the
ten goals below will be pursued), the "10 goals" (goals 1-5
in the left column, goals 6-10 in the right column, with the
vertical pillar words "安心" / "ワクワク" between the
columns; each goal is a numbered heading plus two bulleted
concrete measures, the second closing with "等"), and a
career profile. The registration unit follows the bulletin's
own structure: each goal is one record with its heading and
both measures transcribed together (the Miyagi / Fukui
heading-plus-body precedent) -- ten records in total. The
introductory statement is the panel's overall intent, not
goal-level promises, and the slogan, the endorsements and
the profile are not records either; the other candidate's
panel (Wada Reiko, page 1 upper half) is a separate panel
and out of scope. The space before the closing "等" of each
second measure is transcribed as one full-width space, as
printed. No goal states a numeric target, a deadline, or a
funding method, so every record is a directional
commitment. The term started on 2025-02-06, but no official
progress evaluation of the individual bulletin goals has
been published (the creation strategy's implementation
status report publishes progress rates for the strategy's
measures and KPIs, not for the bulletin goals), so every
record is not_assessable (the Fukui governor / Ishikawa
governor / Toyama governor precedents). Stage 2 (PR #1273)
had already registered the strategy's 41 measures as
projects, so the ten promises were linked to 22 measures
bidirectionally (27 pairs), as inferred links from the goal
and measure wording (the Ishikawa / Fukui stage-3 pattern).
Governor Ezaki's two-focus, three-pillar framework is the
FY2026 budget compilation framework (confirmed at stage 2),
not part of the strategy's structure, so it is not a link
target; the 19 measures with no bulletin counterpart stay
unlinked with the position recorded. The review and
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

MUNICIPALITY_ID = "jp-local-210005"
TERM_ID = "jp-local-210005-executive-2025-02-06"
BULLETIN_ID = "gifu-pref-governor-election-2025-bulletin"
REVIEW_ID = "manifesto-review-jp-local-210005-2025"
SEARCH_ID = "manifesto-source-search-gifu-pref-2025"
SHA256 = "01508f86fef991e975f62021e58518ad03a1f2a98bef554ea415009416420dda"
BULLETIN_URL = "https://www.pref.gifu.lg.jp/uploaded/attachment/428858.pdf"

# The ten goals of Governor Ezaki's panel in the official
# bulletin PDF, in panel order (left column 1-5, right
# column 6-10), transcribed from the printed image: each
# goal is its numbered heading plus its two bulleted
# measures. Any wording drift against the panel must fail
# here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "1. 若者や女性が持てる力を発揮できる働き方や職場をつくる\n"
    "○柔軟な勤務時間の導入などにより、子育て中の女性や若者でも収入を得られる機会を拡大\n"
    "○ICTなどを活用した就労を推奨し、社会活動との両立や複数の仕事への就労を可能に　等",
    "2. 子どもを産み育てやすい環境やサポートシステムをつくる\n"
    "○妊娠・出産・育児について継続的に相談できる「お母さんフルサポートサービス」を構築\n"
    "○夫の育休制度の活用促進を図り、「イクメン支援制度」を整備する　等",
    "3. お年寄りや障がいがある方が活躍できる場や居場所をつくる\n"
    "○お年寄りや障がいのある方も働けるよう、業務を細分化する取り組みを推進\n"
    "○教育や文化の伝承・発信など地域社会を維持する取り組みを支援　等",
    "4. 災害などに強いインフラや医療・防災システムを整備する\n"
    "○自治会を基本とする防災訓練を継続的に実施し、高齢者や障がいのある方の移動方法を確立\n"
    "○県内にある医療資源を見直し、緊急医療対応システムを構築　等",
    "5. 鳥獣害のない里山を作り多様な価値を生む農業を推進する\n"
    "○広域の狩猟チームを編成するとともに、里山の手前で撃退する方法を確立\n"
    "○土づくりから見直すことで安全で美味しく付加価値の高い農業を実現　等",
    "6. 山林や堆肥などを活用したクリーンなエネルギーを供給する\n"
    "○バイオマス発電に提供可能となる林地残材の計画的搬出等、林業と連携した伐採体制を整備\n"
    "○端材、枝葉、堆肥を活用したエネルギー資源の開発や水力発電の推進　等",
    "7. 中堅中小企業の生産性を高め伝統産業の価値を発信する\n"
    "○働き方の多様化によって人材不足を解消し、生産性を向上\n"
    "○伝統産業を歴史遺産や観光資源と連動させることで価値を拡大し、ファン作りを行う　等",
    "8. 社会課題を解決し未来を拓く新たなビジネスや産業を生み出す\n"
    "○地域の耕作放棄地を活用し、教育や健康づくりにも活用できる観光・体験型農業施設を整備\n"
    "○先端技術を活用した新たな防災サービスや鳥獣害対策のシステムを開発し全国に普及　等",
    "9. 豊かな感性を育み多様な子どもが一緒に学ぶ教育を実現する\n"
    "○異年齢学級の実施を推進し、ソーシャルスキルを向上させるための環境を整備\n"
    "○学校教育における地域住民の関わりを増やすと共に、学校給食の安全性と質の向上を図る　等",
    "10. 文化や芸術、スポーツなど人生を豊かにする活動を促進する\n"
    "○学生や高齢者の無償化、低価格化を進め、気軽に文化や芸術に触れるプログラムを整備\n"
    "○廃校となった校舎や公民館の活用を容易にし、芸術文化活動を行う際のコスト削減を推進　等",
]

EXPECTED_POLICY_AREAS = [
    "industry_and_economy",
    "childcare_and_childrearing",
    "universal_city_and_inclusion",
    "safety_and_disaster_prevention",
    "industry_and_economy",
    "environment_and_climate",
    "industry_and_economy",
    "industry_and_economy",
    "education_and_human_development",
    "urban_development_and_tourism",
]

PROJECT_PREFIX = "jp-local-210005-project-2023-"

# Inferred promise -> project links (no official mapping has
# been published). All ten promises link; 22 of the 41
# measures are linked (27 pairs).
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [
        PROJECT_PREFIX + "gender-equality-society",
        PROJECT_PREFIX + "all-ages-society",
        PROJECT_PREFIX + "industry-hr",
    ],
    [
        PROJECT_PREFIX + "childrearing-community",
        PROJECT_PREFIX + "medical-care-childcare-hr",
        PROJECT_PREFIX + "gender-equality-society",
    ],
    [
        PROJECT_PREFIX + "disability-inclusion-society",
        PROJECT_PREFIX + "all-ages-society",
        PROJECT_PREFIX + "community-support-hr",
    ],
    [
        PROJECT_PREFIX + "disaster-crisis-resilience",
        PROJECT_PREFIX + "medical-care-services",
        PROJECT_PREFIX + "living-infrastructure",
    ],
    [
        PROJECT_PREFIX + "future-agriculture-rural",
        PROJECT_PREFIX + "environment-preservation",
    ],
    [
        PROJECT_PREFIX + "decarbonized-society",
        PROJECT_PREFIX + "future-forest",
    ],
    [
        PROJECT_PREFIX + "industry-vitality",
        PROJECT_PREFIX + "seiryu-brand",
        PROJECT_PREFIX + "sustainable-tourism",
    ],
    [
        PROJECT_PREFIX + "industry-vitality",
        PROJECT_PREFIX + "future-agriculture-rural",
        PROJECT_PREFIX + "disaster-crisis-resilience",
    ],
    [
        PROJECT_PREFIX + "seamless-education",
        PROJECT_PREFIX + "school-social-education",
        PROJECT_PREFIX + "furusato-education",
    ],
    [
        PROJECT_PREFIX + "seiryu-culture-arts",
        PROJECT_PREFIX + "sports-prefecture",
    ],
]

UNLINKED_PROJECT_SLUGS = [
    "industry-education",
    "digital-education",
    "sdgs-education",
    "global-education",
    "foreign-residents-society",
    "infectious-disease-resilience",
    "health-promotion-all-ages",
    "poverty-escape-support",
    "abuse-dv-prevention",
    "loneliness-isolation-measures",
    "employment-business-continuity",
    "crime-traffic-prevention",
    "regional-dispersion-environment",
    "public-transport-living-services",
    "digital-government",
    "admin-service-coordination",
    "industry-dx",
    "wide-area-network-infrastructure",
    "agriculture-forestry-fisheries-hr",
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


def test_all_10_goals_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 11)
    ]
    for index, record in enumerate(items, start=1):
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith("選挙公報（県選管の知事選結果ページ")
        assert f"目標{index}" in record["source_location"]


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


def test_slogan_intro_profile_and_other_candidate_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "共に未来を創る場所",  # the panel slogan
        "人口減少が深刻化する現状を転換し",  # introductory statement
        "自由民主党推薦",  # endorsing organisations
        "昭和39年",  # career profile
        "和田",  # the other candidate's panel is separate
        "あなたの暮らしを豊かに",  # the other candidate's slogan
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2025-02-06, but no official progress
    # evaluation of the individual bulletin goals has been
    # published (the strategy's status report evaluates the
    # strategy's measures and KPIs), so every record stays
    # not_assessable.
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_strategy_measures_bidirectionally() -> None:
    # Stage 2 (PR #1273) registered the creation strategy's
    # 41 measures as projects before stage 3, so the links
    # were made at registration time: ten promises link to 22
    # measures (27 pairs), inferred from the goal and measure
    # wording. No official promise<->project mapping has been
    # published, and the governor's FY2026 budget framework
    # (two focuses, three pillars each) is not a link target.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/gifu-prefecture/projects.json")
    }
    assert len(projects) == 41
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
        assert "推定して接続した" in record["extraction_note"]
        assert "接続は推定である" in record["extraction_note"]
        assert "予算編成の枠組み" in record["extraction_note"]
    assert total_pairs == 27
    # The measures with no bulletin counterpart stay unlinked.
    for slug in UNLINKED_PROJECT_SLUGS:
        assert projects[PROJECT_PREFIX + slug]["related_promise_ids"] == []


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-gifu-pref-2025-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert search["nonexistence_claim"] is False
    assert "段階3（Issue #1266）で2026年12月2日に完了" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]
    assert not any(
        action.startswith("段階3で") for action in search["next_actions"]
    )

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-gifu-pref-2025"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1266）で2026年12月2日に完了" in result_claim["statement"]
    found_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "manifesto_source_ids_found"
    )
    assert SHA256 in found_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "江崎 禎英"
    assert review["promise_records_created"] == 10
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
    assert packet["id"] == "evidence-gifu-pref-2025-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The unlinked measures stay tracked as an open question.
    assert any("未接続" in question for question in packet["open_questions"])

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]
    assert BULLETIN_ID in terms[TERM_ID]["sources"]


def test_registry_totals_after_stage3() -> None:
    assert len(load_json("data/entities/executives/promises.json")) == 1002
    assert len(load_json("data/entities/executives/promise_evidence_packets.json")) == 1002
    assert len(load_json("data/entities/executives/manifesto_reviews.json")) == 79
    assert (
        len(load_json("data/entities/executives/manifesto_review_evidence_packets.json"))
        == 79
    )


def test_bulletin_source_registered_from_the_official_page() -> None:
    # The bulletin source was registered at stage 1; stage 3
    # adds no catalog record.
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.111.0"
    assert len(catalog["records"]) == 494
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "岐阜県選挙管理委員会"
    assert "01508f86" in source["notes"]
