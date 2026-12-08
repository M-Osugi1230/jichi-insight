"""Issue #1362 stage 3: Kagoshima governor promises.

The 2024 gubernatorial election bulletin could not be
located online at stage 1 or on the stage-3 re-check (the
prefectural election commission's 2024 results page carries
only the early-voting status and the tally bulletins), and
no nonexistence claim is made. The adopted source is the
governor's second-term manifesto "Minna de tsukuru
'Kagoshima no ima to mirai'" (published June 2024, 14
fields and 131 items) as carried, with the governor's
signed introduction, in Chapter 4 of the prefecture's
official plan-overview document (March 2026 edition;
retrieved 8 December 2026, 4 pages, 587,326 bytes, SHA-256
2c259f6ae815c6d601b2bd63775709b4e568c1925ac13c5126d5669da
23ff851). The chapter reproduces the headline bullet items
of seven of the fourteen fields -- 11 items in total; each
item is one record, in document order. The introduction,
the field headings and the closing sentence are not
records. The correspondence to the 2024 election is
corroborated by the prefecture's own progress publications
on the same manifesto (1 August 2025 and 31 July 2026).
No item states a numeric goal, a deadline or a funding
method, so every record is a directional commitment. The
prefecture's progress evaluations grade the full
manifesto's 131 items and 14 fields, not these 11 summary
items, so every record is not_assessable. Stage 2 had
already registered the vision's fifteen pillars, so ten of
the eleven promises were linked bidirectionally (11
pairs), as inferred links from the item and pillar
wording; the price-rise support item has no corresponding
pillar and is unlinked. The review and promotion judgement
rests on the owner's 2026-11-15 delegation to Muse and
is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-460001"
TERM_ID = "jp-local-460001-executive-2024-07-28"
DIGEST = "kagoshima-pref-governor-manifesto-2024-digest"
PROGRESS = "kagoshima-pref-governor-manifesto-progress-2026"
REVIEW_ID = "manifesto-review-jp-local-460001-2024"
SEARCH_ID = "manifesto-source-search-kagoshima-pref-2024"
SHA256 = "2c259f6ae815c6d601b2bd63775709b4e568c1925ac13c5126d5669da23ff851"
PROGRESS_SHA256 = "2afd3a6318f3e4b46b52d642ffd27f84d384cf7705214386969535ce49c0b0d2"
DIGEST_URL = (
    "https://www.pref.kagoshima.jp/ac11/tokei/oshirase/kankobutu/"
    "documents/15940_20260331164421-1.pdf"
)
PROGRESS_URL = "https://www.pref.kagoshima.jp/ac11/documents/129081_20260730154822-1.pdf"

P = "jp-local-460001-project-2022-"
PILLAR02 = P + "pillar02-childrearing"
PILLAR05 = P + "pillar05-decarbonization-nature"
PILLAR08 = P + "pillar08-regional-migration"
PILLAR09 = P + "pillar09-amami-islands"
PILLAR10 = P + "pillar10-agri-forestry-fisheries"
PILLAR11 = P + "pillar11-tourism"
PILLAR12 = P + "pillar12-industry"
PILLAR13 = P + "pillar13-careers"
PILLAR14 = P + "pillar14-digital"

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "原油価格や物価高騰の影響を受けている生活者や事業者に対して継続的に支援します。",
    "担い手の確保・育成や販売量の増加と販売単価の向上，生産コストの低減，国内外における販路開拓・拡大などによる農林水産業の「稼ぐ力」の向上に取り組みます。",
    "国内外からの誘客促進，観光地の高付加価値化などによる観光関連産業の「稼ぐ力」の向上に取り組みます。",
    "生産性の向上や研究開発の促進，スタートアップの創出や企業誘致などによる企業の「稼ぐ力」の向上に取り組みます。",
    "若者の県内就職やＵＩＪターン，外国人材の受入れ，女性や高齢者，障がい者等が活躍できる環境の整備などにより，地域経済を支える人材の確保に取り組みます。",
    "移住・交流やワーケーションの促進などにより，県内外の人材による地域課題の解決，地域の活性化に取り組みます。",
    "先進不妊治療支援，産後ケアの充実や保育士の確保，子ども医療費の現物給付化など結婚，妊娠・出産，子育ての段階ごとの課題に対応した総合的な支援に取り組みます。",
    "交通，医療，介護，教育，防災などあらゆる分野にデジタル技術を導入し，ＤＸを推進することで，県民生活の利便性と質の向上や，産業分野における生産性の向上に取り組みます。",
    "県民，事業者，行政が一体となり、二酸化炭素などの温室効果ガスの排出削減や気候変動への影響への対応など，脱炭素社会の実現に向けた取組を積極的に進めます。",
    "奄美・離島は，各島の特色ある独特の自然，文化，伝統，食，多様なコミュニティなど，多様性を有しており，まさに鹿児島の宝です。今後とも奄美・離島のポテンシャルを活かしながら，一層の振興に取り組みます。",
    "屋久島，奄美大島・徳之島の世界自然遺産としての価値を守り，継承しつつ，観光資源としても活用し，保全と利用の両立を図ります。",
]

EXPECTED_POLICY_AREAS = [
    "industry_and_economy",
    "industry_and_economy",
    "urban_development_and_tourism",
    "industry_and_economy",
    "industry_and_economy",
    "urban_development_and_tourism",
    "childcare_and_childrearing",
    "industry_and_economy",
    "environment_and_climate",
    "urban_development_and_tourism",
    "environment_and_climate",
]

EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [],
    [PILLAR10],
    [PILLAR11],
    [PILLAR12],
    [PILLAR13],
    [PILLAR08],
    [PILLAR02],
    [PILLAR14],
    [PILLAR05],
    [PILLAR09],
    [PILLAR09, PILLAR05],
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


def test_all_11_items_registered_verbatim_in_document_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 12)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [DIGEST]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "「県計画等の概要」（鹿児島県の公式出版物）第4章"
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


def test_introduction_headings_and_closing_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "県民の皆さまと一緒に鹿児島の今と未来をつくる",  # the introduction
        "これらのほか",  # the closing sentence
        "誰もが安心して暮らし，活躍できる鹿児島",  # the introduction's aim
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_because_evaluation_units_differ() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"
        packet = packets_by_subject()[record["id"]]
        progress = next(
            claim for claim in packet["claims"] if claim["field"] == "progress_state"
        )
        assert progress["source_ids"] == [PROGRESS]
        assert "131項目" in progress["statement"]


def test_project_links_follow_the_plan_pillars_bidirectionally() -> None:
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/kagoshima-prefecture/projects.json")
    }
    assert len(projects) == 15
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
        if expected_ids:
            assert "推定して接続した" in record["extraction_note"]
            assert "接続は推定であり" in record["extraction_note"]
    assert total_pairs == 11
    unlinked = items[0]
    assert unlinked["related_project_ids"] == []
    assert "事業接続は行っていない" in unlinked["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-kagoshima-pref-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert search["manifesto_source_ids_found"] == [DIGEST]
    assert search["nonexistence_claim"] is False
    assert "段階3（Issue #1362）で2026年12月8日に完了し" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]
    assert not any("段階3で" in action for action in search["next_actions"])

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-kagoshima-pref-2024"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1362）で2026年12月8日に完了し" in result_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == DIGEST
    assert review["candidate_name"] == "塩田 康一"
    assert review["review_scope"] == "document"
    assert review["promise_records_created"] == 11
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
    assert packet["id"] == "evidence-kagoshima-pref-manifesto-review"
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
    assert terms[TERM_ID]["manifesto_source_ids"] == [DIGEST]


def test_registry_totals_after_stage3() -> None:
    assert len(load_json("data/entities/executives/promises.json")) == 1018
    assert len(load_json("data/entities/executives/promise_evidence_packets.json")) == 1018
    assert len(load_json("data/entities/executives/manifesto_reviews.json")) == 81
    assert (
        len(load_json("data/entities/executives/manifesto_review_evidence_packets.json"))
        == 81
    )


def test_new_sources_registered() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.112.0"
    assert len(catalog["records"]) == 503
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[DIGEST]
    assert source["url"] == DIGEST_URL
    assert source["organization"] == "鹿児島県"
    assert "2c259f6a" in source["notes"]
    progress = by_id[PROGRESS]
    assert progress["url"] == PROGRESS_URL
    assert "2afd3a63" in progress["notes"]
    assert PROGRESS_SHA256 in progress["notes"]


def test_readme_records_stage3() -> None:
    readme = (ROOT / "data" / "reviewed" / "kagoshima-prefecture" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "## Stage 3 (governor and mayor promises)" in readme
    assert SHA256 in readme
