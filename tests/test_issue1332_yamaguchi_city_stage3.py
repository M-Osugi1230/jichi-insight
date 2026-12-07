"""Issue #1332 stage 3: Yamaguchi City mayor promises.

At stage 1 the 2025 Yamaguchi City mayoral election
bulletin could not be located -- the city election
commission's current pages, the election-period Wayback
Machine captures of its pages (15 October 2025), the city
site, general web search and election information sites
were all checked -- and the search was recorded as
no_stable_primary_source_found, with the issuance itself
left undecided because the city does issue bulletins for
city assembly elections (the 26 April 2026 issue is live).
At stage 3 the bulletin file was located by listing the
election-bulletin files on the Senkyo Dot Com (Ichini
Inc.) CDN through the Wayback Machine CDX index by file
name. The downloaded file (1 page, 1,780,564 bytes,
SHA-256
ceb20e680aeabdbf5ba26a333fb2ec41a4eaed1e0a9c5a1af35e75e405b8e5dd)
has a SHA-1 digest identical to the Wayback CDX record of
the same file's election-period capture (24 October 2025,
HTTP 200), and its masthead (令和7年10月26日執行 山口市長
選挙 選挙公報, publisher: Yamaguchi City election
commission) and the note that the bulletin prints the
candidates' submitted manuscripts as submitted confirm it
is the commission's bulletin itself: the mayoral bulletin
was issued. The registered URL is the CDN copy (the
Fukuoka and Okayama mayor precedents). The PDF carries a
text layer, but the registered texts were transcribed
visually from the printed image and cross-checked against
the text layer and enlarged crops. Mayor Ito's panel
(page 1, upper left) carries the headline "市民を大切に。
地域を大切に。", a lead-in, the four numbered items of
"新たなまちづくりへの挑戦", the slogan "ずっと元気な県都
山口。安心。つながり。明るい未来。", the six circle-marked
items of "新たな取組（主なもの）", a small-print list of
first-term achievements, a photograph and the candidate
name. The registration unit follows the bulletin's own
structure (the Matsue mayor and Shimane governor
precedents): each numbered item (title and body) and each
circle-marked item is one record -- 10 records in total.
The headline, lead-in, slogan, the achievements list
(past results), the photograph and the name are not
records; the other candidate's panel (Sasaki Tadao) is a
separate panel on the same page. No item states a numeric
goal, a deadline or a funding method (the "10,000 people"
in the fourth circle-marked item is part of a project
name), so every record is a directional commitment, and
no official progress evaluation of the individual items
has been published, so every record is not_assessable.
Project links: none, because the Second Yamaguchi City
Comprehensive Plan's projects are not registered on this
site (only the plan review is) -- the Nagano and Matsue
mayor precedents. The review and promotion judgement
rests on the owner's 2026-11-15 delegation to Muse and
is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-352039"
TERM_ID = "jp-local-352039-executive-2025-11-13"
BULLETIN = "yamaguchi-city-mayor-election-2025-bulletin"
REVIEW_ID = "manifesto-review-jp-local-352039-2025"
SEARCH_ID = "manifesto-source-search-yamaguchi-city-2025"
SHA256 = "ceb20e680aeabdbf5ba26a333fb2ec41a4eaed1e0a9c5a1af35e75e405b8e5dd"
BULLETIN_URL = (
    "https://prod-cdn.go2senkyo.com/public/senkyo_koho/24484/"
    "20251026%E5%B1%B1%E5%8F%A3%E5%B8%82%E9%95%B7%E9%81%B8%E6%8C%99.pdf"
)

EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "都市全体の元気度をあげる\n市民一人ひとり、地域、事業者の皆さんの活動量をもっと上げて、都市全体の活力や元気度を高めます。",
    "選ばれるまちへ\n山口に来たい、住み続けたいと思ってもらえる「山口らしさ全開」のまちに。都市の魅力をもっと引き出していきます。21の地域が響き合う、美しい地域連合都市山口をつくります。",
    "まちをスマートに\n重複する施設や複雑な仕組みを、市民や地域の皆さんと共に、もっと分かりやすく持続可能な仕組みをつくります。デジタルとグリーンで人が中心のやさしいまちをつくります。",
    "元気な県都づくり\n若者・子育て世代が活躍できる県都としての「広域県央中核都市づくり」と「個性と安心の21地域づくり」を進めます。安全安心、子育て・教育、強いコミュニティづくりに取組みます。",
    "小中学校のトイレ洋式化、体育館のエアコン整備。",
    "まちなかウォーカブルの推進を含めた中心市街地一帯の整備、パークロード周辺の公共施設の連携強化。新山口駅周辺の市街地拡大・駐車場整備促進。",
    "元気な農林水産業・地場産業づくり。農山村等の地域拠点の機能強化。地域交流センターでもっと元気に。",
    "国道9号・2号整備促進。居住促進（南部10,000人PJ・県農業試験場跡地や県立大学南キャンパス跡地活用）、県の玄関口・新山口駅周辺の更なる発展。",
    "観光コンベンションシティ山口のまちづくり。武道館の整備。プロスポーツを観る支える環境づくり、学都山口・地域連携強化。など",
    "公共施設等の利活用・一体化。高齢者をはじめあらゆる市民が生き生き健康なまちづくり。"
    "女性活躍の環境づくり など",
]

EXPECTED_POLICY_AREAS = [
    "universal_city_and_inclusion",
    "city_image_and_public_relations",
    "fiscal_administrative_reform",
    "universal_city_and_inclusion",
    "education_and_human_development",
    "urban_development_and_tourism",
    "industry_and_economy",
    "transport_infrastructure",
    "urban_development_and_tourism",
    "health_welfare_and_community",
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


def test_all_10_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 11)
    ]
    for record in items:
        assert_valid("schemas/promise.schema.json", record)
        assert record["municipality_id"] == MUNICIPALITY_ID
        assert record["executive_term_id"] == TERM_ID
        assert record["sources"] == [BULLETIN]
        assert record["plain_summary"]
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["source_location"].startswith(
            "選挙公報（全1ページ。市選管発行の候補者提出原稿の印刷イメージPDF）"
        )


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_no_targets_and_no_project_links() -> None:
    for record in records():
        assert record["target"] is None
        assert record["baseline"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"
        assert record["progress_state"] == "not_assessable"
        # The city plan's projects are not registered, so
        # the promises stay unlinked (Nagano / Matsue).
        assert record["related_project_ids"] == []
        assert "事業接続は行っていない" in record["extraction_note"]


def test_headline_achievements_and_other_candidate_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "市民を大切に",  # the headline
        "合併モード",  # the lead-in
        "ずっと元気な県都山口",  # the slogan
        "約217億円の経済対策",  # the achievements list
        "第2子以降の保育料無償化",  # the achievements list
        "ささき",  # the other candidate's panel
        "市民税を減税",  # the other candidate's items
    ):
        assert all(non_promise_line not in text for text in texts)


def test_evidence_packets_cover_every_promise() -> None:
    packets = {
        packet["subject_id"]: packet
        for packet in load_json("data/entities/executives/promise_evidence_packets.json")
        if packet["subject_id"].startswith(TERM_ID)
    }
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-yamaguchi-city-2025-promise-" + subject_id.rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {"original_text", "source_provenance", "progress_state"} <= fields
        provenance = next(
            claim for claim in packet["claims"] if claim["field"] == "source_provenance"
        )
        assert SHA256 in provenance["statement"]


def test_search_overturned_and_review_registered() -> None:
    searches = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_source_searches.json")
    }
    search = searches[SEARCH_ID]
    assert_valid("schemas/manifesto_source_search.schema.json", search)
    assert search["executive_term_id"] == TERM_ID
    assert search["result_status"] == "source_registered"
    assert search["manifesto_source_ids_found"] == [BULLETIN]
    assert BULLETIN in search["checked_source_ids"]
    assert search["nonexistence_claim"] is False
    assert "市長選挙の選挙公報は発行されていた" in search["review_note"]
    assert "所有者本人のレビューではない" in search["review_note"]
    assert not any("段階3" in action for action in search["next_actions"])

    search_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_source_search_evidence_packets.json"
        )
    }
    packet = search_packets[SEARCH_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-manifesto-source-search-yamaguchi-city-2025"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "公約レコード10件" in result_claim["statement"]
    found_claim = next(
        claim
        for claim in packet["claims"]
        if claim["field"] == "manifesto_source_ids_found"
    )
    assert SHA256 in found_claim["statement"]

    reviews = {
        record["id"]: record
        for record in load_json("data/entities/executives/manifesto_reviews.json")
    }
    review = reviews[REVIEW_ID]
    assert_valid("schemas/manifesto_review.schema.json", review)
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "伊藤 和貴"
    assert review["promise_records_created"] == 10
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-07"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    review_packets = {
        packet["subject_id"]: packet
        for packet in load_json(
            "data/entities/executives/manifesto_review_evidence_packets.json"
        )
    }
    packet = review_packets[REVIEW_ID]
    assert_valid("schemas/evidence_packet.schema.json", packet)
    assert packet["id"] == "evidence-yamaguchi-city-2025-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    assert any("事業接続は行っていない" in q for q in packet["open_questions"])

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN]
    assert BULLETIN in terms[TERM_ID]["sources"]

    term_packets = {
        packet["subject_id"]: packet
        for packet in load_json("data/entities/executives/evidence_packets.json")
    }
    packet = term_packets[TERM_ID]
    fields = {claim["field"] for claim in packet["claims"]}
    assert "manifesto_source_ids" in fields
    claim = next(c for c in packet["claims"] if c["field"] == "manifesto_source_ids")
    assert SHA256 in claim["statement"]


def test_bulletin_source_registered_with_digest_match() -> None:
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.108.0"
    assert len(catalog["records"]) == 479
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "山口市選挙管理委員会"
    assert source["municipality_key"] == "yamaguchi-city"
    assert "ceb20e68" in source["notes"]
    assert "3RJOZA3LIXGR2G2A5NGQIEFYU56RLL3Z" in source["notes"]


def test_readme_records_stage3() -> None:
    readme = (ROOT / "data" / "reviewed" / "yamaguchi-prefecture" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "## Stage 3 (Issue #1332)" in readme
    assert SHA256 in readme
