"""Issue #1119: Kagawa Prefecture stage-2 priority policies.

Registration unit: the 17 priority policies (重点政策) of the Kagawa
Prefectural Comprehensive Plan "人生100年時代のフロンティア県・香川"
realization plan (FY2021-FY2026), as structured in the plan's Basic
Concept volume (基本構想編, 3 basic policies carrying 17 priority
policies). KPIs are the plan indicators published in the FY2026
administrative evaluation (令和8年度行政評価結果, indicator list,
indicators 1-134), attached to a priority policy when the Basic
Concept volume prints the indicator's measure (施策), or its re-listed
measure (再掲施策), as a related measure of that policy: 157 records,
with multi-series indicators split per series. Indicator 135 (県人口,
no measure number) and the 9 indicators of measures 28/34/36/38/39/
69/70 are attached to no project because the plan publishes no mapping
for them. The prefecture's A-D ratings are progress-pace ratings
against the plan period, not achievement grades, and no official
conversion table is published, so every assessment stays
not_assessable and the published rating is transcribed in each KPI's
definition. No per-policy amounts, ratings or departments are
published, so budget amounts, official_evaluation and
responsible_department stay null with the reason recorded.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "kagawa-prefecture"
MID = "jp-local-370002"
PREFIX = "jp-local-370002-project-2025-"

EXPECTED_TITLES = [
    "「子育て県かがわ」をつくる",
    "教育の充実",
    "女性や高齢者、障害者が活躍する社会づくり",
    "安心できる医療・介護体制を構築",
    "災害や渇水に強い県土をつくる",
    "交通事故や犯罪のない安全安心な社会をつくる",
    "人口100万人計画",
    "産業拠点香川へ",
    "「四国の玄関口」として確かなインフラ整備を進める",
    "農林水産業の先進県へ",
    "県産品の販路拡大",
    "あらゆる世代・人材で香川の産業を支える",
    "グリーン社会の実現",
    "デジタル社会を形成する",
    "観光客2割UPを目指して",
    "まち全体の美化推進",
    "文化芸術、スポーツの振興による地域活性化",
]

EXPECTED_KPI_COUNTS = {
    PREFIX + "childrearing-prefecture": 8,
    PREFIX + "education-enhancement": 9,
    PREFIX + "diverse-participation": 17,
    PREFIX + "medical-care-system": 5,
    PREFIX + "disaster-resilient-land": 10,
    PREFIX + "safe-secure-society": 8,
    PREFIX + "population-one-million": 8,
    PREFIX + "industrial-hub": 10,
    PREFIX + "shikoku-gateway-infrastructure": 8,
    PREFIX + "agriculture-forestry-fisheries": 16,
    PREFIX + "local-products-sales": 4,
    PREFIX + "workforce-support": 11,
    PREFIX + "green-society": 12,
    PREFIX + "digital-society": 4,
    PREFIX + "tourism-growth": 6,
    PREFIX + "town-beautification": 7,
    PREFIX + "culture-sports-revitalization": 14,
}

# Indicators of measures with no priority-policy mapping, plus the
# measure-less indicator 135 (県人口), are attached to no project.
UNATTACHED_INDICATORS = {45, 46, 55, 57, 59, 60, 108, 109, 110, 135}


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _schema(name: str):
    return _load(ROOT / "schemas" / name)


def test_projects_validate_against_schema() -> None:
    projects = _load(BASE / "projects.json")
    schema = _schema("project.schema.json")
    for project in projects:
        jsonschema.validate(project, schema)
    assert len(projects) == 17
    assert [p["official_title"] for p in projects] == EXPECTED_TITLES
    for project in projects:
        assert project["municipality_id"] == MID
        assert project["fiscal_year"] == 2025
        assert project["review_status"] == "reviewed"
        # Stage 3 has not run for Kagawa (the 2026 gubernatorial
        # election bulletin was not found on the election commission's
        # current pages), so no promises are linked yet.
        assert project["related_promise_ids"] == []
        # The parent policy is one of the plan's three basic policies.
        assert "計画」" in project["parent_policy"]
        # The plan names no responsible department per priority policy.
        assert project["responsible_department"] is None
        # target_population is a required key; the plan publishes no
        # per-policy target population, so it stays null.
        assert "target_population" in project
        assert project["target_population"] is None
        assert len(project["kpis"]) == EXPECTED_KPI_COUNTS[project["id"]]
        for kpi in project["kpis"]:
            # The prefecture's progress-pace ratings are not converted.
            assert kpi["assessment"] == "not_assessable"


def test_selection_catalog_covers_population() -> None:
    catalog = _load(
        ROOT / "data" / "catalog" / "kagawa_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1119
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 17
    assert catalog["population"]["fiscal_year"] == 2025
    numbers = [s["area_number"] for s in catalog["selections"]]
    assert numbers == list(range(1, 18))
    titles = [s["official_title"] for s in catalog["selections"]]
    assert titles == EXPECTED_TITLES
    projects = _load(BASE / "projects.json")
    assert {s["project_id"] for s in catalog["selections"]} == {p["id"] for p in projects}
    assert {s["series_id"] for s in catalog["selections"]} == {
        p["series_id"] for p in projects
    }


def test_amounts_and_official_evaluation_absent() -> None:
    projects = _load(BASE / "projects.json")
    for project in projects:
        # The administrative evaluation rates measures and indicators,
        # never priority policies, so no rating is registered.
        assert project["official_evaluation"] is None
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
    assert len(kpis) == 157
    projects = _load(BASE / "projects.json")
    assert {k["project_id"] for k in kpis} == {p["id"] for p in projects}
    # Embedded project KPIs mirror the detailed records one to one.
    detailed = {(k["project_id"], k["name"]) for k in kpis}
    embedded = {(p["id"], k["name"]) for p in projects for k in p["kpis"]}
    assert detailed == embedded
    # The registered indicator numbers are exactly the plan's 135
    # indicators minus the ones with no published policy mapping.
    numbers = {
        int(m.group(1))
        for k in kpis
        for m in [re.search(r"indicator-(\d+)", k["id"])]
        if m
    }
    assert numbers == set(range(1, 136)) - UNATTACHED_INDICATORS
    assert not any(k["name"] == "県人口" for k in kpis)
    for kpi in kpis:
        assert kpi["assessment"] == "not_assessable"
        for actual in kpi["actuals"]:
            assert actual["status"] == "available"
            assert actual["value"] is not None
        # The non-conversion of the prefecture's progress-pace ratings
        # is documented in every definition.
        assert "換算は行わない" in kpi["definition"]
        if kpi["target"]["value"] is None:
            assert kpi["target"]["status"] == "not_applicable"


def test_spot_values_match_administrative_evaluation() -> None:
    kpis = {k["id"]: k for k in _load(BASE / "project_kpis.json")}
    # Indicator 35 (disaster-plan coverage) uses the baseline set at
    # the plan revision (FY2022).
    cover = kpis[PREFIX + "disaster-resilient-land-kpi-indicator-035"]
    assert cover["baseline"]["value"] == 37.4
    assert cover["baseline"]["period"] == "令和4年度"
    assert cover["actuals"][-1]["value"] == 48.7
    assert cover["target"]["value"] == 60.0
    # Indicator 119 (visitors from outside the prefecture).
    visitors = kpis[PREFIX + "tourism-growth-kpi-indicator-119"]
    assert visitors["baseline"]["value"] == 7770
    assert visitors["baseline"]["period"] == "令和4年"
    assert visitors["actuals"][-1]["value"] == 9734
    assert visitors["target"]["value"] == 10171
    # Indicator 70 (companies expanding overseas): the evaluation's
    # yearly series fixes the actual at 463 and the target at 455.
    overseas = kpis[PREFIX + "industrial-hub-kpi-indicator-070"]
    assert overseas["baseline"]["value"] == 404
    assert overseas["actuals"][-1]["value"] == 463
    assert overseas["target"]["value"] == 455
    # Indicator 2 is split into its two published series.
    start = kpis[PREFIX + "childrearing-prefecture-kpi-indicator-002-start-of-year"]
    assert start["baseline"]["value"] == 29
    assert start["baseline"]["period"] == "令和3年度当初"
    assert start["actuals"][-1]["value"] == 1
    assert start["actuals"][-1]["period"] == "令和8年度当初"
    assert start["target"]["value"] == 0
    mid = kpis[PREFIX + "childrearing-prefecture-kpi-indicator-002-mid-year"]
    assert mid["baseline"]["value"] == 220
    assert mid["actuals"][-1]["value"] == 119
    assert mid["target"]["value"] == 0
    # Indicator 17 is split into the five published cancer types.
    stomach = kpis[PREFIX + "diverse-participation-kpi-indicator-017-stomach"]
    assert stomach["baseline"]["value"] == 51.9
    assert stomach["baseline"]["period"] == "令和元年度"
    assert stomach["actuals"][-1]["value"] == 53.1
    assert stomach["target"]["value"] == 60
    # Indicator 24 has no published baseline (printed as "ー").
    kmix = kpis[PREFIX + "medical-care-system-kpi-indicator-024"]
    assert kmix["baseline"]["value"] is None
    assert kmix["baseline"]["status"] == "not_published"
    assert kmix["actuals"][-1]["value"] == 20052
    assert kmix["target"]["value"] == 21600
    # Indicator 89 is surveyed every two years: no FY2025 actual.
    awareness = kpis[PREFIX + "local-products-sales-kpi-indicator-089"]
    assert awareness["actuals"] == []
    assert awareness["baseline"]["value"] == 24.4
    assert awareness["target"]["value"] == 28.8
    # Indicators 132/133 are held every four years: no FY2025 actual.
    olympic = kpis[PREFIX + "culture-sports-revitalization-kpi-indicator-132"]
    assert olympic["actuals"] == []
    assert olympic["baseline"]["value"] == 2
    # Indicator 107's target is a reduction rate, not a count.
    dogs = kpis[PREFIX + "green-society-kpi-indicator-107-dogs"]
    assert dogs["target"]["value"] is None
    assert dogs["target"]["status"] == "not_applicable"
    assert dogs["baseline"]["value"] == 570
    assert dogs["actuals"][-1]["value"] == 383
    assert dogs["unit"] == "頭"
    # Indicator 134's target is published as "20位台".
    games = kpis[PREFIX + "culture-sports-revitalization-kpi-indicator-134"]
    assert games["target"]["value"] is None
    assert games["target"]["status"] == "not_applicable"
    assert games["direction"] == "decrease"
    # Re-listed indicators are registered under both policies:
    # indicator 7 (measure 3, re-listed to measure 60).
    assert PREFIX + "childrearing-prefecture-kpi-indicator-007" in kpis
    assert PREFIX + "workforce-support-kpi-indicator-007" in kpis
    # Indicator 14 (measure 7, re-listed to measure 60).
    assert PREFIX + "diverse-participation-kpi-indicator-014" in kpis
    assert PREFIX + "workforce-support-kpi-indicator-014" in kpis
    # Indicator 66 (measure 43, re-listed to measure 44, which itself
    # belongs to two priority policies).
    assert PREFIX + "industrial-hub-kpi-indicator-066" in kpis
    assert PREFIX + "workforce-support-kpi-indicator-066" in kpis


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
    catalog = _load(ROOT / "data" / "catalog" / "kagawa_prefecture_project_sources.json")
    jsonschema.validate(catalog, _schema("source_catalog.schema.json"))
    ids = {r["id"] for r in catalog["records"]}
    assert len(ids) == 5
    assert {
        "kagawa-pref-plan-page",
        "kagawa-pref-plan-basic-concept",
        "kagawa-pref-admin-evaluation-r8",
        "kagawa-pref-plan-indicator-revision",
        "kagawa-pref-plan-revision-overview",
    } <= ids
    assert all(r["municipality_key"] == "kagawa-prefecture" for r in catalog["records"])
    projects = _load(BASE / "projects.json")
    for project in projects:
        assert set(project["sources"]) <= ids
    kpis = _load(BASE / "project_kpis.json")
    for kpi in kpis:
        assert set(kpi["sources"]) <= ids
