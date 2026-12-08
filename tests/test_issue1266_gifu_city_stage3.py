"""Issue #1266: Gifu City mayor promises (cluster 29, stage 3).

Stage 1 registered the 2026-02-01 Gifu City mayoral election
bulletin as published on the city election commission's pages
of the city's official site (source_registered), and stage 3
extracts the promises. The bulletin PDF still lives at the
city's official URL (1 page, 2,899,147 bytes, SHA-256
ab128b1770b3cd0072dd69bef4608f16e99df81ee0fc0c9378de9b7ceac6b7f5)
and the copy re-retrieved at stage 3 on 2026-12-02 is
byte-identical to the stage-1 registration digest, so the
original is the commission-issued bulletin itself.

Mayor Shibahashi Masanao's panel occupies the top of the
single page, under the headline 「岐阜を動かす重点政策」
(with the notes that progress on the promises will be
published periodically and that the full policy is behind a
QR code) and two groups -- the left box 「「岐阜を動かす」
集大成」 and the right box 「新たな課題への挑戦」 -- with
four numbered items each (eight items in total). Every item
is a heading plus an explanatory paragraph. The candidate's
name (しばはし正直, reading まさなお) and photograph sit at
the right of the panel; there is no profile or career block.
The registration unit is the numbered item (heading plus
paragraph) of each group (the Kanazawa and Toyama City
stage-3 precedents); the headline and the group headings
present the framing rather than itemised commitments, so
they are not records and are kept in source_location and
the extraction notes (the Fukuoka Prefecture pillar-heading
precedent). The headline notes and the name/photograph are
not promises either. Item 1 of the first group states that
land acquisition above 60 percent has been achieved -- an
accomplishment of the previous terms, not a numeric target
-- and item 2's completion in fiscal 2029 is the
redevelopment project's own schedule, not a dated deadline
for the promise, so neither is registered as target or
deadline; no item states a numeric target, a deadline or a
funding method for the commitment itself, so every record
is a directional commitment. The term started on
2026-02-24, but no official progress evaluation of the
individual bulletin items has been published (the headline
note only announces that progress will be published), so
every record is not_assessable. Gifu City's comprehensive
plan review is registered, but the plan's measures and KPIs
are not registered as project records, so no project links
are made. The candidate panel is an image whose text layer
is not legible, so the texts were transcribed from
renderings (full page at 200 dpi, the panel at 300 dpi)
with collation. The review and promotion judgement rests
on the owner's 2026-11-15 delegation to Muse and is not
recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-212016"
TERM_ID = "jp-local-212016-executive-2026-02-24"
BULLETIN_ID = "gifu-city-mayor-election-2026-bulletin"
REVIEW_ID = "manifesto-review-jp-local-212016-2026"
SEARCH_ID = "manifesto-source-search-gifu-city-2026"
SHA256 = "ab128b1770b3cd0072dd69bef4608f16e99df81ee0fc0c9378de9b7ceac6b7f5"
BULLETIN_URL = (
    "https://www.city.gifu.lg.jp/_res/projects/default_project/"
    "_page_/001/023/031/r8sichou_kouhou.pdf"
)

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "名鉄名古屋本線鉄道高架化事業の推進\n"
    "60％を超える用地取得を実現。県民・市民の皆さんの悲願であり、工事着手に向けて取り組みます。"
    "関連する統合駅周辺、JR長森駅周辺、上川手地区の都市計画に基づく事業、境川の河川改修、"
    "加納城や中山道など沿線地域の歴史まちづくり構想の検討に取り組みます。",
    "岐阜駅北中央東地区・中央西地区第一種市街地再開発事業の推進（1期目の公約）\n"
    "岐阜都市圏の玄関口であるJR岐阜駅北の中央東地区では既に除却工事に着手しており、"
    "2029年度の竣工に向けて、再開発組合を支援します。",
    "企業立地の推進（2期目の公約）\n"
    "三輪地域、柳津地域、黒野地域の企業立地を更に進めます。",
    "オール岐阜のまちづくり\n"
    "自治体間の連携や官民連携で課題解決に取り組みます。ワークダイバーシティの推進や"
    "超短時間雇用創出事業に連携して取り組みます。ひきこもり支援の広域化を図ります。",
    "公共交通とまちづくりのアップデート\n"
    "レベル4自動運転を実現し、社会実装に取り組みます。県のLRT構想に対しては、事業費や"
    "事業採算性、渋滞対策などの課題について、岐阜県が設置する協議体制に参加し、"
    "実現可能性を含めて検討します。",
    "市立新大学の開校に向けた取り組みの推進\n"
    "不変の方針であるこどもファーストのもと、草潤中学校や小中一貫の義務教育学校での学びの他、"
    "岐阜市で次世代の人材を育成するべく四年制大学の開校により、岐阜市の街中で学ぶ"
    "「都市まるごとキャンパス」に取り組みます。市立の幼稚園から大学までが連携した"
    "一貫性のある公教育を行います。",
    "岐阜市民病院の経営安定に向けた改革の推進\n"
    "民間病院では採算が見込みづらい医療を担っており、賃上げや物価高騰などインフレ下での"
    "持続可能性を確保することは喫緊の課題です。経営安定化に向けた病院連携の推進などに取り組みます。",
    "住民自治とソーシャルキャピタル\n"
    "災害時の共助の力となる自治会の加入率低下や、ひとり暮らし高齢者世帯の増加の課題に対して、"
    "自治会の負担軽減に向けた取り組みや、有料の指定ごみ袋導入と地域コミュニティの"
    "ごみステーション支援、持続可能な地域コミュニティ形成に向けた一括交付金導入の推進などに取り組みます。",
]

EXPECTED_POLICY_AREAS = [
    "transport_infrastructure",
    "urban_development_and_tourism",
    "industry_and_economy",
    "health_welfare_and_community",
    "transport_infrastructure",
    "education_and_human_development",
    "health_welfare_and_community",
    "health_welfare_and_community",
]

EXPECTED_GROUPS = [
    "「岐阜を動かす」集大成",
    "「岐阜を動かす」集大成",
    "「岐阜を動かす」集大成",
    "「岐阜を動かす」集大成",
    "新たな課題への挑戦",
    "新たな課題への挑戦",
    "新たな課題への挑戦",
    "新たな課題への挑戦",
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


def test_all_8_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 9)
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
            "選挙公報（全1ページ）・上部のしばはし正直候補欄"
        )
        assert f"グループ「{group}」" in record["source_location"]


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


def test_achievement_and_project_schedule_are_not_targets() -> None:
    items = records()
    # Item 1's 60-percent land acquisition is stated as already
    # achieved; item 2's fiscal-2029 completion is the project
    # schedule. Both stay in the original text and the notes only.
    assert "60％を超える用地取得を実現" in items[0]["original_text"]
    assert "実績の表明" in items[0]["extraction_note"]
    assert "2029年度の竣工" in items[1]["original_text"]
    assert "再開発事業自体の工程" in items[1]["extraction_note"]


def test_headline_notes_and_opponent_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "政策の進捗を定期的に公表します",
        "4つの政策ベクトル",
        "大須賀",
        "高層ビルより市民の暮らし応援",
    ):
        assert all(non_promise_line not in text for text in texts)
    # The headline and the group headings are not records either.
    for heading in ("岐阜を動かす重点政策", "「岐阜を動かす」集大成", "新たな課題への挑戦"):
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
            "evidence-gifu-city-2026-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert "公約レコード8件" in search["review_note"]
    assert "段階3で柴橋正直候補欄から公約を抽出・登録する" not in search["next_actions"]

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
    assert "公約8件を抽出・登録した" in result_claim["statement"]


def test_review_and_term_connection() -> None:
    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "柴橋 正直"
    assert review["promise_records_created"] == 8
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
    assert packet["id"] == "evidence-gifu-city-2026-manifesto-review"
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
    assert bulletin["organization"] == "岐阜市選挙管理委員会"
    assert SHA256 in bulletin["notes"]
    assert "2,899,147バイト" in bulletin["notes"]
    assert "公約レコード8件" in bulletin["notes"]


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
