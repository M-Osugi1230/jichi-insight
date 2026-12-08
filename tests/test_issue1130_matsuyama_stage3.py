"""Issue #1130: Matsuyama mayor promises (cluster 22, stage 3).

The source is the official bulletin of the 15 November 2026
Matsuyama mayoral election (Matsuyama City Election Commission,
two pages).  During the election period the PDF was published on
the commission's current page; by the stage-1 check (2026-11-29)
the link had been removed and the official URL returned 404, so
the registration rests on the Wayback Machine capture of the
official URL (taken 2026-11-12, HTTP 200), re-acquired at stage 3
and verified byte-identical to the stage-1 registration
(4,526,645 bytes, SHA-256
d32036b5f240b0ab45d19a911cbd7bef57e191f23b2fa8248eaf9482372b7210)
-- provenance route (2) of the stage-3 criteria in
docs/VERIFICATION_CRITERIA.md.  Page 1 carries the panels of
Tanaka Erina and Kinoshita Go; Mayor Nakano Taisei's panel is the
upper half of page 2 (the lower half is the commission's voting
promotion, not a candidate panel), and all three candidate panels
are present in the capture.

The panel is a poster: the headline "物価高から、暮らしを守る。",
the slogan "実現する！ 新しい松山へ", the package label
"物価高騰対策 総額約30億円規模", three headed columns
（そだてる/まもる/かせぐ, each a topic label plus two commitment
sentences), the three numbered key policies (each a heading
statement plus one explanatory sentence), the eight policy themes
(each a theme name plus a one-line statement, framed as
"64分野／100の約束"), and a PROFILE (career history).  Following
the bulletin's own block structure, the registration unit is the
block: the three columns' bodies (the labels are topic slogans
that do not complete a commitment, so they stay in
source_location -- the Aomori pillar precedent), the three key
policies with heading and explanation together (the Iwate /
Yamagata City heading-plus-details precedent), and the eight
themes with the theme name as the first line (the name carries
the topic identity of the one-line statement).  That yields 14
records in the panel's printed order.  The headline, the slogan,
the PROFILE and the commission's promotion are not promises; the
panel has no itemised achievements section (the PROFILE prose
mentions "実績と人脈" but presents no achievement items), so no
achievement items were excluded.  The "総額約30億円規模" is the
scale of the whole anti-inflation package printed in the panel
header, not a numeric target or a funding statement for any
single block, so it is recorded in the notes and packets only.
The 100 promises themselves are not printed in the bulletin
(only the eight theme statements are), so nothing was
reconstructed from the "100の約束" framing.  No block states a
numeric target, a deadline or a funding method, so all 14
records are directional_commitment.  The term started on
2026-11-28, the day before registration, and no implementation
evidence exists yet, so every record is not_started (the
Kumamoto City forward-registration precedent).  The candidate
panels are image-only, so the texts were transcribed from
renderings (150 dpi full page, 300 dpi panel) with collation.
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

MUNICIPALITY_ID = "jp-local-382019"
TERM_ID = "jp-local-382019-executive-2026-11-28"
BULLETIN_ID = "matsuyama-city-mayor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-382019-2026"
SEARCH_ID = "manifesto-source-search-matsuyama-city-2026"

# The fourteen blocks of Mayor Nakano's panel in the official
# 2026 election bulletin (page 2), transcribed verbatim in
# printed order: the three anti-inflation columns (bodies only;
# the labels そだてる/まもる/かせぐ are kept in source_location),
# the three key policies (heading + explanation), and the eight
# policy themes (theme name + statement).  Any wording drift
# against the bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "小学校に合わせて、中学校給食費を通年無償化。\nシルバーパス・通院パス・通学支援と交通空白地域の解消。",
    "高齢者・子育て・ひとり親世帯に、市内の商店・商店街で使える買い物支援。\n医療・介護・保育・福祉事業者を支援。国・県と重複しない分野に重点化。",
    "中小企業の設備投資・デジタル化・販路拡大で賃上げを後押し。\n雇用を守り、賃上げに取り組む中小企業を緊急支援。",
    "堀之内公園から広がる松山らしいにぎわいづくり\n祭りやフリーマーケットから、商店街・道後への回遊と地域経済の活性化へ。",
    "JR松山駅周辺を、人が集い、使いやすい場所へ\n駅前の利便性を高め、スポーツ・文化・子育て支援の拠点整備を検討。",
    "交通空白をなくす。渋滞を減らし、道路を改善する。\n免許返納後の暮らしと通学を支え、渋滞交差点を重点改善。移動時間を短縮。",
    "子育て・学び\n学びを支援する未来はひらける。",
    "若者・挑戦\n若者が集い、挑戦が生まれるまちに。",
    "防災・安全\n命を守り、いつも安心して暮らせるまちに。",
    "医療・看護・福祉・介護\n必要なときに、医療・看護・福祉・介護支援につながる。",
    "移動・暮らし\n通院も買い物も、手続きも諦めない。",
    "仕事・所得\n働く人に、豊かさが届く松山へ。",
    "商売・産業\n地元の商いに、利益と次の担い手を。",
    "観光・交流\nまた来たい。もう一泊したい松山へ。",
]

EXPECTED_POLICY_AREAS = [
    "childcare_and_childrearing",
    "health_welfare_and_community",
    "industry_and_economy",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "transport_infrastructure",
    "childcare_and_childrearing",
    "education_and_human_development",
    "safety_and_disaster_prevention",
    "health_welfare_and_community",
    "transport_infrastructure",
    "industry_and_economy",
    "industry_and_economy",
    "urban_development_and_tourism",
]

PROJECT = "jp-local-382019-project-2025-{}"
EXPECTED_LINKS = {
    f"{TERM_ID}-promise-001": [
        PROJECT.format("seamless-childcare-support"),
        PROJECT.format("school-education"),
        PROJECT.format("mobility-environment"),
    ],
    f"{TERM_ID}-promise-002": [
        PROJECT.format("seamless-childcare-support"),
        PROJECT.format("elderly-welfare"),
        PROJECT.format("medical-health-system"),
    ],
    f"{TERM_ID}-promise-003": [
        PROJECT.format("human-resources-economy"),
        PROJECT.format("regional-industry"),
    ],
    f"{TERM_ID}-promise-004": [
        PROJECT.format("city-appeal"),
        PROJECT.format("regional-industry"),
        PROJECT.format("urban-space-vitality"),
    ],
    f"{TERM_ID}-promise-005": [
        PROJECT.format("transport-infrastructure"),
        PROJECT.format("urban-space-vitality"),
    ],
    f"{TERM_ID}-promise-006": [
        PROJECT.format("mobility-environment"),
        PROJECT.format("transport-infrastructure"),
    ],
    f"{TERM_ID}-promise-007": [
        PROJECT.format("seamless-childcare-support"),
        PROJECT.format("school-education"),
    ],
    f"{TERM_ID}-promise-008": [PROJECT.format("human-resources-economy")],
    f"{TERM_ID}-promise-009": [
        PROJECT.format("disaster-resilience"),
        PROJECT.format("fire-emergency-rescue"),
    ],
    f"{TERM_ID}-promise-010": [
        PROJECT.format("elderly-welfare"),
        PROJECT.format("community-welfare"),
        PROJECT.format("medical-health-system"),
    ],
    f"{TERM_ID}-promise-011": [
        PROJECT.format("mobility-environment"),
        PROJECT.format("dx-promotion"),
    ],
    f"{TERM_ID}-promise-012": [
        PROJECT.format("human-resources-economy"),
        PROJECT.format("regional-industry"),
    ],
    f"{TERM_ID}-promise-013": [
        PROJECT.format("human-resources-economy"),
        PROJECT.format("regional-industry"),
    ],
    f"{TERM_ID}-promise-014": [
        PROJECT.format("information-outreach"),
        PROJECT.format("city-appeal"),
    ],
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


def test_all_14_blocks_registered_verbatim_in_printed_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 15)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        # The source is the official bulletin itself, held as the
        # Wayback capture of the official URL whose digest matches
        # the stage-1 registration (stage-3 criterion (2)).
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith("選挙公報（全2ページ）・2ページ目")


def test_policy_area_distribution() -> None:
    items = records()
    assert [record["policy_area"] for record in items] == EXPECTED_POLICY_AREAS


def test_no_numeric_fields_beyond_the_bulletin() -> None:
    for record in records():
        assert record["statement_type"] == "directional_commitment"
        assert record["baseline"] is None
        # The panel states no per-block numeric target; the
        # "総額約30億円規模" is the whole package's scale printed
        # in the header, not any block's target or funding.
        assert record["target"] is None
        # The term end is never used as an implicit promise deadline.
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"


def test_headline_slogan_profile_and_promotion_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        # The headline and the framing slogan.
        "物価高から、暮らしを守る。",
        "実現する！ 新しい松山へ",
        "暮らしを支え、物価上昇を上回る所得増へ。",
        # The package label (recorded in notes/packets only).
        "総額約30億円規模",
        # The PROFILE (career history).
        "東京大学教育学部卒業",
        "愛媛県議会議員を2期7年3カ月",
        # The other candidates' panels (page 1).
        "田中エリナ",
        "木下ごう",
        # The commission's voting promotion (page 2, lower half).
        "投票に行こうにゃ",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_states_are_evidence_gated() -> None:
    # The term started on 2026-11-28, the day before the stage-3
    # registration; no implementation evidence exists yet, so no
    # record may claim to be under way.
    for record in records():
        assert record["progress_state"] == "not_started"
        assert record["related_project_ids"]


def test_project_links_are_exact_bidirectional_and_capped() -> None:
    items = {record["id"]: record for record in records()}
    for promise_id, project_ids in EXPECTED_LINKS.items():
        assert items[promise_id]["related_project_ids"] == project_ids

    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/matsuyama-city/projects.json")
    }
    for promise_id, project_ids in EXPECTED_LINKS.items():
        for project_id in project_ids:
            assert promise_id in projects[project_id]["related_promise_ids"]
    linked_promise_ids = {
        promise_id for project in projects.values() for promise_id in project["related_promise_ids"]
    }
    assert linked_promise_ids == set(EXPECTED_LINKS)

    packets = packets_by_subject()
    for promise_id in EXPECTED_LINKS:
        claims = {claim["field"]: claim for claim in packets[promise_id]["claims"]}
        link_claims = [
            claim
            for claim in packets[promise_id]["claims"]
            if claim["field"] == "related_project_ids"
        ]
        assert len(link_claims) == len(EXPECTED_LINKS[promise_id])
        for link_claim in link_claims:
            assert link_claim["decision"] == "needs_review"
            assert "low / inferred" in link_claim["review_note"]
        assert claims["progress_state"]["decision"] == "accepted"


def test_every_promise_has_one_packet_with_provenance() -> None:
    items = records()
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in items}
    for record in items:
        packet = packets[record["id"]]
        assert_valid("schemas/evidence_packet.schema.json", packet)
        fields = [claim["field"] for claim in packet["claims"]]
        assert "original_text" in fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        # The bulletin provenance (official URL's Wayback capture,
        # digest matched against the stage-1 registration,
        # image-only panels transcribed from renderings) travels
        # with every item.
        assert "選挙公報" in provenance["statement"]
        assert "d32036b5" in provenance["statement"]
        assert "Wayback" in provenance["statement"]
        assert set(provenance["source_ids"]) == {BULLETIN_ID}
        assert packet["open_questions"]


def test_review_search_and_term_reflect_the_registration() -> None:
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    assert len(reviews) == 79
    review = next(record for record in reviews if record["id"] == REVIEW_ID)
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "中野 泰誠"
    assert review["review_scope"] == "candidate_panel"
    assert review["statement_boundary"] == "mixed"
    assert review["segmentation_status"] == "segmented"
    assert review["promise_records_created"] == 14
    # The review rests on the owner's 2026-11-15 delegation to
    # Muse and is not recorded as the owner's own review.
    assert "2026-11-15" in review["review_note"]
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = load_json("data/entities/executives/manifesto_review_evidence_packets.json")
    review_packet = next(packet for packet in review_packets if packet["subject_id"] == REVIEW_ID)
    assert_valid("schemas/evidence_packet.schema.json", review_packet)
    provenance_claims = {claim["field"] for claim in review_packet["claims"]}
    assert "review_provenance" in provenance_claims
    delegation = next(
        claim for claim in review_packet["claims"] if claim["field"] == "review_provenance"
    )
    assert "2026-11-15" in delegation["statement"]
    assert review_packet["open_questions"]

    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    assert len(searches) == 101
    search = next(record for record in searches if record["id"] == SEARCH_ID)
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert BULLETIN_ID in search["checked_source_ids"]
    assert search["nonexistence_claim"] is False
    # The stage-1 note deferred extraction to stage 3; the note
    # now records the completed registration instead.
    assert "公約レコード14件を作成した" in search["review_note"]
    assert search["next_actions"]

    search_packets = load_json(
        "data/entities/executives/manifesto_source_search_evidence_packets.json"
    )
    search_packet = next(packet for packet in search_packets if packet["subject_id"] == SEARCH_ID)
    assert_valid("schemas/evidence_packet.schema.json", search_packet)

    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(record for record in terms if record["id"] == TERM_ID)
    assert term["manifesto_source_ids"] == [BULLETIN_ID]
    assert term["term_start"] == "2026-11-28"
    assert term["term_end"] == "2030-11-27"


def test_bulletin_source_record_points_at_the_official_url() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    # Stage 3 adds no catalog record for Matsuyama City (the
    # bulletin was registered at stage 1); the global version and
    # count pins live in the shared catalog tests.
    matsuyama_ids = sorted(
        record["id"]
        for record in catalog["records"]
        if record["municipality_key"] == "matsuyama-city"
    )
    assert matsuyama_ids == [
        "ehime-pref-mayor-term-expiry-list",
        "matsuyama-city-election-bulletin-page",
        "matsuyama-city-mayor-election-2026-bulletin",
        "matsuyama-city-mayor-election-2026-results",
    ]
    bulletin = next(r for r in catalog["records"] if r["id"] == BULLETIN_ID)
    assert bulletin["municipality_key"] == "matsuyama-city"
    assert bulletin["organization"] == "松山市選挙管理委員会"
    assert bulletin["url"].endswith("shicho_koho.pdf")
    assert bulletin["availability"] == "published"
    # The stage-1 catalog note carries the capture digest the
    # stage-3 acquisition was verified against.
    assert "d32036b5f240b0ab45d19a911cbd7bef57e191f23b2fa8248eaf9482372b7210" in bulletin["notes"]
