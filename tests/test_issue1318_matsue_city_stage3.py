"""Issue #1318 stage 3: Matsue mayor promises from the bulletin."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXECUTIVES = ROOT / "data" / "entities" / "executives"
REVIEWED = ROOT / "data" / "reviewed" / "shimane-prefecture"

TERM_ID = "jp-local-322016-executive-2025-04-24"
BULLETIN = "matsue-city-mayor-election-2025-bulletin"
SHA256 = "ca239d1a45dec6499eaf86073ec64903f22ff8c6e394d7aef3367d5d00ed1589"

EXPECTED_TEXTS = [
    (
        "みんなでチャレンジできる松江\n"
        "起業・創業を支援し、新企業団地の整備や土地利用制度の刷新に取り組みます。"
        "スマート農業や養殖技術を活用した農林水産業振興、持続可能な公共交通体系の確立、"
        "女性・高齢者・障がい者などだれもが活躍でき安心して暮らせるまちづくりを進めます。"
    ),
    (
        "にぎわいのある松江\n"
        "JR松江駅前、総合体育館周辺エリア、宍道湖岸などの再整備を進め、"
        "憩い集い楽しめる空間を創ります。「職人商店街」の形成と「まつえ土曜夜市」の"
        "継続によって、中心市街地の活性化を促進します。"
    ),
    (
        "楽しく子育てできる松江\n"
        "DXによる行政サービスの利便性向上と、こども家庭センターによる"
        "きめ細やかな子育て支援に取り組みます。子ども医療費の助成拡大や"
        "産後ケアの充実により、子育てしやすい環境を創出します。"
    ),
    (
        "MATSUE ブランドの確立\n"
        "朝ドラ「ばけばけ」の放送を好機に、松江城・茶の湯など唯一無二の"
        "コンテンツを生かした観光誘客に取り組みます。豊かな文化・景観を守り"
        "価値向上を図り、ブランド力を高めます。"
    ),
    (
        "市民がふるさとをよくしたいと考える松江\n"
        "ふるさと学習の機会を増やし、学校内外に多様な学びの空間を創り、"
        "こどもたちの主体性と発想力を養います。地域マップなどで魅力を発信し、"
        "その課題をみんなで解決する仕組みと文化を育みます。"
    ),
]
EXPECTED_AREAS = [
    "industry_and_economy",
    "urban_development_and_tourism",
    "childcare_and_childrearing",
    "urban_development_and_tourism",
    "education_and_human_development",
]
PROMISE_IDS = [f"{TERM_ID}-promise-{i:03d}" for i in range(1, 6)]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def by_id(records, record_id):
    matches = [r for r in records if r["id"] == record_id]
    assert len(matches) == 1, record_id
    return matches[0]


def test_matsue_mayor_stage3_promises():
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
        assert promise["municipality_id"] == "jp-local-322016"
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
        assert promise["related_project_ids"] == []
        assert promise["change_explanation"] is None
        assert promise["review_status"] == "reviewed"
        assert promise["confidence"] == "high"
        assert promise["sources"] == [BULLETIN]
        note = promise["extraction_note"]
        assert "上定あきひと候補欄" in note
        assert "テキスト層を持たない" in note
        assert "事業接続は行っていない" in note

    packet_by_subject = {p["subject_id"]: p for p in packets}
    for promise, text in zip(stage3, EXPECTED_TEXTS, strict=True):
        packet = packet_by_subject[promise["id"]]
        assert packet["id"] == (
            "evidence-matsue-city-2025-promise-"
            + promise["id"].rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {c["field"]: c for c in packet["claims"]}
        assert fields["original_text"]["statement"] == text
        assert fields["original_text"]["source_ids"] == [BULLETIN]
        assert fields["source_provenance"]["source_ids"] == [BULLETIN]
        assert "Wayback Machine保存" in fields["source_provenance"]["statement"]
        assert SHA256 in fields["source_provenance"]["statement"]
        assert "not_assessable" in fields["progress_state"]["statement"]

    review = by_id(reviews, "manifesto-review-jp-local-322016-2025")
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "上定 昭仁"
    assert "上定あきひと候補欄全体" in review["source_location"]
    assert review["confidence"] == "high"
    assert review["review_scope"] == "candidate_panel"
    assert review["statement_boundary"] == "mixed"
    assert review["segmentation_status"] == "segmented"
    assert review["promise_records_created"] == 5
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-07"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    packet = by_id(
        review_packets, "evidence-matsue-city-2025-manifesto-review"
    )
    assert packet["subject_type"] == "manifesto_review"
    assert packet["subject_id"] == review["id"]
    fields = {c["field"]: c for c in packet["claims"]}
    assert fields["source_location"]["source_ids"] == [BULLETIN]
    assert "村穂えりこ" in fields["source_location"]["statement"]
    assert "中澄まさひこ" in fields["source_location"]["statement"]
    assert "計5件" in fields["segmentation_status"]["statement"] or (
        "公約レコード5件" in fields["segmentation_status"]["statement"]
    )
    assert "Wayback Machine保存" in fields["source_provenance"]["statement"]
    assert SHA256 in fields["source_provenance"]["statement"]

    search = by_id(searches, "manifesto-source-search-matsue-city-2025")
    assert search["result_status"] == "source_registered"
    assert "段階3（Issue #1318）で2026年12月7日に完了し" in search["review_note"]
    search_packet = by_id(
        search_packets, "evidence-manifesto-source-search-matsue-city-2025"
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
