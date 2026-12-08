"""Issue #1128: Takamatsu City mayor promises (cluster 21, stage 3).

The source is the official 2023 Takamatsu City mayoral election
bulletin itself. At stage 1 (Issue #1112) the bulletin could not
be verified as a primary source: it was issued and distributed
(documented in the city election commission's own results record:
photoengraved from the candidates' submitted manuscripts, 194,000
copies distributed by newspaper insert on 2023-04-17), but it was
not extant on the commission's current official page, no Wayback
capture of an official URL had been found, and the copy on the
private election site Seijiyama could not be digest-verified, so
the search closed as no_stable_primary_source_found.

At stage 3 the Wayback Machine CDX index was enumerated in full
for the city official domain's election section
(kurashi/shinotorikumi/senkyo/, 275 URLs) and for the unified
local election pages (touitsu_takamatsu/). The commission's guide
page "高松市議会議員選挙及び高松市長選挙 候補者情報（選挙公報）"
(updated 2023-04-16) was captured on 2023-04-19 and links the
mayoral bulletin PDF with the note "PDF：1,517KB"; the bulletin
PDF itself (20230423_kouhousityou.pdf at the official URL) was
captured on 2023-04-19 05:36:34 UTC (HTTP 200, application/pdf,
CDX digest 75O46HDZ2HOY63KJVT2BWJZYEHDXKIVG). The retrieved
capture is 1,553,504 bytes (1,517 KiB, matching the guide page),
2 pages, and byte-identical to the Seijiyama copy recorded at
stage 1 (SHA-256
3f123d4d869f23381631064261949f0026ad571063e3021928492aee3f4f0111),
so verification-criteria provenance routes (2) (archived capture
of the official URL) and (3) (a copy matching the archived
record's digest) are both satisfied. The live official URLs (the
guide page and the PDF) are both 404 today, so route (1) does not
apply. WARP holds no capture of either URL (the city site's 2023
WARP collections are 2023-03-08, before the proclamation, and
2023-12-02, after the election pages were removed); Common Crawl's
2023 crawls and archive.today hold no copy of the bulletin PDF
either, and no reprint in the Kagawa prefectural election
commission's publications was identified.

Mayor Onishi's panel (page 1, lower half) is a poster: the
headline "夢と誇りが持てる 世界都市・高松を目指して！", the
"3つの指向" (「独創」/「未来」/「世界」 -- stances for running the
city administration, not individual policy pledges), the
"7つの政策" (seven numbered policy headings, each with a
parenthesised subtitle and a short rhetorical lead-in, under the
list intro "住みやすい、働きやすい、子育てしやすいの三拍子で"),
and a profile box (Tokyo University graduate, Home Affairs
Ministry, four terms as mayor). Each of the seven headings stands
as a policy statement on its own, so the seven records are one
per heading in the panel's presented (numbered) order, following
the Okayama City precedent of registering the headings of a
poster panel whose items are the pledges. The headline, the
three stances and the profile are framing or career history, not
promises; no item presents a past achievement as a pledge, so
zero records were excluded as achievements. None of the seven
items states a numeric target, a deadline or a funding method,
so all seven are directional commitments with no target
registered. The bulletin is entirely image-based (no text layer),
so the texts were transcribed from 200/400 dpi renderings and
collated across resolutions.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

TERM_ID = "jp-local-372013-executive-2023-05-02"
BULLETIN_ID = "takamatsu-city-mayor-election-2023-bulletin"
COPY_ID = "takamatsu-city-mayor-election-2023-bulletin-copy"
REVIEW_ID = "manifesto-review-jp-local-372013-2023"
SEARCH_ID = "manifesto-source-search-takamatsu-city-2023"
BULLETIN_SHA256 = "3f123d4d869f23381631064261949f0026ad571063e3021928492aee3f4f0111"
CDX_DIGEST = "75O46HDZ2HOY63KJVT2BWJZYEHDXKIVG"
BULLETIN_URL = (
    "https://www.city.takamatsu.kagawa.jp/kurashi/shinotorikumi/senkyo/"
    "touitsu_takamatsu/20230423_kouhou.files/20230423_kouhousityou.pdf"
)

# The seven numbered policy headings of Mayor Onishi's panel in
# the official 2023 election bulletin (page 1), transcribed
# verbatim (heading including the parenthesised subtitle) in the
# panel's presented order. The headline, the three stances, the
# lead-in phrases and the profile box are not records. Any wording
# drift against the bulletin must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "子どもを産み育て、働きやすいまち（選ばれるまち）",
    "環境に優しくコンパクトなまち（持続可能なまち）",
    "自治が充実し誰もが活躍できるまち（信頼・協働のまち）",
    "コロナ禍対策、防災対策等（安全・安心なまち）",
    "健康で福祉が行き届くまち（健康都市・地域共生社会）",
    "産業振興、スマートシティ、DXの推進（デジタル田園都市）",
    "文化芸術・スポーツの振興、観光、景観（創造性豊かなまち）",
]

EXPECTED_POLICY_AREAS = [
    "childcare_and_childrearing",
    "environment_and_climate",
    "universal_city_and_inclusion",
    "safety_and_disaster_prevention",
    "health_welfare_and_community",
    "industry_and_economy",
    "urban_development_and_tourism",
]

_PROJECT = "jp-local-372013-project-2026-"
EXPECTED_LINKS = {
    f"{TERM_ID}-promise-001": [_PROJECT + "childbirth-childrearing"],
    f"{TERM_ID}-promise-002": [
        _PROJECT + "decarbonized-society",
        _PROJECT + "urban-space",
    ],
    f"{TERM_ID}-promise-003": [
        _PROJECT + "collaboration-community",
        _PROJECT + "diversity-society",
    ],
    f"{TERM_ID}-promise-004": [
        _PROJECT + "disaster-resilience",
        _PROJECT + "safe-secure-environment",
    ],
    f"{TERM_ID}-promise-005": [
        _PROJECT + "health-society",
        _PROJECT + "welfare-society",
    ],
    f"{TERM_ID}-promise-006": [_PROJECT + "industry-promotion"],
    f"{TERM_ID}-promise-007": [_PROJECT + "culture-sports"],
}
# Every promise is linked; the panel's smart-city/DX and
# tourism/landscape elements have no registered policy of their
# own, which the records' packets state explicitly.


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


def test_all_7_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 8)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == "jp-local-372013"
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        # The source is the official election bulletin itself
        # (the top of the source hierarchy); the file was
        # retrieved from the Wayback capture of the official URL
        # and proven byte-identical to the copy recorded at
        # stage 1, so the record-level grading is high.
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"


def test_policy_area_distribution() -> None:
    items = records()
    assert [record["policy_area"] for record in items] == EXPECTED_POLICY_AREAS


def test_no_numeric_content_was_invented() -> None:
    # None of the seven items states a numeric target, a deadline
    # or a funding method; nothing may be registered for them.
    for record in records():
        assert record["statement_type"] == "directional_commitment"
        assert record["baseline"] is None
        assert record["target"] is None
        # The term end is never used as an implicit promise deadline.
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None


def test_framing_stances_and_profile_were_not_registered() -> None:
    items = records()
    texts = [record["original_text"] for record in items]
    for non_promise_line in (
        # The headline (a framing statement).
        "夢と誇りが持てる",
        "世界都市・高松を目指して",
        # The three stances (orientations for running the city
        # administration, not individual policy pledges).
        "他を真似るのではなく自ら考え実行する",
        "今日より明日を良くするために実行する",
        "常に世界の中の高松を意識して実行する",
        # The list intro and the headings' rhetorical lead-ins.
        "三拍子で",
        "時代が進んでも元気な高松でいるために",
        "ご近所さんの助け合いパワー",
        # The profile box (the candidate's career history).
        "東京大卒",
        "総務省",
        "高松市長4期",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_states_are_evidence_gated() -> None:
    # No official evaluation tied to these promises themselves
    # has been published, so nothing is scored: every item
    # stays not_assessable, linked or not.
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_are_exact_bidirectional_and_capped() -> None:
    items = {record["id"]: record for record in records()}
    for promise_id, project_ids in EXPECTED_LINKS.items():
        assert items[promise_id]["related_project_ids"] == project_ids

    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/takamatsu-city/projects.json")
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
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        # The bulletin provenance (official document; the live
        # official URL is 404, but the Wayback capture of the
        # official URL taken during the election period was
        # retrieved and is byte-identical to the copy recorded at
        # stage 1, and the panel was transcribed from renderings)
        # travels with every item.
        assert "選挙公報" in provenance["statement"]
        assert BULLETIN_SHA256 in provenance["statement"]
        assert "high" in provenance["statement"]
        assert set(provenance["source_ids"]) == {BULLETIN_ID}
        assert packet["open_questions"]


def test_bulletin_source_record_points_at_the_official_url() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.109.0"
    assert len(catalog["records"]) == 489
    bulletin = next(r for r in catalog["records"] if r["id"] == BULLETIN_ID)
    assert bulletin["municipality_key"] == "takamatsu-city"
    assert bulletin["organization"].startswith("高松市選挙管理委員会")
    # The registered URL is the official URL itself; the file was
    # retrieved from its Wayback capture, and the notes record
    # the full provenance chain, the CDX digest and the SHA-256.
    assert bulletin["url"] == BULLETIN_URL
    assert BULLETIN_SHA256 in bulletin["notes"]
    assert CDX_DIGEST in bulletin["notes"]
    copy_record = next(r for r in catalog["records"] if r["id"] == COPY_ID)
    assert "バイト単位で完全一致" in copy_record["notes"]


def test_review_search_and_term_reflect_the_registration() -> None:
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    review = next(record for record in reviews if record["id"] == REVIEW_ID)
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "大西 秀人"
    assert review["review_scope"] == "candidate_panel"
    assert review["statement_boundary"] == "mixed"
    assert review["segmentation_status"] == "segmented"
    assert review["promise_records_created"] == 7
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
    assert BULLETIN_ID in term["sources"]
    assert term["term_start"] == "2023-05-02"
    assert term["term_end"] == "2027-05-01"
