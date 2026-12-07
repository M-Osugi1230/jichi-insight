from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPLETION = ROOT / "data/catalog/oita_phase15_completion.json"
QUEUE = ROOT / "data/catalog/phase15_core_capital_review_queue.json"
REVIEWED = ROOT / "data/reviewed/oita-city"
CANDIDATE = ROOT / "data/candidates/oita-city/review_candidate.json"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_oita_review_package_is_the_sixty_fourth_completion():
    completion = load(COMPLETION)
    assert completion == {
        "id": "oita-phase15-completion",
        "phase": 15,
        "status": "reviewed_complete",
        "official_code": "442011",
        "name_ja": "大分市",
        "completed_at": "2026-11-17",
        "completion_depth": "declared_review_package_v1",
        "review_package": {
            "source_catalog_path": "data/catalog/oita_phase15_sources.json",
            "plan_review_path": "data/reviewed/oita-city/plan_review.json",
            "policy_structure_path": (
                "data/catalog/oita_current_policy_structure.json"
            ),
            "progress_review_path": (
                "data/catalog/oita_current_progress_review_summary.json"
            ),
            "fiscal_records_path": (
                "data/reviewed/oita-city/fiscal_records.json"
            ),
            "fiscal_evidence_path": (
                "data/reviewed/oita-city/evidence_packets.json"
            ),
            "counts": {
                "basic_goals": 3,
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
        row for row in queue["execution_queue"] if row["official_code"] == "442011"
    )
    assert entry["status"] == "reviewed_complete"
    assert entry["completion_path"] == "data/catalog/oita_phase15_completion.json"


def test_oita_municipality_and_sources_use_only_official_city_pages():
    municipality = load(REVIEWED / "municipality.json")
    assert municipality["id"] == "jp-local-442011"
    assert municipality["official_code"] == "442011"
    assert municipality["name_ja"] == "大分市"
    assert municipality["prefecture_name_ja"] == "大分県"
    assert municipality["municipality_type"] == "core_city"
    assert municipality["official_url"] == "https://www.city.oita.oita.jp/"
    assert municipality["fiscal_years"] == [2024, 2026]
    assert municipality["data_status"] == "reviewed"
    assert municipality["last_verified_at"] == "2026-11-17"
    assert municipality["sources"] == [
        "oita-city-home",
        "oita-budget-2026",
        "oita-settlement-2024",
    ]

    sources = load(ROOT / "data/catalog/oita_phase15_sources.json")["sources"]
    assert len(sources) == 4
    for source in sources:
        assert source["official_url"].startswith("https://www.city.oita.oita.jp/")
        assert "verification_status" not in source


def test_oita_sources_match_the_reviewed_package():
    catalog = load(ROOT / "data/catalog/oita_phase15_sources.json")
    assert catalog["id"] == "oita-phase15-sources"
    assert catalog["name_ja"] == "大分市"
    assert catalog["official_code"] == "442011"
    assert catalog["phase"] == 15
    assert catalog["reviewed_at"] == "2026-11-17"

    by_id = {source["id"]: source for source in catalog["sources"]}
    assert set(by_id) == {
        "oita-vision-2034",
        "oita-progress-2025",
        "oita-budget-2026",
        "oita-settlement-2024",
    }
    assert by_id["oita-vision-2034"]["evidence_role"] == "comprehensive_plan"
    assert by_id["oita-vision-2034"]["format"] == "html"
    assert by_id["oita-progress-2025"]["evidence_role"] == "annual_progress"
    assert by_id["oita-budget-2026"]["evidence_role"] == "budget"
    assert by_id["oita-settlement-2024"]["evidence_role"] == "settlement"


def test_oita_fiscal_records_match_budget_and_settlement_sources():
    records = load(REVIEWED / "fiscal_records.json")
    # Three Phase 15 records plus the FY2026 local-tax record
    # added at Oita stage 1 (Issue #1347).
    assert len(records) == 4
    for record in records:
        assert record["confidence"] == "high"
        assert record["review_status"] == "reviewed"
        assert record["value_status"] == "available"
        assert record["value"] is None

    budget = next(record for record in records if record["fiscal_year"] == 2026)
    assert budget["id"] == "jp-local-442011-fiscal-2026-total-expenditure"
    assert budget["amount_yen"] == 223_255_000_000
    assert budget["metric"] == "total_expenditure"
    assert budget["metric_label"] == "一般会計当初予算総額"
    assert budget["stage"] == "initial_budget"
    assert budget["sources"] == ["oita-budget-2026"]

    text = json.dumps(records, ensure_ascii=False)
    # Bill No. 1 （議第1号） was recorded as 可決 (approved) on
    # 2026-03-26 in the council's official voting-results table, and
    # that wording is kept verbatim; the result is never reworded as
    # an adoption of the original proposal. The amount was confirmed
    # directly in Article 1 of the initial budget book itself.
    assert "議第1号" in text
    assert "「可決」" in text
    assert "2026年3月26日" in text
    assert "223,255,000千円" in text
    assert "千円単位" in text
    assert "当初予算書" in text
    assert "原案可決" not in text
    assert "修正可決" not in text
    assert "修正議決" not in text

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
    assert revenue["amount_yen"] == 226_470_701_000
    assert expenditure["amount_yen"] == 220_402_983_000
    assert revenue["amount_yen"] - expenditure["amount_yen"] == 6_067_718_000
    assert revenue["stage"] == "settlement"
    assert expenditure["stage"] == "settlement"
    assert revenue["sources"] == ["oita-settlement-2024"]
    assert expenditure["sources"] == ["oita-settlement-2024"]
    # The FY2024 settlement was certified (bill No. 106 （議第106号）)
    # on 2025-09-25 at the Reiwa 7 3rd regular session, with the
    # result column reading 認定（多数）in the council's official
    # voting-results table, confirmed by a live-browser supplementary
    # investigation. The totals stay at the sen-yen precision printed
    # in the settlement summary explanation document, and
    # ordinary-account aggregate figures are not used as
    # general-account values.
    assert "議第106号" in text
    assert "2025年9月25日" in text
    assert "認定された" in text
    assert "認定（多数）" in text
    assert "実質収支は5,226,170千円" in text
    assert "普通会計ベース" in text
    assert "不認定" not in text


def test_oita_evidence_packets_confirm_fiscal_claims():
    packets = load(REVIEWED / "evidence_packets.json")
    # Three Phase 15 packets plus the FY2026 local-tax packet
    # added at Oita stage 1 (Issue #1347).
    assert len(packets) == 4
    amounts = set()
    for packet in packets:
        assert packet["review_status"] == "reviewed"
        assert packet["subject_type"] == "fiscal_record"
        for claim in packet["claims"]:
            assert claim["decision"] == "accepted"
            amounts.add(packet["subject_id"])
    assert amounts == {
        "jp-local-442011-fiscal-2026-total-expenditure",
        "jp-local-442011-fiscal-2026-local-tax",
        "jp-local-442011-fiscal-2024-total-revenue",
        "jp-local-442011-fiscal-2024-total-expenditure",
    }

    text = json.dumps(packets, ensure_ascii=False)
    assert "議第1号" in text
    assert "議第106号" in text
    assert "レビュー済みレコード" in text
    assert "人間による確認待ちステージング" not in text
    assert "原案可決" not in text
    assert "修正可決" not in text
    assert "修正議決" not in text
    assert "不認定" not in text


def test_oita_plan_review_accepts_plan_and_keeps_linkage_open():
    plan_review = load(REVIEWED / "plan_review.json")
    assert plan_review["id"] == "phase15-oita-plan-review"
    assert plan_review["review_status"] == "reviewed"
    assert plan_review["reviewed_at"] == "2026-11-17"
    assert plan_review["next_action"]
    assert plan_review["quality_boundary"]

    by_id = {record["id"]: record for record in plan_review["records"]}
    assert by_id["oita-current-plan-period"]["decision"] == "accepted"
    assert "未来へつなぐ おおいたビジョン2034" in by_id["oita-current-plan-period"][
        "statement"
    ]
    assert "2025年度〜2034年度の10年間" in by_id["oita-current-plan-period"][
        "statement"
    ]
    assert "verified_fixed_period" in by_id["oita-current-plan-period"][
        "statement"
    ]
    assert by_id["oita-current-policy-structure"]["decision"] == "accepted"
    assert "実感できるまち OITA" in by_id["oita-current-policy-structure"][
        "statement"
    ]
    assert "豊かな個性をはぐくみ、ともに成長できるまち" in by_id[
        "oita-current-policy-structure"
    ]["statement"]
    assert by_id["oita-progress-governance-framework"]["decision"] == "accepted"
    assert "行政評価" in by_id["oita-progress-governance-framework"]["statement"]
    assert "114指標" in by_id["oita-progress-governance-framework"]["statement"]
    assert by_id["oita-plan-transition"]["decision"] == "accepted"
    assert "おおいた創造ビジョン2024" in by_id["oita-plan-transition"]["statement"]
    assert "2016年度〜2024年度" in by_id["oita-plan-transition"]["statement"]
    linkage = by_id["oita-fy2024-settlement-linkage"]
    assert linkage["decision"] == "not_assessable"
    assert linkage["fiscal_year"] == 2024
    # FY2024 is the final fiscal year of the previous plan
    # 『おおいた創造ビジョン2024』 and falls outside the current plan
    # period; no official total-level mapping to the current plan's
    # policy structure exists, so the linkage stays not_assessable.
    assert "おおいた創造ビジョン2024" in linkage["statement"]
    assert "not_assessable" in linkage["statement"]


def test_oita_policy_structure_keeps_three_fields():
    structure = load(ROOT / "data/catalog/oita_current_policy_structure.json")
    assert structure["id"] == "oita-current-policy-structure"
    assert structure["review_status"] == "reviewed"
    assert structure["source_id"] == "oita-vision-2034"
    assert structure["counts"] == {"basic_goals": 3, "basic_plan_measures": 0}

    plan = structure["current_plan"]
    assert plan["title"].startswith("大分市総合計画「未来へつなぐ おおいたビジョン2034」")
    assert plan["start_fiscal_year"] == 2025
    assert plan["end_fiscal_year"] == 2034
    assert plan["period_status"] == "verified_fixed_period"
    assert plan["vision"] == "誰もが\"幸せ\"を実感できるまち OITA"
    fields = plan["policy_fields"]
    assert [field["name_ja"] for field in fields] == [
        "豊かな個性をはぐくみ、ともに成長できるまち",
        "共生する社会を実現し、安心して暮らせるまち",
        "新たな価値を創造し、未来に挑戦できるまち",
    ]
    measures = [measure for field in fields for measure in field["measures"]]
    assert measures == []
    principles = " ".join(plan["management_principles"])
    assert "第1次基本計画" in principles
    assert "行政評価" in principles
    assert "流用しない" in principles


def test_oita_progress_review_keeps_implementation_plan_framework():
    progress = load(
        ROOT / "data/catalog/oita_current_progress_review_summary.json"
    )
    assert progress["id"] == "oita-current-progress-review-summary"
    assert progress["review_status"] == "reviewed_with_explicit_deferred_depth"
    assert progress["reviewed_at"] == "2026-11-17"

    framework = progress["current_implementation_plan"]
    assert "114指標" in framework["title"]
    assert "2025年度〜2029年度" in framework["period"]
    assert "行政評価" in framework["rolling_structure"]
    assert framework["current_period_item_actuals"]["status"] == (
        "not_promoted_in_v1"
    )

    assert progress["evaluation_evidence"]["status"] == "not_promoted_in_v1"
    linkage = progress["fiscal_linkage"]
    assert linkage["fiscal_year"] == 2024
    assert linkage["status"] == "not_assessable"
    assert "議第106号" in linkage["boundary"]
    assert "not_assessable" in linkage["boundary"]


def test_oita_finance_sources_are_reviewed():
    finance = load(ROOT / "data/catalog/oita_city_finance_sources.json")
    assert finance["version"] == "0.1.0"
    assert finance["updated_at"] == "2026-11-19"
    assert finance["scope"] == "phase15-core-capital-review"

    by_id = {record["id"]: record for record in finance["records"]}
    assert set(by_id) == {
        "oita-city-home",
        "oita-budget-2026",
        "oita-settlement-2024",
        # Issue #691 fiscal-settlement expansion sources.
        "oita-city-mic-settlement-card-fy2022",
        "oita-city-mic-settlement-card-fy2023",
        "oita-city-mic-settlement-card-fy2024",
        "oita-city-fiscal-situation-collection-fy2022",
        "oita-city-fiscal-situation-collection-fy2023",
        "oita-city-fiscal-situation-collection-fy2024",
    }
    for record in finance["records"]:
        assert record["municipality_key"] == "oita-city"
        assert record["source_kind"] == "document"
        assert record["availability"] == "published"
        assert record["review_status"] == "reviewed"
        assert record["confidence"] == "high"
        assert record["url"].startswith(
            ("https://www.city.oita.oita.jp/", "https://www.soumu.go.jp/", "https://www.pref.oita.jp/")
        )


def test_oita_completion_marks_every_gate_and_defers_depth():
    completion = load(COMPLETION)
    assert set(completion["quality_gate"].values()) == {True}
    assert len(completion["quality_gate"]) == 13

    deferred = {item["id"]: item for item in completion["deferred_depth"]}
    assert set(deferred) == {
        "current-plan-granular-policy-and-indicator-linkage",
        "fiscal-detail-reconciliation",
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
    assert "議第1号" in boundary
    assert "議第106号" in boundary
    assert "「可決」" in boundary
    assert "5,226,170千円" in boundary
    assert "verified_fixed_period" in boundary
    assert "不認定" not in boundary
    assert "原案可決" not in boundary
    assert "修正可決" not in boundary


def test_oita_review_records_delegation_not_owner_review():
    candidate = load(CANDIDATE)
    assert candidate["package_state"] == "prepared"
    assert candidate["publication"]["eligible"] is False
    assert candidate["human_review"]["status"] == "approved"
    assert candidate["human_review"]["reviewed_at"] == "2026-11-17"
    note = candidate["human_review"]["reviewer_note"]
    # The promotion rests on the owner's explicit 2026-11-15 delegation of
    # the review to Muse; the record must say so and must not present
    # the review as the owner's personal review of the primary sources.
    assert "委任" in note
    assert "レビューはあなたがやってください" in note
    assert "所有者本人が一次資料を直接レビューしたものではない" in note
    assert "議第1号" in note
    assert "議第106号" in note

    serialized = json.dumps(load(COMPLETION), ensure_ascii=False)
    assert "委任" in serialized
    assert "所有者本人が一次資料を直接レビューしたものではない" in serialized
    assert "不認定" not in serialized
    assert "原案可決" not in serialized
    assert "修正可決" not in serialized
