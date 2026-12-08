"""Issue #1186: Utsunomiya City mayor promises (cluster 25, stage 3).

The source is the official 2024 Utsunomiya mayoral election
bulletin itself (two pages), registered in stage 1 as a Wayback
Machine capture of the city's official PDF (2,599,728 bytes,
SHA-256 40fc4fda8e13cdaeed0356c565779279f4d86ac723c313ebafc196
fd42438716; the stage-3 retrieval was hash-checked against the
stage-1 record, and the capture URL's mistyped official path
001/033/828 was corrected to 001/025/509 at the same capture
timestamp). Mayor Sato Eiichi's panel occupies the lower band
of page 2: under the vertical slogan band "この公約は必ず実現
させます", five theme blocks (1 子どものびのびすくすくサポート /
2 シニア世代が楽しくいきいき / 3 女性がもっともっと活躍するために /
4 農業を守り、食の安心安全へ / 5 ライトライン駅西側2030年運行開始),
each a heading plus bullet items with sub-lines. Each block
opens with a speech bubble quoting a citizen's voice; those
bubbles are not the candidate's own statements and are not
registered. The registration unit follows the bulletin's own
structure: each theme block is one record with its heading and
bullet items transcribed together (the Ibaraki theme-box /
Iwate theme-block precedents) -- five records in total. The
slogan band is not a record. Blocks contain item-level figures
(2,000 yen per month, two and five sites, 10,000 yen per year,
the year 2030) but no block states a single target, deadline,
or funding method as a whole, so every record is a directional
commitment. The term started on 2024-11-28, but no official
progress evaluation of the individual bulletin items has been
published, so every record is not_assessable. Utsunomiya City
has no registered plan projects, so no project links are made.
The panel is image-only, so the texts were transcribed from
renderings (full page at 200 dpi, the panel at 300 dpi) with
collation. The review and promotion judgement rests on the
owner's 2026-11-15 delegation to Muse and is not recorded as
the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-092011"
TERM_ID = "jp-local-092011-executive-2024-11-28"
BULLETIN_ID = "utsunomiya-city-mayor-election-2024-bulletin"
REVIEW_ID = "manifesto-review-jp-local-092011-2024"
SEARCH_ID = "manifesto-source-search-utsunomiya-city-2024"
SHA256 = "40fc4fda8e13cdaeed0356c565779279f4d86ac723c313ebafc196fd42438716"
CORRECTED_URL = (
    "https://web.archive.org/web/20241117052235/"
    "https://www.city.utsunomiya.lg.jp/_res/projects/default_project/"
    "_page_/001/025/509/senkyokohor6.pdf"
)

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "子どものびのびすくすくサポート\n"
    "●宇都宮市立小中学校の給食費を市単独で2025年度から毎月2,000円を補助。"
    "今後、国や県と連携し無償化へ\n"
    "●全天候型の無料で遊べる「ゆうあいひろば」を2か所増設\n"
    "子どもの家の開所時間を延長し、現在19時までを20時または21時へ\n"
    "●全天候型のプールを市内5か所に整備\n"
    "年間を通して小中学校のプールの授業利用や地域市民に開放",
    "シニア世代が楽しくいきいき\n"
    "●買い物難民にならないよう地域コミセンなどでの移動販売（移動スーパー）"
    "の実施と合わせた交流の場の整備\n"
    "●高齢者外出支援事業「交通系ICカードtotra（トトラ）」福祉ポイント"
    "（年間1万円分）をタクシー利用可能に",
    "女性がもっともっと活躍するために\n"
    "●市役所に女性活躍推進部局を新設\n"
    "女性活躍担当専門員の配置と、産休や育休、時短勤務など職場復帰できる"
    "環境づくりのための市内一般企業への支援\n"
    "●女性が抱える健康課題をテクノロジーで解決するサービス（フェムテック）"
    "の促進",
    "農業を守り、食の安心安全へ\n"
    "●担い手の高齢化等により遊休農地の増加が懸念される中、農地を守る"
    "公共性の高い受皿組織を強化\n"
    "●農業から廃ビニールの排出を抑制するための支援制度を創設\n"
    "多年張り被覆資材、生分解性マルチなど",
    "ライトライン駅西側2030年運行開始\n"
    "●ライトライン全線開通後を見据えたバス（電気バス）の再編・地域内交通"
    "の充実による利便性の向上、シェアリングモビリティ（LUUP）の増設",
]

EXPECTED_POLICY_AREAS = [
    "childcare_and_childrearing",
    "health_welfare_and_community",
    "universal_city_and_inclusion",
    "industry_and_economy",
    "transport_infrastructure",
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


def test_all_5_blocks_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 6)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN_ID]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith("選挙公報（全2ページ）・2ページ目")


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


def test_bubbles_slogan_and_profile_were_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "この公約は必ず実現させます",
        "暑い日や雨の日、子どもを遊ばせる場所がなくて困ってます",
        "年をとると買い物に行くのが大変だ",
        "子どもを産んだら職場に戻りにくいんです",
        "これからの農家はどうなるの",
        "教育都市",
        "昭和36年10月5日生",
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_no_project_links_because_city_projects_unregistered() -> None:
    # Utsunomiya City has no registered plan projects (only a
    # plan review), so no promise is linked to a project; the
    # review packet records this explicitly.
    for record in records():
        assert record["related_project_ids"] == []
        assert "宇都宮市の計画プロジェクトは未登録" in record["extraction_note"]


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-utsunomiya-city-2024-promise-" + subject_id.rsplit("-", 1)[1]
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
        for record in load_json(
            "data/entities/executives/manifesto_source_searches.json"
        )
    }
    search = searches[SEARCH_ID]
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert "段階3（Issue #1186）で2026年12月1日に完了" in search["review_note"]
    assert "公約5件を登録した" in search["review_note"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "佐藤 栄一"
    assert review["promise_records_created"] == 5
    assert review["review_status"] == "reviewed"
    assert "除外した実績項目は0件" in review["review_note"]
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-utsunomiya-city-2024-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
    }
    assert any(
        "計画プロジェクトは未登録" in question
        for question in packet["open_questions"]
    )

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]


def test_bulletin_source_record_url_was_corrected() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    # Stage 1 registered the capture with a mistyped official
    # path (001/033/828); stage 3 corrected it to the real
    # path (001/025/509) at the same capture timestamp, with
    # the digest re-verified against the recorded SHA-256.
    assert source["url"] == CORRECTED_URL
    assert source["organization"] == "宇都宮市選挙管理委員会"
    assert SHA256 in source["notes"]
    assert "是正した" in source["notes"]
