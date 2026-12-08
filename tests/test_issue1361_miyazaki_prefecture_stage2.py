"""Issue #1361 stage 2: Miyazaki Prefecture plan registration checks.

The five programmes of the Miyazaki Prefecture Comprehensive Plan
2023 action plan (FY2023-FY2026) are registered as projects — the
programme is the unit at which the Comprehensive Plan Council's
external evaluations (A-D) are published — with all 73 indicators
registered as KPIs. Names, baselines, guide values, targets,
actuals and the prefecture's internal evaluation categories were
cross-checked across the plan book's indicator list, the original
guide-value document and the FY2025 policy evaluation report
(council answer of 20 August 2026). The internal evaluation
distribution of the registered KPIs matches the prefecture's
published aggregate exactly.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data/catalog/miyazaki_prefecture_project_sources.json"
SELECTION = ROOT / "data/catalog/miyazaki_prefecture_priority_project_selection.json"
PACKAGE = ROOT / "data/reviewed/miyazaki-prefecture"
REGISTRY = ROOT / "apps/web/lib/projectRegistry.ts"

MID = "jp-local-450006"

# (programme slug, plain title, external evaluation, KPI count) in plan order.
EXPECTED = [
    ("programme-1", "コロナ禍・物価高騰等からの宮崎再生", "B", 11),
    ("programme-2", "希望ある未来への飛躍に向けた基盤づくり", "B", 13),
    ("programme-3", "「みやざき」の未来を創る人材の育成・活躍", "C", 18),
    ("programme-4", "社会減ゼロへの挑戦", "C", 16),
    ("programme-5", "力強い産業の創出・地域経済の活性化", "A", 15),
]

PROJECT_IDS = [f"{MID}-project-2023-{slug}" for slug, _, _, _ in EXPECTED]

SOURCE_IDS = {
    "src-miyazaki-prefecture-comprehensive-plan-top",
    "src-miyazaki-prefecture-action-plan-2023",
    "src-miyazaki-prefecture-action-plan-guide-2023",
    "src-miyazaki-prefecture-action-plan-evaluation-2026",
    "src-miyazaki-prefecture-evaluation-result-2026",
    "src-miyazaki-prefecture-long-term-vision-2026",
    "src-miyazaki-prefecture-council-2026-3rd",
}


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_source_catalog_registers_the_plan_documents() -> None:
    catalog = _load(CATALOG)
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    assert catalog["review_status"] == "reviewed"
    records = {record["id"]: record for record in catalog["records"]}
    assert set(records) == SOURCE_IDS
    for record in records.values():
        assert record["municipality_key"] == "miyazaki-prefecture"
        assert record["category"] == "comprehensive_plan"
        assert record["availability"] == "published"
        assert record["review_status"] == "reviewed"
    # The three core documents carry SHA-256 digests in their notes.
    for rid in (
        "src-miyazaki-prefecture-action-plan-2023",
        "src-miyazaki-prefecture-action-plan-guide-2023",
        "src-miyazaki-prefecture-action-plan-evaluation-2026",
        "src-miyazaki-prefecture-long-term-vision-2026",
    ):
        assert records[rid]["source_kind"] == "document"
        assert "SHA-256: " in records[rid]["notes"]


def test_selection_catalog_covers_all_five_programmes() -> None:
    selection = _load(SELECTION)
    assert selection["issue"] == 1361
    assert selection["municipality_id"] == MID
    assert selection["municipality_key"] == "miyazaki-prefecture"
    assert selection["population"]["project_count"] == 5
    assert selection["population"]["fiscal_year"] == 2023
    selections = selection["selections"]
    assert [s["project_id"] for s in selections] == PROJECT_IDS
    for entry, (slug, title, _, _) in zip(selections, EXPECTED, strict=True):
        assert entry["series_id"] == f"{MID}-project-series-{slug}"
        assert title in entry["official_title"]


def test_plan_review_records_stage2_completion() -> None:
    review = _load(PACKAGE / "plan_review.json")
    assert review["id"] == "phase35-miyazaki-plan-review"
    assert review["review_status"] == "reviewed"
    assert review["next_action"].startswith("Stage 2 registered the prefectural action plan")
    assert "73 indicators" in review["next_action"]


def test_projects_register_the_five_programmes() -> None:
    projects = _load(PACKAGE / "projects.json")
    assert [p["id"] for p in projects] == PROJECT_IDS
    schema = _load(ROOT / "schemas/project.schema.json")
    for index, (project, (slug, title, rating, kpi_count)) in enumerate(
        zip(projects, EXPECTED, strict=True)
    ):
        jsonschema.validate(project, schema)
        assert project["municipality_id"] == MID
        assert project["fiscal_year"] == 2023
        assert project["series_id"] == f"{MID}-project-series-{slug}"
        assert project["plain_title"] == f"{title}（プログラム{'ⅠⅡⅢⅣⅤ'[index]}）"
        assert len(project["kpis"]) == kpi_count
        # No programme-level budget is published; nothing is synthesised.
        assert project["budget_records"][0]["amount_yen"] is None
        evaluation = project["official_evaluation"]
        assert evaluation["rating"] == rating
        assert "宮崎県総合計画審議会" in evaluation["note"]


def test_kpis_register_all_73_indicators() -> None:
    kpis = _load(PACKAGE / "project_kpis.json")
    assert len(kpis) == 73
    schema = _load(ROOT / "schemas/kpi.schema.json")
    expected_ids = []
    for project_id, (_, _, _, count) in zip(PROJECT_IDS, EXPECTED, strict=True):
        start = len(expected_ids) + 1
        expected_ids += [
            f"{project_id}-kpi-no{n:02d}" for n in range(start, start + count)
        ]
    assert [k["id"] for k in kpis] == expected_ids
    for kpi in kpis:
        jsonschema.validate(kpi, schema)
        assert kpi["review_status"] == "reviewed"
        assert len(kpi["actuals"]) >= 2
        assert kpi["target"]["status"] == "available"
    # The internal evaluation distribution matches the prefecture's
    # published aggregate (achieved 24, on track 14, mostly on track
    # 11, somewhat insufficient 7, insufficient 17).
    assert Counter(k["assessment"] for k in kpis) == Counter(
        {"achieved": 24, "mostly_achieved": 14, "partially_achieved": 11,
         "not_achieved": 24}
    )


def test_kpi_spot_values_match_the_evaluation_framework() -> None:
    kpis = {k["id"]: k for k in _load(PACKAGE / "project_kpis.json")}
    p1 = f"{MID}-project-2023-programme-1"
    p5 = f"{MID}-project-2023-programme-5"
    satisfaction = kpis[f"{p1}-kpi-no01"]
    assert satisfaction["name"] == "医療満足度"
    assert satisfaction["baseline"]["value"] == "44.2%"
    assert satisfaction["target"]["value"] == "58.0%"
    assert satisfaction["assessment"] == "mostly_achieved"
    assert satisfaction["actuals"][-1]["value"] == "52.6%"
    # Prefectural GDP baseline follows the revised prefectural
    # accounts figure used by the evaluation framework.
    gdp = kpis[f"{p1}-kpi-no07"]
    assert gdp["baseline"]["value"] == "3兆7,421億円"
    assert gdp["assessment"] == "achieved"
    # The ferry pair is one framework item (No. 15).
    ferry = kpis[f"{MID}-project-2023-programme-2-kpi-no15"]
    assert "フェリー利用者数" in ferry["name"]
    assert "7.2万台" in ferry["target"]["value"]
    # The IT examination baseline is printed as "-" and stays null.
    exam = kpis[f"{p5}-kpi-no60"]
    assert exam["baseline"]["value"] is None
    assert exam["baseline"]["status"] == "not_published"
    exports = kpis[f"{p5}-kpi-no73"]
    assert exports["name"] == "農林水産物輸出額"
    assert exports["target"]["value"] == "179.1億円"


def test_project_kpi_summaries_match_kpi_records() -> None:
    projects = _load(PACKAGE / "projects.json")
    kpis = {k["id"]: k for k in _load(PACKAGE / "project_kpis.json")}
    serial = 0
    for project in projects:
        for summary in project["kpis"]:
            serial += 1
            record = kpis[f"{project['id']}-kpi-no{serial:02d}"]
            assert summary["name"] == record["name"]
            assert summary["baseline"] == record["baseline"]["value"]
            assert summary["target"] == record["target"]["value"]
            assert summary["assessment"] == record["assessment"]
            assert summary["unit"] == record["unit"]
            assert summary["actual"] == record["actuals"][-1]["value"]


def test_evidence_packets_document_the_registration_unit() -> None:
    packets = _load(PACKAGE / "project_evidence_packets.json")
    assert [p["subject_id"] for p in packets] == PROJECT_IDS
    for packet in packets:
        assert packet["id"] == f"evidence-{packet['subject_id']}"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {
            "registration_unit", "official_title", "selection", "purpose",
            "responsible_department", "budget_records", "kpis",
            "official_evaluation",
        } <= fields
        assert any("次期アクションプラン" in q for q in packet["open_questions"])
        assert any("分野別施策" in q for q in packet["open_questions"])


def test_registry_wiring() -> None:
    registry = REGISTRY.read_text(encoding="utf-8")
    import_line = (
        'import miyazakiPrefProjects from '
        '"../../../data/reviewed/miyazaki-prefecture/projects.json";'
    )
    assert import_line in registry
    assert '"miyazaki-prefecture": { name: "宮崎県"' in registry
    assert '"miyazaki-prefecture"' in registry
