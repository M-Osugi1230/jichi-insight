"""Issue #1167: Tokushima City mayor promises (cluster 23, stage 3).

The source is the official bulletin of the 7 April 2024
Tokushima City mayoral election.  No standalone bulletin PDF or
bulletin page survives on the city's official site (re-checked
2026-11-29), and the Wayback Machine CDX listing holds no
bulletin page or PDF under the official domain.  The Election
Commission's own official record, the "令和6年度徳島市長選挙
結果調", reproduces the bulletin itself as reference material (2)
(printed pages 32-33 = PDF pages 36-37; the candidate panels are
on page 32 and page 33 is the commission's voting promotion).
The reproduction carries both candidates' panels
（遠藤あきよし / ふくやま守）, matching the official count
(Endo 48,292 votes, Fukuyama 35,218, valid votes 83,510), the
bulletin's own imprint states that it reproduces the candidates'
submitted manuscripts reduced in size, and the same record
documents the bulletin's issuance (122,553 copies distributed
1-5 April 2024).  The record PDF (37 pages, 1,982,791 bytes,
SHA-256 7dbe5b50259acfc170d3c24b85a2047a1398dfeaaf9bb0a5e3572910
c06a301c) is byte-identical to its Wayback Machine capture of
2 July 2024.  Following the Kawasaki precedent (a bulletin
reproduced in the commission's official election record adopted
as the primary source), the reproduction is registered as the
source -- provenance route: the commission's own official
record.

Mayor Endo Akiyoshi's panel is the lower half of printed
page 32: the headline "徳島市の信頼を取りもどす
遠藤あきよしの約束", a circular badge, two black-box labels,
six numbered sections of bulleted items (4 + 5 + 10 + 3 + 2 + 1
= 25 items), a prose message about the Awa Odori with a logo,
and the candidate's photo and vertical name.  The registration
unit is the bullet.  Three bullets could not be transcribed
with certainty at the reproduction's resolution (the embedded
panel image is only 409x611 pixels): section 1 item 3, section
2 item 3 and section 5 item 2 each contain glyphs that cannot
be fixed without guessing, so -- per docs/PROMISE_EXTRACTION.md
(never complete an unreadable character by conjecture) -- those
three items are NOT registered; their positions and the reason
are recorded in the segmentation review and its evidence
packet.  The remaining 22 items are registered in panel order.
The headline, badge, black-box labels, the prose message and
the logo are not promises; the panel presents no itemised
achievements section, so no achievement items were excluded.
No item states a numeric target, a deadline or a funding
method, so all 22 records are directional_commitment.  The
term is under way (started 2024-04-18), but no promise-level
implementation determination has been made -- the stage-2
plan evaluations are policy-level official evaluations and are
not converted into promise progress -- so every record stays
not_assessable (the Takamatsu precedent).  The panel is
image-only, so the texts were transcribed from renderings
(200 dpi / 300 dpi) and from the embedded image at multiple
magnifications with collation.  The review and promotion
judgement rests on the owner's 2026-11-15 delegation to Muse
and is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

TERM_ID = "jp-local-362018-executive-2024-04-18"
BULLETIN_ID = "tokushima-city-mayor-election-2024-bulletin"
REVIEW_ID = "manifesto-review-jp-local-362018-2024"
SEARCH_ID = "manifesto-source-search-tokushima-city-2024"
BULLETIN_SHA256 = "7dbe5b50259acfc170d3c24b85a2047a1398dfeaaf9bb0a5e3572910c06a301c"
BULLETIN_URL = (
    "https://www.city.tokushima.tokushima.jp/shisei/senkyo/kekka.files/"
    "R06.shityoukekkashirabe.pdf"
)

# The 22 bulleted items of Mayor Endo's panel whose transcription
# is certain, in the panel's presented order (sections 1-6; the
# unregistered items are section 1 item 3, section 2 item 3 and
# section 5 item 2).  Any wording drift against the bulletin
# reproduction must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "徹底した情報公開",
    "アミコビル徹底検証を行い、徳島市からの補助金、行政賃貸の家賃を透明化する",
    "行財政改革の取り組み強化",
    "中央卸売市場の改革",
    "徳島駅北口ゲート",
    "万代埠頭の充実",
    "観光バスの駐車場の整備",
    "「学校給食費」「子どもの医療費」の無償化に挑戦します",
    "保育施設の充実",
    "学童保育の拡充",
    "小中学校、公民館やコミュニティーセンターのトイレの洋式化",
    "体育館のエアコン整備（避難所となるためにも必要）",
    "老朽化した施設の計画的な改革、修繕",
    "夜間休日急病診療所の充実",
    "地域包括支援センターの拡充を目指す",
    "子育て世代への支援",
    "定期健診ガン検診の受診率向上を目指す",
    "避難所の設置",
    "防災避難訓練の充実、意識改革\n災害の危険性を認識してもらう",
    "自主防災組織への支援、消防設備、\n消防体制の充実",
    "広域化（周辺市町村から希望があれば広域での整備に応じます。経験があるので時間はかからない）",
    "行政のDX化（行かない、待たない、書かなくていい市役所の実現）",
]

EXPECTED_POLICY_AREAS = [
    "fiscal_administrative_reform",
    "fiscal_administrative_reform",
    "fiscal_administrative_reform",
    "industry_and_economy",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "transport_infrastructure",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "education_and_human_development",
    "education_and_human_development",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "childcare_and_childrearing",
    "health_welfare_and_community",
    "safety_and_disaster_prevention",
    "safety_and_disaster_prevention",
    "safety_and_disaster_prevention",
    "environment_and_climate",
    "fiscal_administrative_reform",
]

_PROJECT = "jp-local-362018-project-2025-"
EXPECTED_LINKS = {
    f"{TERM_ID}-promise-002": [_PROJECT + "compact-city-development"],
    f"{TERM_ID}-promise-004": [_PROJECT + "commerce-industry"],
    f"{TERM_ID}-promise-005": [_PROJECT + "compact-city-development"],
    f"{TERM_ID}-promise-007": [_PROJECT + "tourism-exchange"],
    f"{TERM_ID}-promise-008": [_PROJECT + "child-rearing-support"],
    f"{TERM_ID}-promise-009": [_PROJECT + "child-rearing-support"],
    f"{TERM_ID}-promise-010": [_PROJECT + "child-rearing-support"],
    f"{TERM_ID}-promise-011": [_PROJECT + "trusted-education-environment"],
    f"{TERM_ID}-promise-012": [_PROJECT + "trusted-education-environment"],
    f"{TERM_ID}-promise-014": [_PROJECT + "health-promotion"],
    f"{TERM_ID}-promise-015": [_PROJECT + "elderly-welfare"],
    f"{TERM_ID}-promise-016": [_PROJECT + "child-rearing-support"],
    f"{TERM_ID}-promise-017": [_PROJECT + "health-promotion"],
    f"{TERM_ID}-promise-018": [_PROJECT + "disaster-prevention"],
    f"{TERM_ID}-promise-019": [_PROJECT + "disaster-prevention"],
    f"{TERM_ID}-promise-020": [_PROJECT + "fire-emergency"],
    f"{TERM_ID}-promise-021": [_PROJECT + "recycling-waste"],
}
# Five promises have no directly corresponding stage-2 policy:
# information disclosure, administrative reform, Bandai wharf,
# ageing facilities in general, and the DX item (the plan has no
# DX policy).  Their packets state this explicitly.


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


def test_all_22_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 23)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == "jp-local-362018"
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        # The source is the election bulletin itself (the top of
        # the source hierarchy), reproduced in the commission's
        # official record and byte-identical to its 2024 Wayback
        # capture, so the record-level grading is high.
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"


def test_policy_area_distribution() -> None:
    items = records()
    assert [record["policy_area"] for record in items] == EXPECTED_POLICY_AREAS


def test_no_numeric_content_was_invented() -> None:
    # None of the 22 items states a numeric target, a deadline
    # or a funding method; nothing may be registered for them.
    for record in records():
        assert record["statement_type"] == "directional_commitment"
        assert record["baseline"] is None
        assert record["target"] is None
        # The term end is never used as an implicit promise deadline.
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None


def test_framing_message_and_unreadable_items_were_not_registered() -> None:
    items = records()
    texts = [record["original_text"] for record in items]
    for non_promise_line in (
        # The headline and framing labels.
        "徳島市の信頼を取りもどす",
        "市政をリセット",
        "県市協調",
        "新しい徳島市をつくる",
        # The prose message about the Awa Odori (a greeting, not
        # an itemised policy statement).
        "阿波おどり大好きやね",
        "観光客を呼び込み",
    ):
        assert all(non_promise_line not in text for text in texts)
    # The three bullets whose glyphs cannot be fixed at the
    # reproduction's resolution are deliberately absent; each is
    # identifiable by a distinctive fragment that appears in no
    # registered text.
    for unreadable_fragment in (
        "市民のための市役所に",  # section 1 item 3
        "文化会館の改革",  # section 2 item 3
        "マリンピア沖洲",  # section 5 item 2
    ):
        assert all(unreadable_fragment not in text for text in texts)


def test_progress_states_are_evidence_gated() -> None:
    # No promise-level implementation determination has been
    # made; the stage-2 plan evaluations are policy-level and
    # are not converted into promise progress.
    for record in records():
        assert record["progress_state"] == "not_assessable"
    items = {record["id"]: record for record in records()}
    # Two generic items cannot be assessed even in principle.
    assert items[f"{TERM_ID}-promise-013"]["assessability"] == "not_assessable"
    assert items[f"{TERM_ID}-promise-016"]["assessability"] == "not_assessable"


def test_project_links_are_exact_bidirectional_and_capped() -> None:
    items = {record["id"]: record for record in records()}
    for promise_id, project_ids in EXPECTED_LINKS.items():
        assert items[promise_id]["related_project_ids"] == project_ids
    for promise_id, record in items.items():
        if promise_id not in EXPECTED_LINKS:
            assert record["related_project_ids"] == []

    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/tokushima-city/projects.json")
    }
    for promise_id, project_ids in EXPECTED_LINKS.items():
        for project_id in project_ids:
            assert promise_id in projects[project_id]["related_promise_ids"]
    linked_promise_ids = {
        promise_id
        for project in projects.values()
        for promise_id in project["related_promise_ids"]
    }
    assert linked_promise_ids == set(EXPECTED_LINKS)

    packets = packets_by_subject()
    for promise_id in EXPECTED_LINKS:
        claims = {claim["field"]: claim for claim in packets[promise_id]["claims"]}
        link_claim = claims["related_project_ids"]
        assert link_claim["decision"] == "needs_review"
        assert "low / inferred" in link_claim["review_note"]


def test_every_promise_has_one_packet_with_provenance() -> None:
    items = records()
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in items}
    for record in items:
        packet = packets[record["id"]]
        assert_valid("schemas/evidence_packet.schema.json", packet)
        fields = [claim["field"] for claim in packet["claims"]]
        assert "original_text" in fields
        assert "progress_state" in fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        # The bulletin provenance (reproduced in the commission's
        # official record; the record PDF is byte-identical to
        # its Wayback capture of 2024-07-02) travels with every
        # item.
        assert "選挙公報" in provenance["statement"]
        assert BULLETIN_SHA256 in provenance["statement"]
        assert "high" in provenance["statement"]
        assert set(provenance["source_ids"]) == {BULLETIN_ID}
        assert packet["open_questions"]


def test_bulletin_source_record_points_at_the_official_record() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.107.0"
    assert len(catalog["records"]) == 469
    bulletin = next(r for r in catalog["records"] if r["id"] == BULLETIN_ID)
    assert bulletin["municipality_key"] == "tokushima-city"
    assert bulletin["organization"].startswith("徳島市選挙管理委員会")
    # The registered URL is the official record PDF itself; the
    # notes record the full provenance chain and the SHA-256.
    assert bulletin["url"] == BULLETIN_URL
    assert BULLETIN_SHA256 in bulletin["notes"]
    assert "122,553部" in bulletin["notes"]


def test_review_search_and_term_reflect_the_registration() -> None:
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    review = next(record for record in reviews if record["id"] == REVIEW_ID)
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "遠藤 彰良"
    assert review["review_scope"] == "candidate_panel"
    assert review["statement_boundary"] == "mixed"
    assert review["segmentation_status"] == "segmented"
    # 25 bullets exist; 3 are unregistered because their glyphs
    # cannot be fixed without guessing.
    assert review["promise_records_created"] == 22
    assert "判読を確定できなかった3項目" in review["review_note"]
    # The review is the delegated review by Muse under the
    # owner's 2026-11-15 delegation, never the owner's own.
    assert "委任" in review["review_note"]

    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(record for record in searches if record["id"] == SEARCH_ID)
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert BULLETIN_ID in search["checked_source_ids"]
    assert search["nonexistence_claim"] is False

    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(record for record in terms if record["id"] == TERM_ID)
    assert term["manifesto_source_ids"] == [BULLETIN_ID]
    assert term["term_start"] == "2024-04-18"
    assert term["term_end"] == "2028-04-17"
