"""Issue #1166: Tokushima governor bulletin review (cluster 23, stage 3).

The source is the official 2023 Tokushima gubernatorial election
bulletin itself (two pages), extant on the prefectural election
commission's current official results page and registered in
stage 1. The stage-3 retrieval (2,636,457 bytes) hash-matches
the stage-1 record (SHA-256
9a900d41e2106b74ede6d7f254ca8958f9813960708e573a67b3a633b1c93502).
Governor Gotoda's panel occupies the lower band of page 2 and is
a poster made only of slogans and catchphrases: the headlines
"徳島を取り戻す" and "県民主役の県政に", the three abstract
direction phrases "安心度UP" / "魅力度UP" / "透明度UP", the
diagonal slogan "新時代へカウントダウン", the "徳島県2023"
title (with "GoGoGoto"), and the three ケン wordplay taglines
("ずっと居りたいケン" / "いつも帰りたいケン" / "みんな行きたい
ケン"). The panel carries no policy item list, no body text, no
numeric target, deadline or funding statement, and no biography
block. Following the Sendai and Kobe precedents (catchphrases
are not converted into promise records) and the Takamatsu
precedent (the "3つの指向" posture labels were not made into
records either), no promise records are created: the manifesto
review closes as not_segmented with promise_records_created 0,
and the registered promise total stays at 626. The three "UP"
phrases were later adopted as the mission framework of the
prefecture's comprehensive plan, whose 17 strategies and 93
KPIs were registered separately in stage 2; that is the plan's
structure, not a statement printed in the bulletin panel. The
panel is image-only, so its composition was confirmed from
renderings (full pages at 150/300 dpi, the panel at 250 dpi)
with collation. The review rests on the owner's 2026-11-15
delegation of review and promotion judgement to Muse and is
not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-360007"
TERM_ID = "jp-local-360007-executive-2023-05-18"
BULLETIN_ID = "tokushima-pref-governor-election-2023-bulletin"
REVIEW_ID = "manifesto-review-jp-local-360007-2023"
PACKET_ID = "evidence-tokushima-prefecture-2023-manifesto-review"
SEARCH_ID = "manifesto-source-search-tokushima-pref-2023"
BULLETIN_SHA256 = "9a900d41e2106b74ede6d7f254ca8958f9813960708e573a67b3a633b1c93502"


def load_json(relative: str) -> Any:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def validate(schema_relative: str, value: Any) -> list:
    schema = load_json(schema_relative)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    return list(validator.iter_errors(value))


def the_review() -> dict:
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    return next(r for r in reviews if r["id"] == REVIEW_ID)


def test_bulletin_source_and_term_connection_unchanged() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    record = next(r for r in catalog["records"] if r["id"] == BULLETIN_ID)
    assert record["municipality_key"] == "tokushima-prefecture"
    assert record["review_status"] == "reviewed"
    assert BULLETIN_SHA256 in record["notes"]

    terms = load_json("data/entities/executives/executive_terms.json")
    term = next(t for t in terms if t["id"] == TERM_ID)
    assert term["person_name"] == "後藤田 正純"
    assert term["manifesto_source_ids"] == [BULLETIN_ID]


def test_review_closes_as_not_segmented_with_zero_records() -> None:
    review = the_review()
    assert validate("schemas/manifesto_review.schema.json", review) == []
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "後藤田 正純"
    assert review["review_scope"] == "candidate_panel"
    assert review["segmentation_status"] == "not_segmented"
    # The schema's safety invariant: not_segmented requires zero.
    assert review["promise_records_created"] == 0
    assert "no_explicit_list" in review["reason_codes"]
    # The note records the panel's actual contents and the
    # precedents relied on, and carries the delegation wording.
    note = review["review_note"]
    for phrase in (
        "徳島を取り戻す",
        "県民主役の県政に",
        "安心度UP",
        "魅力度UP",
        "透明度UP",
        "新時代へカウントダウン",
        "ずっと居りたいケン",
        "仙台市長・神戸市長の先例",
        "3つの指向",
        "徳島新未来創生総合計画",
        "所有者本人のレビューではない",
    ):
        assert phrase in note, phrase
    assert review["review_status"] == "reviewed"
    assert review["confidence"] == "high"


def test_no_promises_were_created_and_total_is_unchanged() -> None:
    promises = load_json("data/entities/executives/promises.json")
    assert len(promises) == 1018
    assert not [p for p in promises if p["executive_term_id"] == TERM_ID]
    assert not [p for p in promises if p["municipality_id"] == MUNICIPALITY_ID]


def test_review_evidence_packet_supports_the_closure() -> None:
    packets = load_json(
        "data/entities/executives/manifesto_review_evidence_packets.json"
    )
    packet = next(p for p in packets if p["id"] == PACKET_ID)
    assert packet["subject_type"] == "manifesto_review"
    assert packet["subject_id"] == REVIEW_ID
    assert validate("schemas/evidence_packet.schema.json", packet) == []
    fields = {claim["field"] for claim in packet["claims"]}
    assert fields == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "promise_records_created",
    }
    for claim in packet["claims"]:
        assert claim["decision"] == "accepted"
        assert claim["source_ids"] == [BULLETIN_ID]
    provenance = next(
        c for c in packet["claims"] if c["field"] == "source_provenance"
    )
    assert BULLETIN_SHA256 in provenance["statement"]
    assert "2,636,457バイト" in provenance["statement"]
    created = next(
        c for c in packet["claims"] if c["field"] == "promise_records_created"
    )
    assert "0件" in created["statement"]
    assert packet["open_questions"]
    assert packet["review_status"] == "reviewed"


def test_review_registry_totals() -> None:
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    packets = load_json(
        "data/entities/executives/manifesto_review_evidence_packets.json"
    )
    assert len(reviews) == 81
    assert len(packets) == 81
    assert {p["subject_id"] for p in packets} == {r["id"] for r in reviews}


def test_search_record_reflects_stage3_outcome() -> None:
    searches = load_json("data/entities/executives/manifesto_source_searches.json")
    search = next(s for s in searches if s["id"] == SEARCH_ID)
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert search["nonexistence_claim"] is False
    # The stage-1 wording ("register promises in stage 3") is
    # resolved by the stage-3 conclusion appended to the note.
    assert "not_segmented" in search["review_note"]
    assert REVIEW_ID in search["review_note"]
    assert not any("公約を登録する" in a for a in search["next_actions"])
