"""Issue #1285: Shiga governor promises (cluster 30, stage 3).

The source is the official 2026 Shiga gubernatorial election
bulletin PDF as published on the prefectural election
commission's candidate-information page (the candidates'
submitted manuscripts printed as submitted), located and
registered at stage 1 and retrieved again at stage 3
(6,859,615 bytes, SHA-256
59f59111c3e3a2cbbbe2803f3e34f88f669fc4a2c538912d9bc5060d68
dfa5da, byte-identical to the stage-1 record). The PDF
carries no text layer, so the texts were transcribed
visually from the printed image and re-checked against
enlarged crops. Governor Mikazuki's panel (page 2, upper
half) carries the slogans "滋賀県をもっと元気に！" and
"ともにいきる健康しが", a website/QR notice, the
calligraphy "愛", bullet-marked items under six section
headings -- "ひとの健康" (6 items), "社会と経済の健康"
(6 items, two of them printed side by side on one line),
"自然の健康" (5 items, two of them side by side on one
line), "ひとづくり" (3 items), "次代の健康" (7 items) and
"ともにいきる「健康しが」基盤づくり" (3 items) -- a
circular badge "暮らし・経済への緊急対応" printed between
the "ひとづくり" and "次代の健康" sections, and a career
profile. The registration unit follows the bulletin's own
structure: each bullet-marked item is one record (30
records); the circular badge states a concrete response
commitment (an emergency response for livelihoods and the
economy, in light of the Middle East situation and price
rises), so it is registered as one further record with its
preamble -- 31 records in total. The slogans, the website
notice, the calligraphy and the profile are stances or
apparatus, not itemised promises; the other three
candidates' panels (Sakamoto and Tsubota on page 1, Osumi
on page 2 lower half) are separate panels and out of scope.
The quotation marks are transcribed as printed (" "), the
subscript "2" of "CO2" as a plain "2", the gap in the first
"ひとづくり" item as one full-width space, and the two-line
fourth "ひとの健康" item with its printed line break. The
registration order is the panel's left column first
("ひとの健康", "社会と経済の健康", "自然の健康"), then the
right column ("ひとづくり", "次代の健康"), with the badge
placed after "次代の健康" per its position on the right
side, and the foundations section last. No item states a
numeric target, a deadline, or a funding method, so every
record is a directional commitment. The term started on
2026-07-20, but no official progress evaluation of the
individual bulletin items has been published (the plan's
implementation status report publishes progress categories
for the plan's policy targets, not for the bulletin items),
so every record is not_assessable (the Fukui governor /
Ishikawa governor / Toyama governor precedents). Stage 2
(PR #1294) had already registered the implementation
plan's thirteen policies as projects, so 26 promises were
linked to 12 policies bidirectionally (29 pairs), as
inferred links from the item and policy wording (the
Ishikawa / Fukui stage-3 pattern). Policy 10 (sustainable
agriculture, forestry and fisheries) has no bulletin
counterpart and stays unlinked; five promises (the peace
item, the emergency-response badge, and the three
governance items of the foundations section) have no
corresponding policy and stay unlinked with the positions
recorded. The review and promotion judgement rests on the
owner's 2026-11-15 delegation to Muse and is not recorded
as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-250007"
TERM_ID = "jp-local-250007-executive-2026-07-20"
BULLETIN_ID = "shiga-pref-governor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-250007-2026"
SEARCH_ID = "manifesto-source-search-shiga-pref-2026"
SHA256 = "59f59111c3e3a2cbbbe2803f3e34f88f669fc4a2c538912d9bc5060d68dfa5da"
BULLETIN_URL = "https://www.pref.shiga.lg.jp/documents/29014/5618864.pdf"

# The thirty bullet items and the circular badge of Governor
# Mikazuki's panel, in registration order (left column, then
# right column, badge after "次代の健康"), transcribed from
# the printed image. Any wording drift against the panel
# must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "“いつでも、どこでも、安心”の地域医療・介護体制づくり",
    "健康づくりの推進 → 健康寿命の延伸へ！",
    "未来へ紡ぎ育てる福祉滋賀",
    "文化・芸術・アートやスポーツを通じた元気づくり\n→活かして観光や地域振興につなげる！！",
    "魅力ある公園づくり“THEシガパーク”",
    "人とすべての生きもの（動植物）との豊かな関わり",
    "滋賀の交通まちづくりの推進",
    "滋賀の産業の活性化（イノベーションの推進）",
    "社会資本の着実整備（維持管理含む）",
    "観光で活力“シガリズム”",
    "“北の近江”振興",
    "安全・安心の社会づくり",
    "“マザーレイク”琵琶湖の保全再生",
    "やまの健康2.0",
    "生物多様性保全の取組（“ネイチャーポジティブ”経済へ！）",
    "地域循環型社会づくり（廃棄物の適正処理含む）",
    "CO2ネットゼロ（気候変動・エネルギー対策）",
    "子ども・子ども・子ども　子どものために、子どもとともに",
    "子どもと若者の夢をはぐくむ",
    "滋賀の産業・医療福祉・地域社会を担うひとづくり",
    "“ジェンダー平等”人権尊重の滋賀づくり",
    "多文化共生の滋賀づくり",
    "共生（ともいき）の滋賀（社会）づくり",
    "平和への取組（戦争の記憶を風化させない）",
    "世界とつながり世界から選ばれる滋賀",
    "近江商人“三方よし”などの発信プロジェクト",
    "死ぬまでともに生きるプログラム",
    "中東情勢や物価高騰の影響を踏まえた暮らし・経済への緊急対応",
    "より良き滋賀の自治（民主主義）の追求（議会とともに）",
    "県行政と政策（づくり）のイノベーションへの挑戦",
    "広域行政への積極的関与",
]

EXPECTED_POLICY_AREAS = [
    "health_welfare_and_community",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "environment_and_climate",
    "transport_infrastructure",
    "industry_and_economy",
    "transport_infrastructure",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "safety_and_disaster_prevention",
    "environment_and_climate",
    "environment_and_climate",
    "environment_and_climate",
    "environment_and_climate",
    "environment_and_climate",
    "childcare_and_childrearing",
    "education_and_human_development",
    "education_and_human_development",
    "universal_city_and_inclusion",
    "universal_city_and_inclusion",
    "universal_city_and_inclusion",
    "international_engagement",
    "international_engagement",
    "industry_and_economy",
    "health_welfare_and_community",
    "industry_and_economy",
    "fiscal_administrative_reform",
    "fiscal_administrative_reform",
    "fiscal_administrative_reform",
]

PROJECT_PREFIX = "jp-local-250007-project-2023-"

# Inferred promise -> project links (no official mapping has
# been published). 26 promises link to 12 of the 13 policies
# (29 pairs); policy10-agriculture and five promises (index
# 24, 28, 29, 30, 31 in registration order) stay unlinked.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [PROJECT_PREFIX + "policy01-health"],
    [PROJECT_PREFIX + "policy01-health"],
    [PROJECT_PREFIX + "policy01-health"],
    [PROJECT_PREFIX + "policy01-health", PROJECT_PREFIX + "policy09-tourism"],
    [PROJECT_PREFIX + "policy01-health"],
    [PROJECT_PREFIX + "policy01-health"],
    [PROJECT_PREFIX + "policy06-transport"],
    [PROJECT_PREFIX + "policy08-industry"],
    [PROJECT_PREFIX + "policy05-infrastructure"],
    [PROJECT_PREFIX + "policy09-tourism"],
    [PROJECT_PREFIX + "policy09-tourism"],
    [PROJECT_PREFIX + "policy07-safety"],
    [PROJECT_PREFIX + "policy11-lake-environment"],
    [PROJECT_PREFIX + "policy11-lake-environment"],
    [PROJECT_PREFIX + "policy11-lake-environment"],
    [PROJECT_PREFIX + "policy12-climate"],
    [PROJECT_PREFIX + "policy12-climate"],
    [PROJECT_PREFIX + "policy02-children"],
    [PROJECT_PREFIX + "policy02-children", PROJECT_PREFIX + "policy03-education"],
    [PROJECT_PREFIX + "policy01-health", PROJECT_PREFIX + "policy08-industry"],
    [PROJECT_PREFIX + "policy04-coexistence"],
    [PROJECT_PREFIX + "policy04-coexistence"],
    [PROJECT_PREFIX + "policy04-coexistence"],
    [],
    [PROJECT_PREFIX + "policy13-learning"],
    [PROJECT_PREFIX + "policy08-industry"],
    [PROJECT_PREFIX + "policy01-health"],
    [],
    [],
    [],
    [],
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


def test_all_31_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 32)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（県選管の候補者等情報ページに掲載される候補者提出原稿の印刷イメージPDF）"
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


def test_slogan_profile_and_other_candidates_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "滋賀県をもっと元気に",  # the panel slogan
        "くわしい政策集はHPへ",  # the website notice
        "1971年生まれ",  # career profile
        "坂本",  # another candidate's panel (page 1)
        "坪田",  # another candidate's panel (page 1)
        "大隅",  # another candidate's panel (page 2, lower half)
        "交通税",  # other candidates' items
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    # The term started on 2026-07-20, and no official progress
    # evaluation of the individual bulletin items has been
    # published (the plan's status report evaluates the plan's
    # policy targets), so every record stays not_assessable.
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_plan_policies_bidirectionally() -> None:
    # Stage 2 (PR #1294) registered the implementation plan's
    # 13 policies as projects before stage 3, so the links
    # were made at registration time: 26 promises link to 12
    # policies (29 pairs), inferred from the item and policy
    # wording. No official promise<->project mapping has been
    # published.
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/shiga-prefecture/projects.json")
    }
    assert len(projects) == 13
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
        if expected_ids:
            assert "推定して接続した" in record["extraction_note"]
            assert "接続は推定である" in record["extraction_note"]
        else:
            assert "接続していない" in record["extraction_note"]
    assert total_pairs == 29
    # The policy with no bulletin counterpart stays unlinked.
    assert projects[PROJECT_PREFIX + "policy10-agriculture"][
        "related_promise_ids"
    ] == []


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-shiga-pref-2026-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert "段階3（Issue #1285）で2026年12月6日に完了" in search["review_note"]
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
    assert packet["id"] == "evidence-manifesto-source-search-shiga-pref-2026"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1285）で2026年12月6日に完了" in result_claim["statement"]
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
    assert review["candidate_name"] == "三日月 大造"
    assert review["promise_records_created"] == 31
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
    assert packet["id"] == "evidence-shiga-pref-2026-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    # The unlinked promises and the unlinked policy stay
    # tracked as open questions.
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
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "滋賀県選挙管理委員会"
    assert "59f59111" in source["notes"]
