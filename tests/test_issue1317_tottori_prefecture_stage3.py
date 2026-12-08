"""Issue #1317 stage 3: Tottori governor promises from the bulletin.

The source is the official 2023 Tottori gubernatorial
election bulletin PDF as published on the prefectural
election commission's election record page (the candidates'
submitted manuscripts printed as submitted), located and
registered at stage 1 and retrieved again at stage 3
(1 page, 1,031,680 bytes, SHA-256
b6e0407983619f5d27f12353e1034946bc089b88f3b58bfd477ae0005c
374c40, byte-identical to the stage-1 record). The PDF
carries no text layer, so the texts were transcribed
visually from the printed image and re-checked against
enlarged crops. Governor Hirai's panel (page 1, upper half)
carries the headlines "鳥取★さいこう★チャレンジ" and
"再興!最高!さあ、行こう!", an achievements list of eight
bullet-marked items under "平井しんじの歩み", a two-sentence
lead-in, three columns of star-marked items -- "ふるさとの
元気★さいこう" (12 items), "健康・安心★さいこう" (12 items)
and "人・暮らし★さいこう" (11 items) -- vertical slogans, a
photograph and the candidate name. The registration unit
follows the bulletin's own structure: the lead-in's first
sentence is one record (the Wakayama governor precedent of
registering the panel's lead commitment sentence) and each
star-marked item is one record -- 36 records in total. The
lead-in's second sentence is a slogan-like call, the
achievements list states past results, and the headlines,
slogans and photograph are stances or apparatus, not
itemised promises; the other candidate's panel (Fukuzumi
Hideyuki, page 1 lower half) is a separate panel and out of
scope. The subscript "2" of "CO2" is transcribed as a plain
"2" (the Shiga governor precedent), "Wifi" is transcribed
as printed (the strategy's KPI prints "Wi-Fi"), and the
third item of the first column ends with "働き方改革も" as
printed. Six items state numeric goals in their text, so
those goal phrases are recorded in the target field; no
item states a deadline or a funding method, and every
record is a directional commitment as a whole. The term
started on 2023-04-13, but no official progress evaluation
of the individual bulletin items has been published (the
prefecture publishes no per-indicator progress grading for
the strategy either), so every record is not_assessable
(the Fukui governor / Ishikawa governor / Toyama governor /
Shiga governor precedents). Stage 2 (PR #1323) had already
registered the strategy's four chapters as projects, so 33
promises were linked to all four chapters bidirectionally
(38 pairs), as inferred links from the item and chapter
wording. The lead-in sentence, the nuclear-safety item and
the abduction / civil-protection item have no direct
counterpart in the strategy's chapters and stay unlinked
with the positions recorded. The review and promotion
judgement rests on the owner's 2026-11-15 delegation to
Muse and is not recorded as the owner's own review.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]

MUNICIPALITY_ID = "jp-local-310000"
TERM_ID = "jp-local-310000-executive-2023-04-13"
BULLETIN_ID = "tottori-pref-governor-election-2023-bulletin"
REVIEW_ID = "manifesto-review-jp-local-310000-2023"
SEARCH_ID = "manifesto-source-search-tottori-pref-2023"
SHA256 = "b6e0407983619f5d27f12353e1034946bc089b88f3b58bfd477ae0005c374c40"
BULLETIN_URL = "https://www.pref.tottori.lg.jp/secure/1412015/05_R5touitu_1hen_10.pdf"

CH1 = "jp-local-310000-project-2024-chapter01-nature-ism"
CH2 = "jp-local-310000-project-2024-chapter02-community"
CH3 = "jp-local-310000-project-2024-chapter03-rhythm"
CH4 = "jp-local-310000-project-2024-chapter04-digital-reform"

# The lead-in's first sentence and the 35 star-marked items
# of Governor Hirai's panel, in registration order (lead-in,
# then the left, middle and right columns), transcribed from
# the printed image. Any wording drift against the panel
# must fail here.
EXPECTED_ORIGINAL_TEXTS: list[str] = [
    "一人ひとりを、ふるさとを、仕事を、暮らしを、健康と安心を「再興」し、鳥取県から「最高」に明るい未来をひらく新たなチャレンジに乗り出します。",
    "コロナ禍からの再興へ、観光・飲食業をはじめとした事業者や生活困難者など、実情に即した支援を機動的に展開",
    "事業承継、創業、人材開発、リスキリングを進め、デジタル・脱炭素化など企業の新分野挑戦と雇用拡充を支援",
    "企業物価高騰等を乗り越えるため、経営改善、技術革新、生産性向上、海外も含む販路開拓を助成し、働き方改革も",
    "農林水産業、商工業など産業活力を強化し、今後10年間を目標に農業生産1千億円、製造品出荷1兆円へ再興",
    "全国に冠たる食の生産地として鳥取ブランドを内外に展開し、地元の店・宿でも味わえる「食パラダイス鳥取県」へ",
    "デジタルも活用した新時代を切り拓く地域振興に挑み、生活、農林水産、医療・福祉等の向上で元気づくり",
    "若者の県内就職、副業・兼業・ワーケーション等の関係人口を拡大し、年間3千人移住で地域や企業を元気に",
    "「まんが王国とっとり2.0」、鉄道、サイクリング、サウナ、キャンプ、アドベンチャーなど新たな観光を展開",
    "大阪・関西万博出展や国内外との航空路線充実を実現し、外国人インバウンド復活を含め交流人口を飛躍的に拡大",
    "山陰道全線開通、米子境港間・南北道路の高速道路推進や河川・港湾整備等を図り、高速道路網を活かし活力醸成",
    "県立美術館年間20万人の利用を目指すとともに、県立博物館改修に着手し、市町村・地域と連携して芸術振興",
    "企業、若者、地域、NPO、行政等の連携によるSDGs推進プロジェクトを展開し、安心で持続可能な世界に貢献",
    "新型コロナを乗り越え、「鳥取県版CDC」など医療・地域・行政一丸となり感染症や疾病を克服する体制を構築",
    "更年期障がいや認知症等の専門的対策も含めて、訪問看護対応500人確保など医療・福祉・行政で安心確立",
    "孤独・孤立を防ぎ温もりのある「絆・支え愛」の地域づくりに向け、福祉・就労など市町村等と連携支援",
    "8050問題、ヤングケアラー、老老介護、ひとり親家庭等へ、相談・支援など人に寄り添ったきめ細かな対策",
    "「犯罪被害者支援基金」や行政対応など独自の被害者支援を講じ、特殊詐欺など犯罪のないまちづくりを推進",
    "環境イニシアティブを進め、「自然共生サイト」を設け、環境推進活動、農業堆肥施設・下水道広域化等を展開",
    "皆伐再造林を150haに拡大し、健康省エネ住宅普及、再生可能エネルギー割合50%実現など、CO2削減へ貢献",
    "世界ジオパーク完全再認定やナショナルサイクルルートに挑戦し、砂丘西側整備など大自然を生かす地域づくり",
    "防災士、災害ケースマネジメント、支え愛マップ、避難所Wifi化等のデジタル化、河床掘削など防災体制向上",
    "安全を第一義とし、周辺地域である本県の特性や意見に十分配慮した原子力発電所安全確保を要求し対策を推進",
    "「買物安心確保事業」を展開し、地域交通等の重要な社会生活基盤を市町村・事業者と協力し機能維持・活性化",
    "一日も早い拉致被害者帰国実現を政府に求めるとともに、国民保護訓練などで万一に備えた体制を強化",
    "小児医療・保育等の一層の負担軽減などニーズに即した「シン・子育て王国とっとり」推進事業で子育てを応援",
    "医療的ケア児の療育・教育・生活を支援し、強度行動障がいや不登校など、地域のネットワークで安心確立",
    "DXを駆使し学力向上を図り、英語教育や情報教育を進め、スポーツやアートも含め世界に羽ばたく人材育成",
    "若者が活躍する県政スタイルに向けて、ふるさと教育を進め、若者と共にSNSなど地域の魅力発信等を展開",
    "えんトリーや縁ナビを活用し、市町村等とも協力し、出会いを創出する「カップル倍増作戦」で年500組を実現",
    "障がい者差別解消法を先取りした「あいサポート運動」を進め、新たな工賃向上プランなど共生社会を確立",
    "手話の聖地として「手話フェス」を開催するなど、コミュニケーションや職場・社会のバリアフリー対策推進",
    "「ねんりんピックはばたけ鳥取2024」成功と、シニア世代の活躍・健康づくりやデジタル社会対応を推進",
    "女性が輝きLGBT等の差別なく、皆が尊重され、インターネット等での人権侵害を防ぐ社会づくりを確立",
    "新たな県庁改革プランを策定し、県の健全財政を確保するとともに、県庁の人材・組織育成や「カイゼン」展開",
    "世界を覆い始めた民主主義の危機に対抗し、住民等の地域活動を支援し、鳥取県から参加型自治モデルを確立",
]

EXPECTED_POLICY_AREAS = [
    "universal_city_and_inclusion",
    "industry_and_economy",
    "industry_and_economy",
    "industry_and_economy",
    "industry_and_economy",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "transport_infrastructure",
    "urban_development_and_tourism",
    "environment_and_climate",
    "health_welfare_and_safety",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "safety_and_disaster_prevention",
    "environment_and_climate",
    "environment_and_climate",
    "environment_and_climate",
    "safety_and_disaster_prevention",
    "safety_and_disaster_prevention",
    "transport_infrastructure",
    "safety_and_disaster_prevention",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "education_and_human_development",
    "education_and_human_development",
    "childcare_and_childrearing",
    "universal_city_and_inclusion",
    "universal_city_and_inclusion",
    "health_welfare_and_community",
    "universal_city_and_inclusion",
    "fiscal_administrative_reform",
    "universal_city_and_inclusion",
]

# The six items that state numeric goals in their text carry
# the goal phrase in target; all other records have no target.
EXPECTED_TARGETS: list[str | None] = [None] * 36
EXPECTED_TARGETS[4] = "今後10年間を目標に農業生産1千億円、製造品出荷1兆円"
EXPECTED_TARGETS[7] = "年間3千人移住"
EXPECTED_TARGETS[11] = "県立美術館年間20万人の利用"
EXPECTED_TARGETS[14] = "訪問看護対応500人確保"
EXPECTED_TARGETS[19] = "皆伐再造林を150haに拡大、再生可能エネルギー割合50%実現"
EXPECTED_TARGETS[29] = "「カップル倍増作戦」で年500組を実現"

# Inferred promise -> chapter links (no official mapping has
# been published). 33 promises link to the four chapters
# (38 pairs); the lead-in (index 1), the nuclear-safety item
# (index 23) and the abduction / civil-protection item
# (index 25) stay unlinked.
EXPECTED_PROJECT_LINKS: list[list[str]] = [
    [],
    [CH2, CH3],
    [CH3],
    [CH2, CH3],
    [CH1, CH3],
    [CH1],
    [CH4],
    [CH2, CH3],
    [CH1],
    [CH1],
    [CH1],
    [CH1],
    [CH2],
    [CH2],
    [CH2],
    [CH2],
    [CH2],
    [CH2],
    [CH1],
    [CH1],
    [CH1],
    [CH3],
    [],
    [CH2],
    [],
    [CH2],
    [CH2],
    [CH2],
    [CH2],
    [CH2],
    [CH2],
    [CH2],
    [CH1, CH2],
    [CH2],
    [CH4],
    [CH2],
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


def test_all_36_items_registered_verbatim_in_panel_order() -> None:
    items = records()
    assert [record["original_text"] for record in items] == EXPECTED_ORIGINAL_TEXTS
    assert [record["id"] for record in items] == [
        f"{TERM_ID}-promise-{index:03d}" for index in range(1, 37)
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
            "選挙公報（県選管公式「選挙の記録」ページに掲載される候補者提出原稿の印刷イメージPDF）"
        )


def test_policy_area_distribution() -> None:
    assert [record["policy_area"] for record in records()] == EXPECTED_POLICY_AREAS


def test_targets_only_where_the_text_states_numeric_goals() -> None:
    for record, target in zip(records(), EXPECTED_TARGETS, strict=True):
        assert record["target"] == target
        assert record["baseline"] is None
        assert record["deadline"] is None
        assert record["funding_statement"] is None
        assert record["change_explanation"] is None
        assert record["statement_type"] == "directional_commitment"
        assert record["assessability"] == "partially_assessable"
        assert record["controllability"] == "medium"
        if target is not None:
            # The target phrase is drawn from the item's own
            # text (the reforestation / renewable-energy item
            # joins its two printed goal phrases).
            for fragment in target.split("、"):
                assert fragment in record["original_text"]


def test_achievements_slogans_and_other_candidate_not_registered() -> None:
    texts = [record["original_text"] for record in records()]
    for non_promise_line in (
        "全国最少の累計感染者数",  # the achievements list
        "手話言語条例",  # the achievements list
        "さあ、行こう",  # the lead-in's slogan-like second sentence
        "危機を突破し",  # the vertical slogan
        "一身を捧げます",  # the vertical slogan
        "福住",  # the other candidate's panel (page 1, lower half)
        "消費税は5%",  # the other candidate's items
        "島根原発",  # the other candidate's items
    ):
        assert all(non_promise_line not in text for text in texts)


def test_progress_not_assessable_without_official_evaluation() -> None:
    for record in records():
        assert record["progress_state"] == "not_assessable"


def test_project_links_follow_the_strategy_chapters_bidirectionally() -> None:
    items = records()
    projects = {
        project["id"]: project
        for project in load_json("data/reviewed/tottori-prefecture/projects.json")
    }
    assert len(projects) == 4
    total_pairs = 0
    for record, expected_ids in zip(items, EXPECTED_PROJECT_LINKS, strict=True):
        assert record["related_project_ids"] == expected_ids
        total_pairs += len(expected_ids)
        for project_id in expected_ids:
            assert record["id"] in projects[project_id]["related_promise_ids"]
        if expected_ids:
            assert "推定して接続した" in record["extraction_note"]
            assert "接続は推定である" in record["extraction_note"]
        else:
            assert "接続していない" in record["extraction_note"]
    assert total_pairs == 38
    per_chapter = {
        chapter: len(projects[chapter]["related_promise_ids"])
        for chapter in (CH1, CH2, CH3, CH4)
    }
    assert per_chapter == {CH1: 10, CH2: 20, CH3: 6, CH4: 2}


def test_evidence_packets_cover_every_promise() -> None:
    packets = packets_by_subject()
    assert set(packets) == {record["id"] for record in records()}
    for subject_id, packet in packets.items():
        assert_valid("schemas/evidence_packet.schema.json", packet)
        assert packet["id"] == (
            "evidence-tottori-pref-2023-promise-" + subject_id.rsplit("-", 1)[1]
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
    assert search["manifesto_source_ids_found"] == [BULLETIN_ID]
    assert search["nonexistence_claim"] is False
    assert "段階3（Issue #1317）で2026年12月7日に完了し" in search["review_note"]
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
    assert packet["id"] == "evidence-manifesto-source-search-tottori-pref-2023"
    result_claim = next(
        claim for claim in packet["claims"] if claim["field"] == "result_status"
    )
    assert "source_registered" in result_claim["statement"]
    assert "段階3（Issue #1317）で2026年12月7日に完了した" in result_claim["statement"]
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
    assert review["source_id"] == BULLETIN_ID
    assert review["candidate_name"] == "平井 伸治"
    assert review["promise_records_created"] == 36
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
    assert packet["id"] == "evidence-tottori-pref-2023-manifesto-review"
    assert packet["subject_type"] == "manifesto_review"
    assert {claim["field"] for claim in packet["claims"]} == {
        "source_location",
        "segmentation_status",
        "source_provenance",
        "related_project_ids",
    }
    assert any("未接続" in question for question in packet["open_questions"])

    terms = {
        record["id"]: record
        for record in load_json("data/entities/executives/executive_terms.json")
    }
    assert terms[TERM_ID]["manifesto_source_ids"] == [BULLETIN_ID]
    assert BULLETIN_ID in terms[TERM_ID]["sources"]


def test_registry_totals_after_stage3() -> None:
    assert len(load_json("data/entities/executives/promises.json")) == 1002
    assert len(load_json("data/entities/executives/promise_evidence_packets.json")) == 1002
    assert len(load_json("data/entities/executives/manifesto_reviews.json")) == 79
    assert (
        len(load_json("data/entities/executives/manifesto_review_evidence_packets.json"))
        == 79
    )


def test_bulletin_source_registered_from_the_official_page() -> None:
    # The bulletin source was registered at stage 1; stage 3
    # adds no catalog record.
    catalog = load_json("data/catalog/executive_sources.json")
    assert catalog["version"] == "0.111.0"
    assert len(catalog["records"]) == 494
    by_id = {record["id"]: record for record in catalog["records"]}
    source = by_id[BULLETIN_ID]
    assert source["url"] == BULLETIN_URL
    assert source["organization"] == "鳥取県選挙管理委員会"
    assert "b6e04079" in source["notes"]


def test_readme_records_stage3() -> None:
    readme = (ROOT / "data" / "reviewed" / "tottori-prefecture" / "README.md").read_text(
        encoding="utf-8"
    )
    assert "## Stage 3 (Issue #1317)" in readme
    assert SHA256 in readme
