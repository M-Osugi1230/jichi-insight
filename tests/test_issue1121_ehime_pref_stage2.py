"""Issue #1121: Ehime Prefecture stage-2 priority projects.

Registration unit: the 37 measures of the Ehime Prefecture
Comprehensive Plan "Mirai ni tsunagu Ehime Challenge Plan"
(愛媛県総合計画～未来につなぐ えひめチャレンジプラン～, successor to
the 6th Long-Term Plan and also the prefectural comprehensive
strategy, plan period FY2023-FY2026). The plan structure of three
fields carrying nine policies and 37 measures (5/4/5/4/2/4/4/6/3 per
policy) was confirmed against the plan's own Chapter 5, and the
registration unit was fixed as the measure in the stage-1 plan_review
because KGIs are set per measure and the annual KGI reports track
them per measure. KPIs are the measure KGIs published in the KGI
Report as of August 2026 (令和8年8月時点): 88 records, including the
reference indicators as published, the four key outcome indicators
of measure 25, and indicators re-listed under another unit. The
prefecture publishes per-KGI progress symbols (↗/↘/→/－) in the KGI
report, but no primary source states a one-to-one conversion rule to
this project's five-level assessment, so the symbols are transcribed
into the definitions only and every assessment is not_assessable. No
per-measure amounts or rating labels are published, so budget
amounts and official_evaluation stay null with the reason recorded.
A successor plan starting FY2027 is under preparation; this
registration covers the current plan only.
"""
from __future__ import annotations

import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data" / "reviewed" / "ehime-prefecture"
MID = "jp-local-380008"
PREFIX = "jp-local-380008-project-2025-"

EXPECTED_TITLES = [
    "愛媛ファンづくりと移住促進",
    "魅力ある地域の基盤づくりと地域への定着の推進",
    "若者が活躍できる環境の整備",
    "性別に関わりなく活躍できる雇用環境の整備",
    "結婚から妊娠、出産、子育てに至るまでの切れ目のない支援の充実",
    "生涯を通じた健康づくりの推進",
    "シニアが活躍できる社会の推進",
    "障がいのある人が活躍できる社会の推進",
    "スポーツや文化芸術などの充実",
    "子どもたちの可能性を伸ばす多様な教育の提供",
    "安全・安心な教育環境の整備・充実",
    "特別支援教育の充実",
    "全ての子どもたちの学びの保障",
    "教職員の資質・能力の向上と学校組織の活性化",
    "新技術の研究・開発の推進",
    "製造業・サービス産業の成長促進と新企業の誘致",
    "農林水産業の生産振興",
    "県産品の販売力強化",
    "インバウンド誘客による国外からの活力の取り込み",
    "本県ならではの魅力ある観光まちづくりの推進",
    "高齢者が安心して暮らせる社会の実現",
    "障がい者が安心して暮らせる社会の実現",
    "様々な困難を抱えている人を地域ぐるみで支える社会の実現",
    "児童虐待防止と社会的養育の充実",
    "暮らしを支える地域交通の維持と基盤整備",
    "公共施設の適正なマネジメント",
    "住民の暮らしを便利にするスマート行政の実現（DX）",
    "県民の暮らしを支える行財政改革",
    "大規模災害に備えたまちづくり",
    "医療体制の整備",
    "新興感染症への備え",
    "犯罪に強い安全な社会の確保",
    "交通安全対策の推進",
    "公衆衛生の向上と消費者の安全確保",
    "地球温暖化対策への取組み",
    "循環型社会の構築と良好な生活環境の保全",
    "自然との共生",
]

EXPECTED_KPI_COUNTS = {
    PREFIX + "ehime-fan-migration": 1,
    PREFIX + "community-attachment": 3,
    PREFIX + "youth-career-environment": 3,
    PREFIX + "gender-free-employment": 2,
    PREFIX + "seamless-childcare-support": 3,
    PREFIX + "lifelong-health": 2,
    PREFIX + "senior-participation": 2,
    PREFIX + "disability-participation": 2,
    PREFIX + "sports-culture-arts": 1,
    PREFIX + "diverse-education": 6,
    PREFIX + "safe-school-environment": 1,
    PREFIX + "special-needs-education": 1,
    PREFIX + "learning-guarantee": 2,
    PREFIX + "teacher-capacity": 3,
    PREFIX + "new-technology-rd": 1,
    PREFIX + "manufacturing-services-growth": 1,
    PREFIX + "agriculture-forestry-fisheries": 10,
    PREFIX + "prefectural-products-sales": 1,
    PREFIX + "inbound-tourism": 2,
    PREFIX + "tourism-town-development": 2,
    PREFIX + "elderly-secure-living": 2,
    PREFIX + "disability-secure-living": 2,
    PREFIX + "community-support-inclusion": 2,
    PREFIX + "child-abuse-prevention": 3,
    PREFIX + "regional-transport": 7,
    PREFIX + "public-facility-management": 2,
    PREFIX + "smart-administration-dx": 3,
    PREFIX + "administrative-reform": 1,
    PREFIX + "disaster-resilient-town": 1,
    PREFIX + "medical-care-system": 3,
    PREFIX + "emerging-infectious-diseases": 2,
    PREFIX + "crime-safe-society": 1,
    PREFIX + "traffic-safety": 1,
    PREFIX + "public-health-consumer-safety": 3,
    PREFIX + "climate-action": 1,
    PREFIX + "circular-society": 4,
    PREFIX + "nature-coexistence": 1,
}

# Reverse links added by stage 3 (Issue #1129): the governor's
# eight promises registered from the 2026 election bulletin,
# connected by theme (inferred, low confidence cap).
_TERM22 = "jp-local-380008-executive-2026-12-01"
EXPECTED_RELATED_PROMISES = {
    PREFIX + "ehime-fan-migration": [
        f"{_TERM22}-promise-002",
        f"{_TERM22}-promise-006",
    ],
    PREFIX + "seamless-childcare-support": [f"{_TERM22}-promise-002"],
    PREFIX + "new-technology-rd": [f"{_TERM22}-promise-003"],
    PREFIX + "manufacturing-services-growth": [f"{_TERM22}-promise-003"],
    PREFIX + "administrative-reform": [f"{_TERM22}-promise-005"],
    PREFIX + "elderly-secure-living": [f"{_TERM22}-promise-006"],
    PREFIX + "disability-secure-living": [f"{_TERM22}-promise-006"],
    PREFIX + "inbound-tourism": [f"{_TERM22}-promise-006"],
    PREFIX + "regional-transport": [f"{_TERM22}-promise-007"],
    PREFIX + "disaster-resilient-town": [
        f"{_TERM22}-promise-001",
        f"{_TERM22}-promise-007",
    ],
    PREFIX + "sports-culture-arts": [f"{_TERM22}-promise-008"],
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
    assert len(projects) == 37
    assert [p["official_title"] for p in projects] == EXPECTED_TITLES
    for project in projects:
        assert project["municipality_id"] == MID
        assert project["fiscal_year"] == 2025
        assert project["review_status"] == "reviewed"
        # Stage 3 (Issue #1129) linked the governor's promises;
        # the exact links are pinned in the stage-3 test, here the
        # reverse side only checks the linked projects by id.
        assert project["related_promise_ids"] == EXPECTED_RELATED_PROMISES.get(
            project["id"], []
        )
        # The parent policy is the plan's policy (政策).
        assert project["parent_policy"].startswith("政策")
        assert "「" in project["parent_policy"]
        # Chapter 5 of the plan names the responsible departments
        # for every measure.
        assert project["responsible_department"]
        # target_population is a required key; the plan publishes no
        # per-measure target population, so it stays null.
        assert "target_population" in project
        assert project["target_population"] is None
        assert len(project["kpis"]) == EXPECTED_KPI_COUNTS[project["id"]]
        for kpi in project["kpis"]:
            # The prefecture's progress symbols are not converted in
            # this registration.
            assert kpi["assessment"] == "not_assessable"


def test_selection_catalog_covers_population() -> None:
    catalog = _load(
        ROOT / "data" / "catalog" / "ehime_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1121
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 37
    assert catalog["population"]["fiscal_year"] == 2025
    numbers = [s["area_number"] for s in catalog["selections"]]
    assert numbers == list(range(1, 38))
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
        # The prefecture publishes per-KGI progress symbols but no
        # per-measure rating label, so no rating is registered.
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
    assert len(kpis) == 88
    projects = _load(BASE / "projects.json")
    assert {k["project_id"] for k in kpis} == {p["id"] for p in projects}
    # Embedded project KPIs mirror the detailed records one to one.
    detailed = {(k["project_id"], k["name"]) for k in kpis}
    embedded = {(p["id"], k["name"]) for p in projects for k in p["kpis"]}
    assert detailed == embedded
    for kpi in kpis:
        assert kpi["assessment"] == "not_assessable"
        # The non-conversion of the prefecture's progress symbols is
        # documented in every definition.
        assert "換算は行わない" in kpi["definition"]
        if kpi["baseline"]["value"] is None:
            # Only the three DX indicators of measure 27 publish a
            # dash instead of a baseline value.
            assert kpi["project_id"] == PREFIX + "smart-administration-dx"
            assert kpi["baseline"]["status"] == "not_published"
        else:
            assert kpi["baseline"]["status"] == "available"
        for actual in kpi["actuals"]:
            assert actual["status"] == "available"
            assert actual["value"] is not None
        if kpi["target"]["value"] is None:
            assert kpi["target"]["status"] == "not_applicable"


def test_spot_values_match_kgi_report() -> None:
    kpis = {k["id"]: k for k in _load(BASE / "project_kpis.json")}
    transfer = kpis[PREFIX + "ehime-fan-migration-kpi-transfer-in-migrants"]
    assert transfer["baseline"]["value"] == 16724
    assert transfer["baseline"]["period"] == "令和4年"
    assert transfer["actuals"][-1]["value"] == 14586
    assert transfer["actuals"][-1]["period"] == "令和7年"
    assert transfer["target"]["value"] == 19000
    assert transfer["target"]["period"] == "令和8年"
    # Measure 17 has ten KGIs; the last three were verified against
    # the report's continuation page because text extraction split
    # them across pages.
    timber = kpis[PREFIX + "agriculture-forestry-fisheries-kpi-timber-production"]
    assert timber["baseline"]["value"] == 563
    assert timber["actuals"][-1]["value"] == 544
    assert timber["target"]["value"] == 700
    assert timber["unit"] == "千㎥"
    marine = kpis[
        PREFIX + "agriculture-forestry-fisheries-kpi-marine-fishery-aquaculture-production"
    ]
    assert marine["baseline"]["value"] == 14.1
    assert marine["target"]["value"] == 15.0
    assert marine["unit"] == "万トン"
    # Measure 25's count KGI is computed from its four key outcome
    # indicators, which are registered as KPIs of the same measure.
    count = kpis[PREFIX + "regional-transport-kpi-outcome-indicator-achievements"]
    assert count["baseline"]["value"] == 0
    assert count["actuals"][-1]["value"] == 0
    assert count["target"]["value"] == 4
    expressway = kpis[PREFIX + "regional-transport-kpi-expressway-development-rate"]
    assert expressway["baseline"]["value"] == 81.1
    assert expressway["target"]["value"] == 83.6
    # The DX indicators publish a dash baseline and a qualitative
    # target ("improve every year until FY2026").
    dx = kpis[PREFIX + "smart-administration-dx-kpi-dx-citizen-benefit-rate"]
    assert dx["baseline"]["value"] is None
    assert dx["baseline"]["status"] == "not_published"
    assert dx["actuals"][-1]["value"] == 19.6
    assert dx["target"]["value"] is None
    assert dx["target"]["status"] == "not_applicable"
    # The food-poisoning indicator is a five-year average; its
    # target is the qualitative "national average".
    food = kpis[PREFIX + "public-health-consumer-safety-kpi-food-poisoning-patients-per-100k"]
    assert food["baseline"]["value"] == 19.3
    assert food["baseline"]["period"] == "平成27年から令和元年までの5年間平均"
    assert food["actuals"][-1]["value"] == 13.3
    assert food["target"]["value"] is None
    # The suicide rate is printed with a percent sign in the report
    # even though it is a per-100,000 rate; the unit follows the
    # published form.
    suicide = kpis[PREFIX + "community-support-inclusion-kpi-suicide-mortality-rate"]
    assert suicide["baseline"]["value"] == 16.7
    assert suicide["target"]["value"] == 12.8
    assert suicide["unit"] == "%"
    assert suicide["direction"] == "decrease"
    # The disaster death estimate uses an FY2013 baseline from the
    # prefecture's earthquake damage estimate.
    deaths = kpis[PREFIX + "disaster-resilient-town-kpi-disaster-estimated-deaths"]
    assert deaths["baseline"]["value"] == 16032
    assert deaths["baseline"]["period"] == "平成25年"
    assert deaths["actuals"][-1]["value"] == 12750
    assert deaths["target"]["value"] == 2439
    ghg = kpis[PREFIX + "climate-action-kpi-ghg-emissions-net"]
    assert ghg["baseline"]["value"] == 16644
    assert ghg["actuals"][-1]["value"] == 13994
    assert ghg["target"]["value"] == 14859
    assert ghg["direction"] == "decrease"
    # The births indicator is re-listed from policy 1's policy KGI.
    assert PREFIX + "seamless-childcare-support-kpi-births-relisted" in kpis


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
    catalog = _load(ROOT / "data" / "catalog" / "ehime_prefecture_project_sources.json")
    jsonschema.validate(catalog, _schema("source_catalog.schema.json"))
    ids = {r["id"] for r in catalog["records"]}
    assert len(ids) == 7
    assert {
        "ehime-pref-plan-page",
        "ehime-pref-plan-chapter5-structure",
        "ehime-pref-plan-chapter5-policies-1-3",
        "ehime-pref-plan-chapter5-policies-4-5",
        "ehime-pref-plan-chapter5-policies-6-9",
        "ehime-pref-kgi-report-2026",
        "ehime-pref-kgi-report-2025",
    } <= ids
    assert all(r["municipality_key"] == "ehime-prefecture" for r in catalog["records"])
    projects = _load(BASE / "projects.json")
    for project in projects:
        assert set(project["sources"]) <= ids
    kpis = _load(BASE / "project_kpis.json")
    for kpi in kpis:
        assert set(kpi["sources"]) <= ids
