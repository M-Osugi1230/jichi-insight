"""Issue #1285: Otsu City mayor promises (cluster 30, stage 3).

Stage 1 registered the 2024-01-21 Otsu City mayoral election
bulletin as published on the city election commission's pages
of the city's official site (source_registered), and stage 3
extracts the promises. The bulletin PDF still lives at the
city's official URL (2 pages, 2,376,064 bytes, SHA-256
f9b8fc98c90de0867d46423b94cea7258c7cd1052ecaf01a58109ac152d2c20f)
and the copy re-retrieved at stage 3 on 2026-12-06 is
byte-identical to the stage-1 registration digest, so the
original is the commission-issued bulletin itself.

Mayor Sato Kenji's panel occupies the top of page 1, under
the headline 「夢まち大津 くらしを守り、未来をつくる」 and
five groups (「いきいき健康に暮らせるまち」,
「子育てにやさしいまち」, 「学びの環境で選ばれるまち」,
「安心して住み続けられるまち」, 「にぎわいと活力のあるまち」)
with 4, 4, 4, 5 and 6 diamond-bulleted items respectively
(23 items in total). Below the groups the panel carries a
「4年間の取り組み」 row listing fourteen circle-marked
accomplishments of the first term (2020-01 to 2024-01), a
career block, a slogan and the candidate's site URL; the
candidate's name (さとう健司) and photograph sit at the
right and the left edge of the panel. The registration unit
is the diamond-bulleted item of each group (the Kanazawa,
Toyama City and Gifu City stage-3 precedents); the headline
and the group headings present the framing rather than
itemised commitments, so they are not records and are kept
in source_location and the extraction notes (the Fukuoka
Prefecture pillar-heading precedent). The fourteen
「4年間の取り組み」 items state the previous term's record,
not commitments for the new term, so they are not records
either (the Gifu City precedent of not registering
accomplishment statements as promises). The career block,
the slogan, the URL and the name/photograph are not
promises either. Item 1 of the first group states a
quantified reduction rate (介護保険料基準額の1割引き下げ),
so it is registered as a specific_commitment with the
quantified wording itself as the target (the mayoral-salary
10-percent-cut precedent); the current premium base amount
is not printed in the bulletin, so no baseline is
registered. No other item states a numeric target, a
deadline or a funding method for the commitment itself, so
the remaining 22 records are directional commitments. The
term started on 2024-01-25, but no official progress
evaluation of the individual bulletin items has been
confirmed as published, so every record is not_assessable.
Otsu City's comprehensive plan review is registered, but
the plan's measures are not registered as project records,
so no project links are made. The candidate panel is an
image whose text layer is not legible, so the texts were
transcribed from renderings (full page at 150 dpi, the
panel at 300 dpi) with collation. Page 2 carries only the
header and empty candidate-panel frames, with no candidate
text (confirmed on the rendering). The review and promotion
judgement rests on the owner's 2026-11-15 delegation to
Muse and is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-252018"
TERM_ID = "jp-local-252018-executive-2024-01-25"
BULLETIN_ID = "otsu-city-mayor-election-2024-bulletin"
REVIEW_ID = "manifesto-review-jp-local-252018-2024"
SEARCH_ID = "manifesto-source-search-otsu-city-2024"
SHA256 = "f9b8fc98c90de0867d46423b94cea7258c7cd1052ecaf01a58109ac152d2c20f"
BULLETIN_URL = "https://www.city.otsu.lg.jp/material/files/group/55/senkyokouhou.pdf"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "介護保険料基準額の1割引き下げ",
    "運転免許証返納者への支援",
    "認知症施策の充実と地域包括ケアの推進",
    "市立大津市民病院の運営支援",
    "妊婦健診の無料化",
    "学校給食無償化の段階的な推進",
    "子どもの声を反映する仕組みづくり",
    "多子世帯の支援の強化",
    "学校体育館へのエアコン設置",
    "校内教育支援ルームの整備",
    "学校の長寿命化改良とトイレ改修の推進",
    "学校夢づくりプロジェクトの充実",
    "ゼロカーボンシティを目指す取り組みの推進",
    "新たな感染症への備えと健康危機管理体制の確立",
    "公共交通の維持とデマンド型乗合タクシーの拡充",
    "市役所庁舎の整備基本計画の策定",
    "重度障害者のグループホーム整備の支援",
    "国スポ・障スポ開催とスポーツ振興",
    "歴史文化遺産を活用したまちづくり",
    "なぎさ公園周辺魅力向上プロジェクトの推進",
    "起業・創業支援と企業立地の促進",
    "農業振興と地産地消の推進",
    "移住・定住の促進と空き家対策",
]

EXPECTED_POLICY_AREAS = [
    "health_welfare_and_community",
    "transport_infrastructure",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "childcare_and_childrearing",
    "education_and_human_development",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "education_and_human_development",
    "education_and_human_development",
    "education_and_human_development",
    "education_and_human_development",
    "environment_and_climate",
    "health_welfare_and_community",
    "transport_infrastructure",
    "fiscal_administrative_reform",
    "health_welfare_and_community",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "industry_and_economy",
    "industry_and_economy",
    "urban_development_and_tourism",
]

EXPECTED_GROUPS = (
    ["いきいき健康に暮らせるまち"] * 4
    + ["子育てにやさしいまち"] * 4
    + ["学びの環境で選ばれるまち"] * 4
    + ["安心して住み続けられるまち"] * 5
    + ["にぎわいと活力のあるまち"] * 6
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


def test_all_23_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 24)
    ]
    for record, group in zip(items, EXPECTED_GROUPS, strict=True):
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（全2ページ）・1ページ上部のさとう健司候補欄"
        )
        assert f"グループ「{group}」" in record["source_location"]


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_first_item_is_specific_commitment_with_quantified_target() -> None:
    first = records()[0]
    assert first["statement_type"] == "specific_commitment"
    assert first["target"] == "介護保険料基準額の1割引き下げ"
    # The current premium base amount is not printed in the
    # bulletin, so no baseline is registered.
    assert first["baseline"] is None
    assert first["deadline"] is None
    assert first["funding_statement"] is None
    assert first["assessability"] == "assessable"
    assert "市長報酬1割カットの登録先例" in first["extraction_note"]


def test_remaining_items_have_no_numeric_targets_deadlines_or_funding() -> None:
    for record in records()[1:]:
        assert record["baseline"] is None
        assert record["target"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"


def test_first_term_record_row_and_framing_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    # The 「4年間の取り組み」 row states the first term's
    # record, not new-term commitments.
    for non_promise_line in (
        "新型コロナウイルス感染症対策",
        "子ども医療費助成の拡充",
        "学校給食費の第3子以降の免除",
        "移動図書館車2台の更新",
        "JR比良駅のバリアフリー化",
        "スポーツ施設の整備",
    ):
        assert all(non_promise_line not in text for text in texts)
    # The headline, the group headings, the slogan and the
    # opponent's items are not records either.
    for heading in (
        "夢まち大津 くらしを守り、未来をつくる",
        "いきいき健康に暮らせるまち",
        "大津市政をさらに前へ",
        "紙おむつ等を無料配布します",
        "市長給与はしばらくの間2割カットします",
    ):
        assert heading not in texts


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_city_projects_unregistered() -> None:
    for record in records():
        assert record["related_project_ids"] == []
        assert "計画プロジェクトとして未登録のため事業接続は行っていない" in (
            record["extraction_note"]
        )


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-otsu-city-2024-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256 in provenance["statement"]


def test_search_completed_at_stage3() -> None:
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
    assert SHA256 in search["review_note"]
    assert "公約レコード23件" in search["review_note"]
    assert "段階3で佐藤健司候補欄から公約を抽出・登録する" not in search["next_actions"]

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
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "公約23件を抽出・登録した" in result_claim["statement"]


def test_review_and_term_connection() -> None:
    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "佐藤 健司"
    assert review["promise_records_created"] == 23
    assert review["review_status"] == "reviewed"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]
    assert "「4年間の取り組み」" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-otsu-city-2024-manifesto-review"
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


def test_bulletin_source_record_unchanged_but_notes_completed() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    by_id = {record["id"]: record for record in catalog["records"]}
    bulletin = by_id[BULLETIN_ID]
    assert bulletin["url"] == BULLETIN_URL
    assert bulletin["organization"] == "大津市選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "2,376,064バイト" in bulletin["notes"]
    assert "公約レコード23件" in bulletin["notes"]


def test_shared_ledger_totals() -> None:
    promises = load_json("data/entities/executives/promises.json")
    assert len(promises) == 1002
    packets = load_json("data/entities/executives/promise_evidence_packets.json")
    assert len(packets) == 1002
    reviews = load_json("data/entities/executives/manifesto_reviews.json")
    assert len(reviews) == 79
    review_packets = load_json(
        "data/entities/executives/manifesto_review_evidence_packets.json"
    )
    assert len(review_packets) == 79
