"""Stage 2 (Issue #1318): Shimane Prefecture's plan goals/KPIs.

The Second Shimane Sousei Plan (adopted March 2025,
FY2025-FY2029) is registered by its eight basic goals, each
with the "main KPIs by measure" printed in the prefecture's
official KPI list (FY2026 revised edition) - 311 KPI
listings in total across the plan's 22 policies and 70
measures, which are recorded in full in each project's
purpose. Baselines are the printed FY2024 actuals and
targets the printed FY2029 targets. The prefecture
publishes no per-indicator progress grade, so every KPI
is not_assessable with no post-baseline actuals.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "shimane-prefecture"
MID = "jp-local-320005"
PREFIX = f"{MID}-project-2025-"
SRC_PAGE = "shimane-pref-plan-page"
SRC_BOOK = "shimane-pref-plan-book"
SRC_KPI = "shimane-pref-plan-kpi-list-r8"
SRC_EVAL = "shimane-pref-plan-evaluation-r8"
ALL_SOURCES = [SRC_PAGE, SRC_BOOK, SRC_KPI, SRC_EVAL]

# (slug, official title, policy area, KPI count) in plan order.
EXPECTED = [
    ("goal01-vital-industry", "活力ある産業をつくる", "industry", 47),
    ("goal02-marriage-childcare", "結婚・出産・子育ての希望をかなえる",
     "childcare", 10),
    ("goal03-region-preserve-grow", "地域を守り、のばす", "other", 52),
    ("goal04-people-creation", "島根を創る人をふやす", "other", 45),
    ("goal05-healthy-life", "健やかな暮らしを支える", "health", 38),
    ("goal06-rich-society", "心豊かな社会をつくる", "education", 60),
    ("goal07-life-infrastructure", "暮らしの基盤を支える",
     "infrastructure", 25),
    ("goal08-safety-security", "安全安心な暮らしを守る", "safety", 34),
]
TERM = f"{MID}-executive-2023-04-30"
# Governor's promise ids linked to each goal at stage 3.
EXPECTED_PROMISE_LINKS = [
    [f"{TERM}-promise-001", f"{TERM}-promise-002",
     f"{TERM}-promise-003", f"{TERM}-promise-018"],
    [f"{TERM}-promise-009", f"{TERM}-promise-010"],
    [f"{TERM}-promise-004", f"{TERM}-promise-006",
     f"{TERM}-promise-007", f"{TERM}-promise-008"],
    [f"{TERM}-promise-010", f"{TERM}-promise-012",
     f"{TERM}-promise-016"],
    [f"{TERM}-promise-013", f"{TERM}-promise-014",
     f"{TERM}-promise-015", f"{TERM}-promise-017"],
    [f"{TERM}-promise-011"],
    [f"{TERM}-promise-004"],
    [f"{TERM}-promise-005"],
]
PARENTS = [
    "第2期島根創生計画（2025年度〜2029年度）第1編「人口減少に打ち勝つための総合戦略」",
    "第2期島根創生計画（2025年度〜2029年度）第1編「人口減少に打ち勝つための総合戦略」",
    "第2期島根創生計画（2025年度〜2029年度）第1編「人口減少に打ち勝つための総合戦略」",
    "第2期島根創生計画（2025年度〜2029年度）第1編「人口減少に打ち勝つための総合戦略」",
    "第2期島根創生計画（2025年度〜2029年度）第2編「生活を支えるサービスの充実」",
    "第2期島根創生計画（2025年度〜2029年度）第2編「生活を支えるサービスの充実」",
    "第2期島根創生計画（2025年度〜2029年度）第3編「安全安心な県土づくり」",
    "第2期島根創生計画（2025年度〜2029年度）第3編「安全安心な県土づくり」",
]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def projects() -> list[dict]:
    return load_json(PKG / "projects.json")


def kpis() -> list[dict]:
    return load_json(PKG / "project_kpis.json")


def packets() -> list[dict]:
    return load_json(PKG / "project_evidence_packets.json")


def test_project_source_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "shimane_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == set(ALL_SOURCES)
    for record in records.values():
        assert record["municipality_key"] == "shimane-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"].endswith("shimanesousei/")
    assert records[SRC_BOOK]["url"].endswith("souseikeikaku2nd.pdf")
    assert records[SRC_KPI]["url"].endswith("KPI8.pdf")
    assert records[SRC_EVAL]["url"].endswith("202609_sesakuhyoka.pdf")
    assert "730c6bb7c343f2741c86cfc107dff30b7218784ccc777f778fd203f3f5b2c8a0" in (
        records[SRC_BOOK]["notes"]
    )
    assert "d11b619a673394f17bd7ee91aa7d19a8b86bda5b053b396e3e6ae32bd28ec15a" in (
        records[SRC_KPI]["notes"]
    )
    assert "c69b7a61c00ba6b0f8f689ab22d1361904c27a6d1b0757f7aa95bcf9bfa35886" in (
        records[SRC_EVAL]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "shimane_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1318
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "shimane-prefecture"
    assert catalog["population"]["project_count"] == 8
    assert catalog["population"]["fiscal_year"] == 2025
    assert "311指標" in catalog["population"]["description"]
    assert "全70件" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 8
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(selections):
        assert sel["policy_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_plan_review_covers_stage2() -> None:
    review = load_json(PKG / "plan_review.json")
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    assert "Stage 2 is complete" in review["next_action"]
    assert "Issue #1318" in review["next_action"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "施策70件" in structure["statement"]
    assert "311指標" in structure["statement"]
    # The stage-1 goal numbering was corrected to the plan
    # book's printed order at stage 2.
    assert "III 地域を守り、のばす" in structure["statement"]
    assert "IV 島根を創る人をふやす" in structure["statement"]
    assert "訂正した" in structure["review_note"]
    governance = next(
        r for r in review["records"]
        if r["evidence_role"] == "progress_governance"
    )
    assert "not_assessable" in governance["statement"]


def test_projects_register_all_8_goals() -> None:
    items = projects()
    assert len(items) == 8
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [
        t for _, t, *_ in EXPECTED
    ]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2025
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == PARENTS[i]
        assert p["series_id"] == (
            f"{MID}-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == ALL_SOURCES
        assert len(p["kpis"]) == EXPECTED[i][3]
        # Goal-level amounts are not published; the single
        # budget record documents the gap instead of inventing
        # a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2025
        assert "基本目標単位の予算額・決算額を公表していない" in record["note"]
        # No prefectural rating exists at goal level.
        assert p["official_evaluation"] is not None
        assert p["official_evaluation"]["direction"] is None
        assert p["official_evaluation"]["rating"] is None
        assert "not_assessable" in p["official_evaluation"]["note"]
        # Departments are not printed per goal or measure.
        assert p["responsible_department"] is None
        assert "登録単位は基本目標とし" in p["purpose"]
        # Promises were registered at stage 3 (Issue #1318):
        # the governor's 18 bulletin items link to the goals
        # bidirectionally in 20 pairs.
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS[i]


def test_kpis_register_all_311_listings() -> None:
    items = kpis()
    assert len(items) == 311
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 311
    # The prefecture publishes no per-indicator progress
    # grade: every KPI is not_assessable and carries no
    # post-baseline actuals.
    assert Counter(k["assessment"] for k in items) == Counter({
        "not_assessable": 311,
    })
    assert Counter(k["direction"] for k in items) == Counter({
        "increase": 258,
        "decrease": 40,
        "maintain": 13,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_KPI]
        assert k["actuals"] == []
        assert k["baseline"]["source_ids"] == [SRC_KPI]
        assert k["baseline"]["period"] == "令和6年度"
        assert k["target"]["source_ids"] == [SRC_KPI]
        assert k["target"]["period"] == "令和11年度"
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        assert "評価区分はnot_assessableとし" in k["definition"]
        # Baselines the list prints as a dash are explicit gaps.
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    assert sum(
        1 for k in items if k["baseline"]["status"] == "not_published"
    ) == 27
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][3] + 1)
        )


def test_project_kpi_summaries_match_kpi_records() -> None:
    by_id = {k["id"]: k for k in kpis()}
    for p in projects():
        for j, summary in enumerate(p["kpis"], start=1):
            record = by_id[f"{p['id']}-kpi-no{j:02d}"]
            assert summary["name"] == record["name"]
            assert summary["unit"] == record["unit"]
            assert summary["baseline"] == record["baseline"]["value"]
            assert summary["target"] == record["target"]["value"]
            assert summary["assessment"] == "not_assessable"
            assert summary["actual"] is None


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    first = by_id[PREFIX + "goal01-vital-industry-kpi-no01"]
    assert first["name"].startswith("水田園芸県重点推進６品目")
    assert first["baseline"]["value"] == 247.0
    assert first["target"]["value"] == 400.0
    assert first["unit"] == "ha"

    # A cumulative indicator starting in FY2025 prints no
    # FY2024 actual (a dash): the baseline stays unpublished.
    cumulative = by_id[PREFIX + "goal01-vital-industry-kpi-no35"]
    assert cumulative["baseline"]["status"] == "not_published"
    assert cumulative["baseline"]["value"] is None
    assert cumulative["target"]["value"] == 2000.0
    assert "累計値" in cumulative["definition"]

    # The export indicator's targets were revised upward in
    # the FY2026 edition; the pre-revision FY2029 target is
    # recorded in the definition.
    export = by_id[PREFIX + "goal01-vital-industry-kpi-no28"]
    assert export["baseline"]["value"] == 3623.3
    assert export["target"]["value"] == 3738.8
    assert "3,048.0" in export["definition"]
    assert "R8.2上方修正" in export["definition"]

    # The support-plan indicator is listed under three goals
    # with the same values; its FY2029 target was unchanged
    # by the revision (only the interim years moved).
    for goal in ("goal02-marriage-childcare",
                 "goal04-people-creation",
                 "goal05-healthy-life"):
        matches = [
            k for k in kpis()
            if k["project_id"] == PREFIX + goal
            and "サポートプランを作成している市町村数" in k["name"]
        ]
        assert len(matches) == 1
        assert matches[0]["baseline"]["value"] == 12.0
        assert matches[0]["target"]["value"] == 19.0
        assert "見直し前の令和11年度目標値" not in matches[0]["definition"]

    lakes = by_id[PREFIX + "goal03-region-preserve-grow-kpi-no17"]
    assert lakes["baseline"]["value"] == 349266.0
    assert lakes["target"]["value"] == 379000.0
    assert "359,000.0" in lakes["definition"]

    # The women's-promotion page prints an FY2023 actual
    # column as well; it is recorded in the definition while
    # the baseline stays the FY2024 actual (here a dash).
    women = by_id[PREFIX + "goal04-people-creation-kpi-no40"]
    assert women["baseline"]["status"] == "not_published"
    assert women["target"]["value"] == 35.0
    assert "令和5年度実績値22.7％" in women["definition"]
    assert "令和9年度－" in women["definition"]

    waste = by_id[PREFIX + "goal07-life-infrastructure-kpi-no22"]
    assert waste["name"].startswith("産業廃棄物の再生利用率")
    assert waste["baseline"]["value"] == 65.8
    assert waste["target"]["value"] == 66.3
    assert "63.0" in waste["definition"]


def test_evidence_packets_cover_all_goals() -> None:
    items = packets()
    assert len(items) == 8
    assert [p["subject_id"] for p in items] == [
        PREFIX + slug for slug, *_ in EXPECTED
    ]
    for packet in items:
        assert packet["subject_type"] == "project"
        assert packet["id"] == "evidence-" + packet["subject_id"]
        assert packet["review_status"] == "reviewed"
        assert packet["open_questions"]
        claim_types = {c["field"] for c in packet["claims"]}
        assert claim_types == {
            "registration_unit",
            "official_title",
            "selection",
            "purpose",
            "responsible_department",
            "budget_records",
            "official_evaluation",
            "kpis",
            "review_basis",
        }
