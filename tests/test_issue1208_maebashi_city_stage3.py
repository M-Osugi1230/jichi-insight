"""Issue #1208: Maebashi City mayor promises (cluster 26, stage 3).

Stage 1 could not locate the 2026 Maebashi mayoral election
bulletin from the city's current official pages (the mayor
profile and the city's official newsletter carry no link to
it) and left the manifesto search follow_up_required. The
full stage-3 search enumerated the city official domain's
election-related attachments through the Wayback Machine CDX
index and identified the official URL
(material/files/group/106/R8_sityousenkyosenkyokouhou.pdf) as
the bulletin itself (two pages, five candidates, 3,341,808
bytes, SHA-256
0bec27e33e1ff6ba169b6c938a245ed0d163edd489ea7bad7e292da569ba508e).
The PDF is still live on the city's current official site
(retrieved with HTTP 200 on 2026-12-02) and is byte-identical
to the Wayback Machine capture of 2026-01-07, taken during
the election period, so the provenance rests on the current
official page itself (verification-criteria route 1) with the
archive capture as corroboration. Mayor Ogawa Akira's panel
occupies the upper-left quadrant of page 1: the headline
「誰にも負けない 実績と覚悟。」, a vertical essay (her record
in the first term, an apology for the failure that led to her
resignation, and a pledge to rebuild trust), a profile block,
and a boxed list titled 「これから取り組む公約」 with nine
bulleted items, two of them carrying a smaller sub-line of
concrete measures. The registration unit follows the
bulletin's own structure: each bullet of the
「これから取り組む公約」 box is one record (the Tokushima
City bullet precedent) -- nine records in total. The essay is
a record of achievements, an apology and a statement of
resolve, not a set of forward promises, so it is not
registered; the headline slogan, the profile and the QR code
are not records either. No item states a numeric target, a
deadline or a funding method as a whole (item 1 carries the
quantity 「半額」 but no baseline fee, deadline or funding is
printed), so every record is a directional commitment. The
term started on 2026-01-13, but no official progress
evaluation of the individual bulletin items has been
published, so every record is not_assessable. Maebashi City's
comprehensive plan review is registered, but the city has no
registered plan projects, so no project links are made. The
2024 election bulletin remains unlocated; the first term is
completed and is outside this stage's registration scope.
The panel is image-only, so the texts were transcribed from
renderings (full page at 150 dpi, the panel at 300 dpi) with
collation. The review and promotion judgement rests on the
owner's 2026-11-15 delegation to Muse and is not recorded
as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-102016"
TERM_ID = "jp-local-102016-executive-2026-01-13"
BULLETIN_ID = "maebashi-city-mayor-election-2026-bulletin"
PROFILE_ID = "maebashi-city-mayor-profile"
RESULTS_ID = "maebashi-city-mayor-election-2026-results"
REVIEW_ID = "manifesto-review-jp-local-102016-2026"
SEARCH_ID = "manifesto-source-search-maebashi-city-2026"
SHA256 = "0bec27e33e1ff6ba169b6c938a245ed0d163edd489ea7bad7e292da569ba508e"
BULLETIN_URL = (
    "https://www.city.maebashi.gunma.jp/material/files/group/106/"
    "R8_sityousenkyosenkyokouhou.pdf"
)

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "第1子の保育料を半額に",
    "魅力ある学校づくり・スポーツ環境の整備",
    "物価高騰対策\n食料品高騰対策クーポン券の配布・水道基本料金の減免",
    "前橋総合運動公園コミュニティプールの改修",
    "公民館の機能強化、修繕・トイレの改修",
    "デマンドバスの利便性向上",
    "農業も福祉もさらに向上\n地産地消の推進・耕作放棄地対策",
    "アーバンスポーツの推進",
    "まちなかだけでなく、大胡・宮城・粕川・富士見など郊外の地域づくりも重点的に",
]

EXPECTED_POLICY_AREAS = [
    "childcare_and_childrearing",
    "education_and_human_development",
    "health_welfare_and_community",
    "urban_development_and_tourism",
    "education_and_human_development",
    "transport_infrastructure",
    "industry_and_economy",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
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


def test_all_9_bullets_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 10)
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
            "選挙公報（全2ページ）・1ページ目・左上の小川あきら候補欄"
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


def test_essay_headline_and_profile_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "実績と覚悟",
        "誰にも負けない",
        "28歳で県議",
        "軽率な行動",
        "あなたの暮らし最優先",
        "中央大学法学部",
        "公式サイト",
        "これから取り組む公約",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_city_projects_unregistered() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "前橋市の計画プロジェクトは未登録" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-maebashi-city-2026-promise-" + subject_id.rsplit("-", 1)[1]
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
    for checked in (PROFILE_ID, RESULTS_ID, BULLETIN_ID):
        assert checked in search["checked_source_ids"]
    assert SHA256 in search["review_note"]
    assert "公約レコード9件" in search["review_note"]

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
        "2024年市長選挙の選挙公報" in question
        for question in packet["open_questions"]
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
    assert review["candidate_name"] == "小川 晶"
    assert review["promise_records_created"] == 9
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
    assert packet["id"] == "evidence-maebashi-city-2026-manifesto-review"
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


def test_new_source_record() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.100.0"
    assert len(catalog["records"]) == 403
    by_id = {record["id"]: record for record in catalog["records"]}
    bulletin = by_id[BULLETIN_ID]
    assert bulletin["url"] == BULLETIN_URL
    assert bulletin["organization"] == "前橋市選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "3,341,808バイト" in bulletin["notes"]
    assert "現存" in bulletin["notes"]
