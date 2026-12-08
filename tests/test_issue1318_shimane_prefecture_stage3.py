"""Issue #1318 stage 3: Shimane governor promises from the bulletin."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXECUTIVES = ROOT / "data" / "entities" / "executives"
REVIEWED = ROOT / "data" / "reviewed" / "shimane-prefecture"

TERM_ID = "jp-local-320005-executive-2023-04-30"
BULLETIN = "shimane-pref-governor-election-2023-bulletin"
GOAL = "jp-local-320005-project-2025-goal"
G01 = f"{GOAL}01-vital-industry"
G02 = f"{GOAL}02-marriage-childcare"
G03 = f"{GOAL}03-region-preserve-grow"
G04 = f"{GOAL}04-people-creation"
G05 = f"{GOAL}05-healthy-life"
G06 = f"{GOAL}06-rich-society"
G07 = f"{GOAL}07-life-infrastructure"
G08 = f"{GOAL}08-safety-security"
SHA256 = "a99d2a8b1a91312a1e4588f2377036692ce52a9c5fb87799a08605f7f1c1b66c"

EXPECTED_TEXTS = [
    "水田園芸の推進、畜産の振興、林業の収益力向上、水産物のブランド化などにより、農林水産業の活力を高めます。",
    "事業継承、IT化等によるDX推進、設備投資、新商品開発、販路拡大などへの支援により、商工業の活力を高めます。",
    "島根独自の自然と歴史文化を活かした観光振興を進めます。",
    "山陰自動車道などの社会インフラ整備を進め、離島航路や航空路線、地域交通を維持・充実します。",
    "被災地域等の河川整備、土砂災害対策など、災害に強い県土づくりを進めます。",
    "地域をリードする都市の機能を充実し、その効果が周辺地域に波及する地域づくりを進めます。",
    "県土の大部分を占め、人口減少に直面している中山間地域・離島への支援を充実します。",
    "市町村と連携して、身近な買物・医療・介護をまとめて利用できる地域の拠点づくりを進めます。",
    "結婚、妊娠、出産、子育てまで、切れ目ない細やかな支援を強化します。",
    "子育てと仕事を両立できる環境づくりを、官民一体で進めます。",
    "次世代の島根を担う子供達が、夢や希望を実現できるよう教育を充実します。",
    "ふるさと島根への愛着と誇りを培う「ふるさと教育」を推進します。",
    "一般的な入院までを担う県内7つの医療圏ごとに、医療の機能と人材を確保します。",
    "高齢者に医療・介護・予防・生活支援を総合的に提供する体制を整えます。",
    "障がい者の自立と社会参加を支援します。",
    "女性が個性や能力を発揮しながら活躍できる社会環境の整備を推進します。",
    "保健・医療提供体制の確保、ワクチン接種などに取り組み、感染拡大防止と社会経済活動の両立を図ります。",
    "消費喚起、資金繰り、省エネ設備投資などへの支援を通じて、県民生活と県内事業者を支え、県内経済の回復を図ります。",
]
EXPECTED_AREAS = [
    "industry_and_economy",
    "industry_and_economy",
    "urban_development_and_tourism",
    "transport_infrastructure",
    "safety_and_disaster_prevention",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "urban_development_and_tourism",
    "childcare_and_childrearing",
    "childcare_and_childrearing",
    "education_and_human_development",
    "education_and_human_development",
    "health_welfare_and_community",
    "health_welfare_and_community",
    "universal_city_and_inclusion",
    "universal_city_and_inclusion",
    "health_welfare_and_community",
    "industry_and_economy",
]
EXPECTED_LINKS = [
    [G01],
    [G01],
    [G01],
    [G03, G07],
    [G08],
    [G03],
    [G03],
    [G03],
    [G02],
    [G02, G04],
    [G06],
    [G04],
    [G05],
    [G05],
    [G05],
    [G04],
    [G05],
    [G01],
]
PROMISE_IDS = [f"{TERM_ID}-promise-{i:03d}" for i in range(1, 19)]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def by_id(records, record_id):
    matches = [r for r in records if r["id"] == record_id]
    assert len(matches) == 1, record_id
    return matches[0]


def test_shimane_governor_stage3_promises():
    promises = load_json(EXECUTIVES / "promises.json")
    packets = load_json(EXECUTIVES / "promise_evidence_packets.json")
    reviews = load_json(EXECUTIVES / "manifesto_reviews.json")
    review_packets = load_json(
        EXECUTIVES / "manifesto_review_evidence_packets.json"
    )
    searches = load_json(EXECUTIVES / "manifesto_source_searches.json")
    search_packets = load_json(
        EXECUTIVES / "manifesto_source_search_evidence_packets.json"
    )
    projects = load_json(REVIEWED / "projects.json")
    readme = (REVIEWED / "README.md").read_text(encoding="utf-8")

    assert len(promises) == 1002
    assert len(packets) == 1002
    assert len(reviews) == 79
    assert len(review_packets) == 79

    stage3 = [p for p in promises if p["executive_term_id"] == TERM_ID]
    assert [p["id"] for p in stage3] == PROMISE_IDS
    for promise, text, area, links in zip(
        stage3, EXPECTED_TEXTS, EXPECTED_AREAS, EXPECTED_LINKS, strict=True
    ):
        assert promise["municipality_id"] == "jp-local-320005"
        assert promise["original_text"] == text
        assert promise["statement_type"] == "directional_commitment"
        assert promise["policy_area"] == area
        assert promise["baseline"] is None
        assert promise["target"] is None
        assert promise["deadline"] is None
        assert promise["funding_statement"] is None
        assert promise["progress_state"] == "not_assessable"
        assert promise["assessability"] == "partially_assessable"
        assert promise["controllability"] == "medium"
        assert promise["related_project_ids"] == links
        assert promise["change_explanation"] is None
        assert promise["review_status"] == "reviewed"
        assert promise["confidence"] == "high"
        assert promise["sources"] == [BULLETIN]
        note = promise["extraction_note"]
        assert "丸山たつや候補欄" in note
        assert "テキスト層を持たない" in note
        assert "推定して接続した" in note
        assert "接続は推定である" in note

    packet_by_subject = {p["subject_id"]: p for p in packets}
    for promise, text in zip(stage3, EXPECTED_TEXTS, strict=True):
        packet = packet_by_subject[promise["id"]]
        assert packet["id"] == (
            "evidence-shimane-pref-2023-promise-"
            + promise["id"].rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {c["field"]: c for c in packet["claims"]}
        assert fields["original_text"]["statement"] == text
        assert fields["original_text"]["source_ids"] == [BULLETIN]
        assert fields["source_provenance"]["source_ids"] == [BULLETIN]
        assert "県公式サイトに現存する" in fields["source_provenance"]["statement"]
        assert SHA256 in fields["source_provenance"]["statement"]
        assert "not_assessable" in fields["progress_state"]["statement"]

    review = by_id(reviews, "manifesto-review-jp-local-320005-2023")
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "丸山 達也"
    assert "丸山たつや候補欄全体" in review["source_location"]
    assert review["confidence"] == "high"
    assert review["review_scope"] == "candidate_panel"
    assert review["statement_boundary"] == "mixed"
    assert review["segmentation_status"] == "segmented"
    assert review["promise_records_created"] == 18
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-07"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    packet = by_id(
        review_packets, "evidence-shimane-pref-2023-manifesto-review"
    )
    assert packet["subject_type"] == "manifesto_review"
    assert packet["subject_id"] == review["id"]
    fields = {c["field"]: c for c in packet["claims"]}
    assert fields["source_location"]["source_ids"] == [BULLETIN]
    assert "森谷まさあき" in fields["source_location"]["statement"]
    assert "むこせ慎一" in fields["source_location"]["statement"]
    assert "計18レコード" in fields["segmentation_status"]["statement"]
    assert SHA256 in fields["source_provenance"]["statement"]
    assert fields["related_project_ids"]["source_ids"] == [
        "shimane-pref-plan-page",
        "shimane-pref-plan-book",
        "shimane-pref-plan-kpi-list-r8",
        "shimane-pref-plan-evaluation-r8",
    ]
    assert "計20組" in fields["related_project_ids"]["statement"]

    project_by_id = {p["id"]: p for p in projects}
    for promise in stage3:
        for project_id in promise["related_project_ids"]:
            assert promise["id"] in project_by_id[project_id]["related_promise_ids"]
    linked_pairs = sum(
        len(p["related_project_ids"]) for p in stage3
    )
    assert linked_pairs == 20
    for goal_id in (G01, G02, G03, G04, G05, G06, G07, G08):
        assert project_by_id[goal_id]["related_promise_ids"]

    search = by_id(searches, "manifesto-source-search-shimane-pref-2023")
    assert search["result_status"] == "source_registered"
    assert "段階3（Issue #1318）で2026年12月7日に完了し" in search["review_note"]
    search_packet = by_id(
        search_packets, "evidence-manifesto-source-search-shimane-pref-2023"
    )
    result_claims = [
        c for c in search_packet["claims"] if c["field"] == "result_status"
    ]
    assert len(result_claims) == 1
    assert (
        "公約の抽出・登録は段階3（Issue #1318）で2026年12月7日に完了した。"
        in result_claims[0]["statement"]
    )

    assert "## Stage 3 (Issue #1318)" in readme
    assert SHA256 in readme
