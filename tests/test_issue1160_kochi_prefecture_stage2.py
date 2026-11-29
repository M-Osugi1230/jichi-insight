"""Issue #1160: Kochi Prefecture stage-2 priority projects.

Registration unit: the 18 items for which the FY2026 edition of
the Kochi Prefecture Genki na Mirai Sozo Senryaku (高知県元気な
未来創造戦略, the prefecture's population-decline master plan,
decided 2024-03-28, period FY2024-FY2027) publishes a KPI table
(baseline, current value, FY2027 target) in its overview （全体像）.
This fixes the stage-0 open question OQ-6: the three policies
alone are too coarse, and the edition is fixed to the FY2026
edition (decided 2026-03-31). Policy 2's two items share a single
KPI table, so they are registered as one combined unit. KPIs are
the 66 indicators printed in the items' KPI tables, including
indicators explicitly marked 【再掲】 (re-listed) and one
indicator printed in two items' tables, which are registered on
the re-listed side with a -relisted id. The prefecture publishes
narrative FY2025 results and issues per item but no per-indicator
achievement rating, so every assessment is not_assessable. No
per-item amounts, responsible departments, or rating labels are
published, so budget amounts, responsible_department, and
official_evaluation stay null with the reasons recorded. The
strategy-wide goal, the per-policy numerical targets, the
business-level targets in the measures columns, and the 4S
Project's narrative progress are not registered as project KPIs.
"""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "kochi-prefecture"
MID = "jp-local-390003"
PREFIX = "jp-local-390003-project-2025-"

EXPECTED_TITLES = [
    "若者の所得向上の推進",
    "女性活躍の環境づくりの推進",
    "多様な人材が定着・活躍しやすい労働環境の整備",
    "若年層の雇用の受け皿となる企業誘致",
    "起業や新事業展開の促進",
    "県内就職の促進",
    "移住の促進",
    "外国人材の活躍推進",
    "出会いの機会の創出・結婚支援の推進",
    "理想の出生数をかなえる施策の推進",
    "住民参加型の子育てしやすい地域づくり",
    "「共働き・共育て」の県民運動と意識改革の推進",
    "若者を増やす",
    "くらしを支える",
    "活力を生む",
    "しごとを生み出す",
    "情報通信インフラの整備",
    "デジタル人材の育成・確保",
]

EXPECTED_KPI_COUNTS = {
    PREFIX + "income-growth": 10,
    PREFIX + "women-empowerment": 7,
    PREFIX + "work-environment": 1,
    PREFIX + "business-attraction": 2,
    PREFIX + "startups-new-business": 2,
    PREFIX + "local-employment": 6,
    PREFIX + "migration-promotion": 3,
    PREFIX + "foreign-talent": 1,
    PREFIX + "marriage-support": 1,
    PREFIX + "birth-support": 3,
    PREFIX + "community-childcare": 1,
    PREFIX + "dual-income-parenting": 2,
    PREFIX + "chusankan-youth": 5,
    PREFIX + "chusankan-living": 6,
    PREFIX + "chusankan-vitality": 3,
    PREFIX + "chusankan-jobs": 8,
    PREFIX + "digital-infrastructure": 1,
    PREFIX + "digital-talent": 4,
}

TERM_ID = "jp-local-390003-executive-2023-12-07"
# Stage 3 (Issue #1168) linked the governor's bulletin promises;
# the exact links are pinned in the stage-3 test, here the
# reverse side only checks the linked projects by id.
EXPECTED_RELATED_PROMISES = {
    PREFIX + "income-growth": [TERM_ID + "-promise-002"],
    PREFIX + "startups-new-business": [TERM_ID + "-promise-002"],
    PREFIX + "women-empowerment": [TERM_ID + "-promise-003"],
    PREFIX + "chusankan-youth": [TERM_ID + "-promise-003"],
    PREFIX + "marriage-support": [TERM_ID + "-promise-003"],
    PREFIX + "birth-support": [TERM_ID + "-promise-003"],
    PREFIX + "community-childcare": [TERM_ID + "-promise-003"],
}


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _schema(name: str):
    return _load(ROOT / "schemas" / name)


def test_projects_validate_against_schema() -> None:
    projects = _load(BASE / "projects.json")
    schema = _schema("project.schema.json")
    for project in projects:
        jsonschema.validate(project, schema)
    assert len(projects) == 18
    assert [p["official_title"] for p in projects] == EXPECTED_TITLES
    for project in projects:
        assert project["municipality_id"] == MID
        assert project["fiscal_year"] == 2025
        assert project["review_status"] == "reviewed"
        # Stage 3 (Issue #1168) linked the governor's promises.
        assert project["related_promise_ids"] == EXPECTED_RELATED_PROMISES.get(
            project["id"], []
        )
        # The strategy publishes no per-item responsible department,
        # target population, or rating label.
        assert project["responsible_department"] is None
        assert project["target_population"] is None
        assert project["official_evaluation"] is None
        assert len(project["kpis"]) == EXPECTED_KPI_COUNTS[project["id"]]
        for kpi in project["kpis"]:
            assert kpi["assessment"] == "not_assessable"


def test_selection_catalog_covers_population() -> None:
    catalog = _load(
        ROOT / "data" / "catalog" / "kochi_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1160
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 18
    assert catalog["population"]["fiscal_year"] == 2025
    numbers = [s["area_number"] for s in catalog["selections"]]
    assert numbers == list(range(1, 19))
    titles = [s["official_title"] for s in catalog["selections"]]
    assert titles == EXPECTED_TITLES
    projects = _load(BASE / "projects.json")
    assert {s["project_id"] for s in catalog["selections"]} == {p["id"] for p in projects}
    assert {s["series_id"] for s in catalog["selections"]} == {
        p["series_id"] for p in projects
    }


def test_amounts_absent() -> None:
    projects = _load(BASE / "projects.json")
    for project in projects:
        assert len(project["budget_records"]) == 1
        record = project["budget_records"][0]
        assert record["kind"] == "initial_budget"
        assert record["fiscal_year"] == 2025
        assert record["amount_yen"] is None
        assert "公表していない" in record["note"]


def test_detailed_kpis() -> None:
    kpis = _load(BASE / "project_kpis.json")
    schema = _schema("kpi.schema.json")
    for kpi in kpis:
        jsonschema.validate(kpi, schema)
    assert len(kpis) == 66
    projects = _load(BASE / "projects.json")
    assert {k["project_id"] for k in kpis} == {p["id"] for p in projects}
    # Embedded project KPIs mirror the detailed records one to one.
    detailed = {(k["project_id"], k["name"]) for k in kpis}
    embedded = {(p["id"], k["name"]) for p in projects for k in p["kpis"]}
    assert detailed == embedded
    for kpi in kpis:
        assert kpi["assessment"] == "not_assessable"
        # The absence of a published per-indicator rating is
        # documented in every definition.
        assert "達成度評価は公表されていない" in kpi["definition"]
        if kpi["baseline"]["value"] is None:
            assert kpi["baseline"]["status"] == "not_published"
        else:
            assert kpi["baseline"]["status"] == "available"
        for actual in kpi["actuals"]:
            if actual["value"] is None:
                assert actual["status"] == "not_published"
            else:
                assert actual["status"] == "available"
        if kpi["target"]["value"] is None:
            # Only the young women's salary rank has a qualitative
            # target ("全国中位（25位以上）").
            assert kpi["id"] == PREFIX + "women-empowerment-kpi-young-women-salary-rank"
            assert kpi["target"]["status"] == "not_applicable"


def test_spot_values_match_strategy_overview() -> None:
    kpis = {k["id"]: k for k in _load(BASE / "project_kpis.json")}
    mfg = kpis[PREFIX + "income-growth-kpi-mfg-value-added-per-worker"]
    assert mfg["baseline"]["value"] == 834
    assert mfg["actuals"][-1]["value"] == 906
    assert mfg["target"]["value"] == 986
    assert mfg["unit"] == "万円"
    # The farm income target (390) is below the current value
    # (470) as printed; it is registered verbatim.
    farm = kpis[PREFIX + "income-growth-kpi-farm-income-per-entity"]
    assert farm["baseline"]["value"] == 320
    assert farm["actuals"][-1]["value"] == 470
    assert farm["target"]["value"] == 390
    # The salary-rank KPI is a national ranking; lower is better,
    # and its target is qualitative.
    rank = kpis[PREFIX + "women-empowerment-kpi-young-women-salary-rank"]
    assert rank["baseline"]["value"] == 37
    assert rank["actuals"][-1]["value"] == 30
    assert rank["target"]["value"] is None
    assert rank["direction"] == "decrease"
    # The forestry indicator's on-site/office components are
    # registered separately; no total is computed.
    onsite = kpis[PREFIX + "women-empowerment-kpi-forestry-new-female-onsite"]
    office = kpis[PREFIX + "women-empowerment-kpi-forestry-new-female-office"]
    assert (onsite["baseline"]["value"], onsite["target"]["value"]) == (2, 5)
    assert (office["baseline"]["value"], office["target"]["value"]) == (2, 5)
    # Dash-printed current values stay unpublished.
    startup = kpis[PREFIX + "startups-new-business-kpi-startup-plan-count"]
    assert startup["baseline"]["value"] == 116
    assert startup["actuals"][-1]["value"] is None
    assert startup["actuals"][-1]["status"] == "not_published"
    assert startup["target"]["value"] == 150
    # The job-change hub indicator prints dashes for both the
    # baseline and the current value, so it has no actuals.
    hub = kpis[PREFIX + "local-employment-kpi-job-change-hub-count"]
    assert hub["baseline"]["value"] is None
    assert hub["actuals"] == []
    assert hub["target"]["value"] == 100
    # The migrants KPI carries the home-prefecture share only in
    # its definition; the registered value is the migrant count,
    # and the target is the printed "3,000人以上" floor.
    migrants = kpis[PREFIX + "migration-promotion-kpi-migrants"]
    assert migrants["baseline"]["value"] == 1730
    assert migrants["actuals"][-1]["value"] == 2241
    assert migrants["target"]["value"] == 3000
    # Re-listed indicators keep the same values on both sides.
    relisted = kpis[PREFIX + "chusankan-youth-kpi-migrants-relisted"]
    assert relisted["baseline"]["value"] == migrants["baseline"]["value"]
    assert relisted["actuals"][-1]["value"] == migrants["actuals"][-1]["value"]
    childcare = kpis[PREFIX + "birth-support-kpi-childcare-society-rate"]
    childcare_re = kpis[PREFIX + "community-childcare-kpi-childcare-society-rate-relisted"]
    assert childcare["baseline"]["value"] == childcare_re["baseline"]["value"] == 26.5
    assert childcare["target"]["value"] == childcare_re["target"]["value"] == 50
    # The pregnancy satisfaction current value is provisional.
    satisfaction = kpis[PREFIX + "birth-support-kpi-pregnancy-satisfaction"]
    assert satisfaction["baseline"]["value"] == 84.7
    assert satisfaction["actuals"][-1]["value"] == 85.6
    assert "暫定値" in satisfaction["definition"]
    # The combined transport row is split into three indicators;
    # the coverage rate's current value is published as a count of
    # uncovered districts, not as a rate.
    coverage = kpis[PREFIX + "chusankan-living-kpi-transport-coverage-rate"]
    assert coverage["baseline"]["value"] is None
    assert coverage["actuals"][-1]["value"] is None
    assert coverage["target"]["value"] == 100
    plan_rate = kpis[PREFIX + "chusankan-living-kpi-transport-plan-rate"]
    assert plan_rate["baseline"]["value"] == 61.8
    assert plan_rate["actuals"][-1]["value"] == 67.6
    # The care job-offer ratio is a decrease-direction indicator.
    care = kpis[PREFIX + "chusankan-living-kpi-care-job-ratio"]
    assert care["direction"] == "decrease"
    assert care["actuals"][-1]["value"] == 2.38
    assert care["target"]["value"] == 2.12
    # The same-named startup indicator is printed with different
    # values in the Chusankan table; both are registered verbatim.
    startup_chu = kpis[PREFIX + "chusankan-jobs-kpi-startup-plan-count-chusankan"]
    assert startup_chu["baseline"]["value"] == 65
    assert startup_chu["target"]["value"] == 95
    # Cumulative location indicators keep their totals; the
    # office/IT sub-counts live in the definitions.
    location = kpis[PREFIX + "chusankan-jobs-kpi-business-location-count"]
    assert location["baseline"]["value"] == 27
    assert location["actuals"][-1]["value"] == 34
    assert location["target"]["value"] == 63
    # The digital college KPI mixes an annual baseline with
    # cumulative current/target values, as printed.
    college = kpis[PREFIX + "digital-talent-kpi-digital-college"]
    assert college["baseline"]["value"] == 91
    assert college["actuals"][-1]["value"] == 337
    assert college["target"]["value"] == 550


def test_evidence_packets_cover_projects() -> None:
    packets = _load(BASE / "project_evidence_packets.json")
    schema = _schema("evidence_packet.schema.json")
    for packet in packets:
        jsonschema.validate(packet, schema)
    projects = _load(BASE / "projects.json")
    assert {p["subject_id"] for p in packets} == {p["id"] for p in projects}
    for packet in packets:
        fields = {c["field"] for c in packet["claims"]}
        assert {
            "registration_unit",
            "official_title",
            "selection",
            "purpose",
            "responsible_department",
            "budget_records",
            "official_evaluation",
            "kpis",
            "review_basis",
        } <= fields
        assert all(c["decision"] == "accepted" for c in packet["claims"])
        # The review is delegated to Muse (2026-11-15), never recorded
        # as the owner's own review.
        basis = next(c for c in packet["claims"] if c["field"] == "review_basis")
        assert "所有者本人のレビューではない" in basis["statement"]
        assert packet["open_questions"]


def test_project_sources_catalog() -> None:
    catalog = _load(ROOT / "data" / "catalog" / "kochi_prefecture_project_sources.json")
    jsonschema.validate(catalog, _schema("source_catalog.schema.json"))
    ids = {r["id"] for r in catalog["records"]}
    assert len(ids) == 4
    assert {
        "kochi-pref-plan-page",
        "kochi-pref-plan-kpi-2026",
        "kochi-pref-strategy-2026-overview",
        "kochi-pref-strategy-2026-main",
    } <= ids
    assert all(r["municipality_key"] == "kochi-prefecture" for r in catalog["records"])
    projects = _load(BASE / "projects.json")
    for project in projects:
        assert set(project["sources"]) <= ids
    kpis = _load(BASE / "project_kpis.json")
    for kpi in kpis:
        assert set(kpi["sources"]) <= ids
