"""Issue #1304 stage 3: Wakayama governor promises from the bulletin."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXECUTIVES = ROOT / "data" / "entities" / "executives"
REVIEWED = ROOT / "data" / "reviewed" / "wakayama-prefecture"

TERM_ID = "jp-local-300004-executive-2025-06-01"
BULLETIN = "wakayama-pref-governor-election-2025-bulletin"
PILLAR = "jp-local-300004-project-2026-pillar"

EXPECTED_TEXTS = [
    "誰もが未来に向けて歩んで行ける社会を実現します。",
    "また、県内産業の人手不足や収益を高める取組を支援するとともに、誰もが働き続けられる社会をめざします。",
    "未来を創る多様な個性をはぐくむ",
    "いきいきと働くことができる仕事をつくる",
    "いのちと暮らしをまもる",
    "住みよい和歌山、住みたくなる和歌山をめざす",
]
EXPECTED_AREAS = [
    "universal_city_and_inclusion",
    "industry_and_economy",
    "education_and_human_development",
    "industry_and_economy",
    "health_welfare_and_safety",
    "urban_development_and_tourism",
]
EXPECTED_LINKS = [
    [],
    [f"{PILLAR}03-industry-productivity"],
    [f"{PILLAR}02-human-investment", f"{PILLAR}05-inclusive-places"],
    [f"{PILLAR}03-industry-productivity"],
    [f"{PILLAR}04-community-life", f"{PILLAR}06-safety-foundation"],
    [f"{PILLAR}04-community-life"],
]
PROMISE_IDS = [f"{TERM_ID}-promise-{i:03d}" for i in range(1, 7)]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def by_id(records, record_id):
    matches = [r for r in records if r["id"] == record_id]
    assert len(matches) == 1, record_id
    return matches[0]


def test_wakayama_governor_stage3_promises():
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
        assert promise["municipality_id"] == "jp-local-300004"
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
        assert "みやざき泉候補欄" in note
        assert "テキスト層を持たない" in note
        if links:
            assert "推定して接続した" in note
            assert "接続は推定である" in note
        else:
            assert "接続していない" in note

    packet_by_subject = {p["subject_id"]: p for p in packets}
    for promise, text in zip(stage3, EXPECTED_TEXTS, strict=True):
        packet = packet_by_subject[promise["id"]]
        assert packet["id"] == (
            "evidence-wakayama-pref-2025-promise-"
            + promise["id"].rsplit("-", 1)[1]
        )
        assert packet["subject_type"] == "promise"
        assert packet["review_status"] == "reviewed"
        fields = {c["field"]: c for c in packet["claims"]}
        assert fields["original_text"]["statement"] == text
        assert fields["original_text"]["source_ids"] == [BULLETIN]
        assert fields["source_provenance"]["source_ids"] == [BULLETIN]
        assert "Wayback Machine保存" in fields["source_provenance"]["statement"]
        assert (
            "6041321cedd9acb4a1ef433186b3a0584dd24f96000c379a423645e20ce24dfd"
            in fields["source_provenance"]["statement"]
        )
        assert "not_assessable" in fields["progress_state"]["statement"]

    review = by_id(reviews, "manifesto-review-jp-local-300004-2025")
    assert review["executive_term_id"] == TERM_ID
    assert review["source_id"] == BULLETIN
    assert review["candidate_name"] == "宮﨑 泉"
    assert "みやざき泉候補欄全体" in review["source_location"]
    assert review["confidence"] == "high"
    assert review["review_scope"] == "candidate_panel"
    assert review["statement_boundary"] == "mixed"
    assert review["segmentation_status"] == "segmented"
    assert review["promise_records_created"] == 6
    assert review["review_status"] == "reviewed"
    assert review["last_reviewed_at"] == "2026-12-07"
    assert "所有者本人のレビューとしては記録しない" in review["review_note"]

    packet = by_id(
        review_packets, "evidence-wakayama-pref-2025-manifesto-review"
    )
    assert packet["subject_type"] == "manifesto_review"
    assert packet["subject_id"] == review["id"]
    fields = {c["field"]: c for c in packet["claims"]}
    assert fields["source_location"]["source_ids"] == [BULLETIN]
    assert "松坂みち子" in fields["source_location"]["statement"]
    assert "計6レコード" in fields["segmentation_status"]["statement"]
    assert "Wayback Machine保存" in fields["source_provenance"]["statement"]
    assert fields["related_project_ids"]["source_ids"] == [
        "wakayama-pref-plan-page",
        "wakayama-pref-plan-overview",
        "wakayama-pref-plan-ch2-action-plan",
        "wakayama-pref-plan-ch3-promotion",
    ]
    assert "計7組" in fields["related_project_ids"]["statement"]
    assert "柱1「海外の活力を取り込む」" in fields["related_project_ids"]["statement"]

    project_by_id = {p["id"]: p for p in projects}
    for promise in stage3:
        for project_id in promise["related_project_ids"]:
            assert promise["id"] in project_by_id[project_id]["related_promise_ids"]
    linked_pairs = sum(
        len(p["related_project_ids"]) for p in stage3
    )
    assert linked_pairs == 7
    assert project_by_id[f"{PILLAR}01-global-engagement"]["related_promise_ids"] == []

    search = by_id(searches, "manifesto-source-search-wakayama-pref-2025")
    assert search["result_status"] == "source_registered"
    assert "段階3（Issue #1304）で2026年12月7日に完了し" in search["review_note"]
    search_packet = by_id(
        search_packets, "evidence-manifesto-source-search-wakayama-pref-2025"
    )
    result_claims = [
        c for c in search_packet["claims"] if c["field"] == "result_status"
    ]
    assert len(result_claims) == 1
    assert (
        "公約の抽出・登録は段階3（Issue #1304）で2026年12月7日に完了した。"
        in result_claims[0]["statement"]
    )

    assert "## Stage 3 (Issue #1304)" in readme
    assert "6041321cedd9acb4a1ef433186b3a0584dd24f96000c379a423645e20ce24dfd" in readme
