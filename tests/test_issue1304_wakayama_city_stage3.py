"""Issue #1304 stage 3: Wakayama City mayor promises from the bulletin."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXECUTIVES = ROOT / "data" / "entities" / "executives"
REVIEWED = ROOT / "data" / "reviewed" / "wakayama-prefecture"

TERM_ID = "jp-local-302015-executive-2026-08-25"
BULLETIN = "wakayama-city-mayor-election-2026-bulletin"

EXPECTED_TEXTS = [
    (
        "地域産業振興プロジェクト\n"
        "化学、木工、繊維といった地場産業を活性化して雇用を創出し、所得を増やします。"
        "魅力ある地元産品を生み出し、ふるさと納税を倍増します。"
    ),
    (
        "きれいな内川と日本一の干潟の再生\n"
        "市民の憩いの場となり、観光客も楽しめる水辺をつくります。"
        "日本一の干潟で潮干狩り、ラムサール条約登録を目指します。"
    ),
    (
        "高齢者モビリティの導入と地域支えあいネットワーク\n"
        "公共交通を補完する移動手段を整備し、高齢者の外出機会を確保します。"
        "地元企業、行政、福祉サービス、地域コミュニティが連携し、支えあいの仕組みづくりを進めます。"
    ),
    (
        "地産地消で健康生活・農林水産業を活性化\n"
        "学校給食にはできるだけ低農薬の食材・地元産を使います。"
        "循環型農業をすすめて、耕作放棄地の解消をはかります。"
    ),
    (
        "女性の活躍を支援するまちづくり\n"
        "女性が安心して働き、子育てし家族を守ることができる環境づくりを進めます。"
        "子育て支援制度の利用促進、就労再就職支援、仕事と家庭の両立支援、ひとり親家庭支援、"
        "女性支援対策室の設置などに取り組みます。"
    ),
]
EXPECTED_AREAS = [
    "industry_and_economy",
    "environment_and_climate",
    "health_welfare_and_community",
    "industry_and_economy",
    "universal_city_and_inclusion",
]
PROMISE_IDS = [f"{TERM_ID}-promise-{i:03d}" for i in range(1, 6)]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def by_id(records, record_id):
    matches = [r for r in records if r["id"] == record_id]
    assert len(matches) == 1, record_id
    return matches[0]


def test_wakayama_city_mayor_stage3_promises():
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
    readme = (REVIEWED / "README.md").read_text(encoding="utf-8")

    assert len(promises) == 1018
    assert len(packets) == 1018
    assert len(reviews) == 81
    assert len(review_packets) == 81

    stage3 = [p for p in promises if p["executive_term_id"] == TERM_ID]
    assert [p["id"] for p in stage3] == PROMISE_IDS
    for promise, text, area in zip(
        stage3, EXPECTED_TEXTS, EXPECTED_AREAS, strict=True
    ):
        assert promise["municipality_id"] == "jp-local-302015"
        assert promise["original_text"] == text
        assert promise["statement_type"] == "directional_commitment"
        assert promise["policy_area"] == area
        assert promise["baseline"] is None
        assert promise["deadline"] is None
        assert promise["funding_statement"] is None
        assert promise["progress_state"] == "not_assessable"
        assert promise["assessability"] == "partially_assessable"
        assert promise["controllability"] == "medium"
        assert promise["related_project_ids"] == []
        assert promise["change_explanation"] is None
        assert promise["review_status"] == "reviewed"
        assert promise["confidence"] == "high"
        assert promise["sources"] == [BULLETIN]
        note = promise["extraction_note"]
        assert "おざき太郎候補欄" in note
        assert "事業接続は行っていない" in note
    assert stage3[0]["target"] == "ふるさと納税を倍増します"
    assert all(p["target"] is None for p in stage3[1:])

    packet_by_subject = {p["subject_id"]: p for p in packets}
    for promise, text in zip(stage3, EXPECTED_TEXTS, strict=True):
        packet = packet_by_subject[promise["id"]]
        assert packet["id"] == (
            "evidence-wakayama-city-2026-promise-"
            + promise["id"].rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {c["field"]: c for c in packet["claims"]}
        assert fields["original_text"]["statement"] == text
        assert fields["original_text"]["source_ids"] == [BULLETIN]
        assert fields["source_provenance"]["source_ids"] == [BULLETIN]
        assert (
            "8567318f02c468bacebdbc54fefc5a04833b2f828e7ad55bed836f3a7ff851d2"
            in fields["source_provenance"]["statement"]
        )
        assert "not_assessable" in fields["progress_state"]["statement"]

    review = by_id(reviews, "manifesto-review-jp-local-302015-2026")
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "尾﨑 太郎"
    assert "おざき太郎候補欄全体" in review["source_location"]
    assert review["confidence"] == "high"
    assert review["review_scope"] == "candidate_panel"
    assert review["statement_boundary"] == "mixed"
    assert review["segmentation_status"] == "segmented"
    assert review["promise_records_created"] == 5
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-07"
    assert "事業接続は行っていない" in review["review_note"]
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    packet = by_id(
        review_packets, "evidence-wakayama-city-2026-manifesto-review"
    )
    assert packet["subject_type"] == "manifesto_review"
    assert packet["subject_id"] == review["id"]
    fields = {c["field"]: c for c in packet["claims"]}
    assert fields["source_location"]["source_ids"] == [BULLETIN]
    assert "かたぎり章浩" in fields["source_location"]["statement"]
    assert "公約レコード5件" in fields["segmentation_status"]["statement"]
    assert (
        "8567318f02c468bacebdbc54fefc5a04833b2f828e7ad55bed836f3a7ff851d2"
        in fields["source_provenance"]["statement"]
    )

    search = by_id(searches, "manifesto-source-search-wakayama-city-2026")
    assert search["result_status"] == "source_registered"
    assert "段階3（Issue #1304）で2026年12月7日に完了し" in search["review_note"]
    search_packet = by_id(
        search_packets, "evidence-manifesto-source-search-wakayama-city-2026"
    )
    result_claims = [
        c for c in search_packet["claims"] if c["field"] == "result_status"
    ]
    assert len(result_claims) == 1
    assert (
        "公約の抽出・登録は段階3（Issue #1304）で2026年12月7日に完了した。"
        in result_claims[0]["statement"]
    )

    assert "8567318f02c468bacebdbc54fefc5a04833b2f828e7ad55bed836f3a7ff851d2" in readme
