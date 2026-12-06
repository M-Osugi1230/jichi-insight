from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPLETION = ROOT / "data/catalog/wakayama_phase15_completion.json"
QUEUE = ROOT / "data/catalog/phase15_core_capital_review_queue.json"
REVIEWED = ROOT / "data/reviewed/wakayama-city"
CANDIDATE = ROOT / "data/candidates/wakayama-city/review_candidate.json"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_wakayama_review_package_is_the_forty_eighth_completion():
    completion = load(COMPLETION)
    assert completion == {
        "id": "wakayama-phase15-completion",
        "phase": 15,
        "status": "reviewed_complete",
        "official_code": "302015",
        "name_ja": "和歌山市",
        "completed_at": "2026-11-16",
        "completion_depth": "declared_review_package_v1",
        "review_package": {
            "source_catalog_path": "data/catalog/wakayama_phase15_sources.json",
            "plan_review_path": "data/reviewed/wakayama-city/plan_review.json",
            "policy_structure_path": (
                "data/catalog/wakayama_current_policy_structure.json"
            ),
            "progress_review_path": (
                "data/catalog/wakayama_current_progress_review_summary.json"
            ),
            "fiscal_records_path": "data/reviewed/wakayama-city/fiscal_records.json",
            "fiscal_evidence_path": (
                "data/reviewed/wakayama-city/evidence_packets.json"
            ),
            "counts": {
                "basic_goals": 26,
                "basic_plan_measures": 0,
                "promoted_implementation_item_actual_records": 0,
                "fiscal_top_line_records": 3,
            },
        },
        "quality_gate": completion["quality_gate"],
        "deferred_depth": completion["deferred_depth"],
        "completion_boundary": completion["completion_boundary"],
    }

    queue = load(QUEUE)
    assert queue["summary"]["reviewed_complete_count"] == 69
    assert queue["summary"]["pending_record_review_count"] == 0
    assert queue["summary"]["next_official_code"] is None
    entry = next(
        row for row in queue["execution_queue"] if row["official_code"] == "302015"
    )
    assert entry["status"] == "reviewed_complete"
    assert entry["completion_path"] == "data/catalog/wakayama_phase15_completion.json"


def test_wakayama_municipality_and_sources_use_only_official_city_pages():
    municipality = load(REVIEWED / "municipality.json")
    assert municipality["id"] == "jp-local-302015"
    assert municipality["official_code"] == "302015"
    assert municipality["name_ja"] == "和歌山市"
    assert municipality["prefecture_name_ja"] == "和歌山県"
    assert municipality["municipality_type"] == "core_city"
    assert municipality["official_url"] == "https://www.city.wakayama.wakayama.jp/"
    assert municipality["fiscal_years"] == [2024, 2026]
    assert municipality["data_status"] == "reviewed"
    assert municipality["last_verified_at"] == "2026-11-16"
    assert municipality["sources"] == [
        "wakayama-city-home",
        "wakayama-budget-2026",
        "wakayama-settlement-2024",
    ]

    sources = load(ROOT / "data/catalog/wakayama_phase15_sources.json")["sources"]
    assert len(sources) == 4
    for source in sources:
        assert source["official_url"].startswith(
            "https://www.city.wakayama.wakayama.jp/"
        )
        assert "verification_status" not in source


def test_wakayama_sources_match_the_reviewed_package():
    catalog = load(ROOT / "data/catalog/wakayama_phase15_sources.json")
    assert catalog["id"] == "wakayama-phase15-sources"
    assert catalog["name_ja"] == "和歌山市"
    assert catalog["official_code"] == "302015"
    assert catalog["phase"] == 15
    assert catalog["reviewed_at"] == "2026-11-16"

    by_id = {source["id"]: source for source in catalog["sources"]}
    assert set(by_id) == {
        "wakayama-fifth-long-term-plan",
        "wakayama-implementation-2024-2026",
        "wakayama-budget-2026",
        "wakayama-settlement-2024",
    }
    assert by_id["wakayama-fifth-long-term-plan"]["evidence_role"] == (
        "comprehensive_plan"
    )
    assert by_id["wakayama-fifth-long-term-plan"]["format"] == "html"
    assert by_id["wakayama-implementation-2024-2026"]["evidence_role"] == (
        "implementation_plan_and_progress"
    )
    assert by_id["wakayama-budget-2026"]["evidence_role"] == "budget"
    assert by_id["wakayama-settlement-2024"]["evidence_role"] == "settlement"


def test_wakayama_fiscal_records_match_budget_and_settlement_sources():
    records = load(REVIEWED / "fiscal_records.json")
    # Stage 1 (Issue #1304) appended the FY2026 city tax record.
    assert len(records) == 4
    for record in records:
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["value_status"] == "available"
        assert record["value"] is None

    budget = next(record for record in records if record["fiscal_year"] == 2026)
    assert budget["id"] == "jp-local-302015-fiscal-2026-total-expenditure"
    assert budget["amount_yen"] == 165_768_945_000
    assert budget["metric"] == "total_expenditure"
    assert budget["metric_label"] == "一般会計当初予算総額"
    assert budget["stage"] == "initial_budget"
    assert budget["sources"] == ["wakayama-budget-2026"]

    # The FY2026 city tax record appended at stage 1 (Issue #1304):
    # 62,155,253 thousand yen, printed in the revenue-by-item table
    # (p.7) of the same official initial-budget document; the 22
    # revenue items sum to the general-account total above.
    tax = next(
        record
        for record in records
        if record["id"] == "jp-local-302015-fiscal-2026-local-tax"
    )
    assert tax["amount_yen"] == 62_155_253_000
    assert tax["metric"] == "local_tax"
    assert tax["stage"] == "initial_budget"
    assert tax["sources"] == ["wakayama-budget-2026", "wakayama-budget-2026-naiji"]
    assert "62,155,253千円" in tax["note"]

    text = json.dumps(records, ensure_ascii=False)
    # Bill 議案第31号 was recorded with the council's published result
    # wording 『可決』, so the budget must never be rewritten as adopted
    # in its original form (原案可決). The amount was confirmed directly
    # in the official 予算内示資料 at thousand-yen precision.
    assert "議案第31号" in text
    assert "2026年3月13日" in text
    assert "165,768,945千円" in text
    assert "予算内示資料" in text
    assert "原案可決" not in text

    revenue = next(
        record
        for record in records
        if record["fiscal_year"] == 2024 and record["metric"] == "total_revenue"
    )
    expenditure = next(
        record
        for record in records
        if record["fiscal_year"] == 2024 and record["metric"] == "total_expenditure"
    )
    assert revenue["amount_yen"] == 171_406_400_509
    assert expenditure["amount_yen"] == 167_796_054_596
    assert revenue["amount_yen"] - expenditure["amount_yen"] == 3_610_345_913
    assert revenue["stage"] == "settlement"
    assert expenditure["stage"] == "settlement"
    assert revenue["sources"] == ["wakayama-settlement-2024"]
    assert expenditure["sources"] == ["wakayama-settlement-2024"]
    # The FY2024 settlement was certified (認第6号), not rejected; the
    # real balance stays at the thousand-yen precision of the statement.
    assert "認第6号" in text
    assert "2025年12月1日" in text
    assert "3,361,400千円" in text
    assert "不認定" not in text


def test_wakayama_evidence_packets_confirm_fiscal_claims():
    packets = load(REVIEWED / "evidence_packets.json")
    # Stage 1 (Issue #1304) appended the FY2026 city tax packet.
    assert len(packets) == 4
    amounts = set()
    for packet in packets:
        assert packet["review_status"] == "reviewed"
        assert packet["subject_type"] == "fiscal_record"
        for claim in packet["claims"]:
            assert claim["decision"] == "accepted"
            amounts.add(packet["subject_id"])
    assert amounts == {
        "jp-local-302015-fiscal-2026-total-expenditure",
        "jp-local-302015-fiscal-2026-local-tax",
        "jp-local-302015-fiscal-2024-total-revenue",
        "jp-local-302015-fiscal-2024-total-expenditure",
    }

    text = json.dumps(packets, ensure_ascii=False)
    assert "議案第31号" in text
    assert "認第6号" in text
    assert "原案可決" not in text
    assert "レビュー済みレコード" in text
    assert "人間による確認待ちステージング" not in text


def test_wakayama_plan_review_accepts_fifth_plan_and_keeps_linkage_open():
    plan_review = load(REVIEWED / "plan_review.json")
    assert plan_review["id"] == "phase15-wakayama-plan-review"
    assert plan_review["review_status"] == "reviewed"
    assert plan_review["reviewed_at"] == "2026-11-16"
    assert plan_review["next_action"]
    assert plan_review["quality_boundary"]

    by_id = {record["id"]: record for record in plan_review["records"]}
    assert by_id["wakayama-current-plan-period"]["decision"] == "accepted"
    assert "第5次和歌山市長期総合計画" in by_id["wakayama-current-plan-period"][
        "statement"
    ]
    assert "2017年度～2026年度" in by_id["wakayama-current-plan-period"][
        "statement"
    ]
    assert by_id["wakayama-current-policy-structure"]["decision"] == "accepted"
    assert "26の政策" in by_id["wakayama-current-policy-structure"]["statement"]
    assert by_id["wakayama-progress-governance-framework"]["decision"] == (
        "accepted"
    )
    assert "点検・見直し" in by_id["wakayama-progress-governance-framework"][
        "statement"
    ]
    assert by_id["wakayama-plan-transition"]["decision"] == "accepted"
    assert "最終年度" in by_id["wakayama-plan-transition"]["statement"]
    assert "transition_or_unresolved" in by_id["wakayama-plan-transition"][
        "statement"
    ]
    linkage = by_id["wakayama-fy2024-settlement-linkage"]
    assert linkage["decision"] == "not_assessable"
    assert linkage["fiscal_year"] == 2024
    assert "第5次和歌山市長期総合計画" in linkage["statement"]


def test_wakayama_policy_structure_keeps_26_fields_and_empty_measures():
    structure = load(ROOT / "data/catalog/wakayama_current_policy_structure.json")
    assert structure["id"] == "wakayama-current-policy-structure"
    assert structure["review_status"] == "reviewed"
    assert structure["source_id"] == "wakayama-fifth-long-term-plan"
    assert structure["counts"] == {"basic_goals": 26, "basic_plan_measures": 0}

    plan = structure["current_plan"]
    assert plan["title"] == "第5次和歌山市長期総合計画 基本計画（2017年度～2026年度）"
    assert plan["start_fiscal_year"] == 2017
    assert plan["end_fiscal_year"] == 2026
    assert plan["period_status"] == "transition_or_unresolved"
    assert plan["vision"] == "きらり 輝く元気和歌山市"
    assert len(plan["policy_fields"]) == 26
    assert plan["policy_fields"][0]["name_ja"] == (
        "分野別目標1 安定した雇用を生み出す産業が元気なまち：1-1 地域を支える既存産業の振興"
    )
    assert plan["policy_fields"][-1]["name_ja"] == (
        "分野別目標4 誰もが安心して住み続けられる持続可能なまち：4-10 地域コミュニティの充実"
    )
    assert all(field["measures"] == [] for field in plan["policy_fields"])
    principles = " ".join(plan["management_principles"])
    assert "実施計画" in principles
    assert "transition_or_unresolved" in principles


def test_wakayama_progress_review_keeps_annual_review_framework():
    progress = load(
        ROOT / "data/catalog/wakayama_current_progress_review_summary.json"
    )
    assert progress["id"] == "wakayama-current-progress-review-summary"
    assert progress["review_status"] == "reviewed_with_explicit_deferred_depth"
    assert progress["reviewed_at"] == "2026-11-16"

    framework = progress["current_implementation_plan"]
    assert "実施計画" in framework["title"]
    assert "実施計画（2024年度～2026年度）" in framework["period"]
    assert "点検・見直し" in framework["rolling_structure"]
    assert framework["current_period_item_actuals"]["status"] == (
        "not_promoted_in_v1"
    )

    assert progress["evaluation_evidence"]["status"] == "not_promoted_in_v1"
    linkage = progress["fiscal_linkage"]
    assert linkage["fiscal_year"] == 2024
    assert linkage["status"] == "not_assessable"
    assert "実施計画" in linkage["boundary"]
    assert "認第6号・2025年12月1日認定" in linkage["boundary"]


def test_wakayama_finance_sources_are_staged_only():
    finance = load(ROOT / "data/catalog/wakayama_city_finance_sources.json")
    assert finance["version"] == "0.1.0"
    assert finance["updated_at"] == "2026-11-19"
    assert finance["scope"] == "phase15-core-capital-review"

    by_id = {record["id"]: record for record in finance["records"]}
    assert set(by_id) == {
        "wakayama-city-home",
        "wakayama-budget-2026",
        "wakayama-budget-2026-naiji",
        "wakayama-settlement-2024",
        "wakayama-city-mic-settlement-card-fy2022",
        "wakayama-city-mic-settlement-card-fy2023",
        "wakayama-city-mic-settlement-card-fy2024",
        "wakayama-city-fiscal-situation-collection-fy2022",
        "wakayama-city-fiscal-situation-collection-fy2023",
        "wakayama-city-fiscal-situation-collection-fy2024",
    }
    for record in finance["records"]:
        assert record["municipality_key"] == "wakayama-city"
        assert record["source_kind"] == "document"
        assert record["availability"] == "published"
        assert record["review_status"] == "reviewed"
        assert record["confidence"] == "high"
        assert record["url"].startswith(("https://www.city.wakayama.wakayama.jp/", "https://www.soumu.go.jp/"))


def test_wakayama_completion_marks_every_gate_and_defers_depth():
    completion = load(COMPLETION)
    assert set(completion["quality_gate"].values()) == {True}
    assert len(completion["quality_gate"]) == 13

    deferred = {item["id"]: item for item in completion["deferred_depth"]}
    assert set(deferred) == {
        "current-plan-granular-kpi-and-project-linkage",
        "fiscal-vote-and-certification-verification",
        "plan-transition-version-depth",
        "policy-outcome-causal-and-cross-city-comparability",
    }
    assert all(
        item["status"] == "deferred_not_required_for_v1_completion"
        for item in deferred.values()
    )

    candidate = load(CANDIDATE)
    candidate_deferred = {item["id"]: item for item in candidate["deferred_depth"]}
    assert set(deferred) == set(candidate_deferred)
    for item_id, item in deferred.items():
        assert item["boundary"] == candidate_deferred[item_id]["boundary"]

    boundary = completion["completion_boundary"]
    assert "認第6号" in boundary
    assert "3,361,400千円" in boundary
    assert "transition_or_unresolved" in boundary
    assert "原案可決" not in boundary


def test_wakayama_review_records_delegation_not_owner_review():
    candidate = load(CANDIDATE)
    assert candidate["package_state"] == "prepared"
    assert candidate["publication"]["eligible"] is False
    assert candidate["human_review"]["status"] == "approved"
    assert candidate["human_review"]["reviewed_at"] == "2026-11-16"
    note = candidate["human_review"]["reviewer_note"]
    # The promotion rests on the owner's explicit 2026-11-15 delegation of
    # the review to Muse; the record must say so and must not present
    # the review as the owner's personal review of the primary sources.
    assert "委任" in note
    assert "レビューはあなたがやってください" in note
    assert "所有者本人が一次資料を直接レビューしたものではない" in note
    assert "原案可決" not in note

    serialized = json.dumps(load(COMPLETION), ensure_ascii=False)
    assert "委任" in serialized
    assert "所有者本人が一次資料を直接レビューしたものではない" in serialized
    assert "原案可決" not in serialized
