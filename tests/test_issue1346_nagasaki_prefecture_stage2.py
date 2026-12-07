"""Issue #1346 stage 2: Nagasaki Prefecture plan registration checks.

The 45 measures of the Nagasaki Prefecture Comprehensive Plan
"Minna no Mirai-zu 2030" (FY2026-FY2030) are registered as projects
in the plan's own structure (five pillars, twelve basic strategies),
with all 245 KPIs from the official KPI basis documents (67
measure-level outcome indicators and 178 project-group indicators),
cross-checked in full against the plan book's appendix indicator
list. FY2026 is the plan's first year, so no actuals or prefectural
progress grades exist yet.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data/catalog/nagasaki_prefecture_project_sources.json"
SELECTION = ROOT / "data/catalog/nagasaki_prefecture_priority_project_selection.json"
PACKAGE = ROOT / "data/reviewed/nagasaki-prefecture"
REGISTRY = ROOT / "apps/web/lib/projectRegistry.ts"

# (policy number, slug, plain title, KPI count) in plan order.
EXPECTED = [
    ("1-1-1", "kodomo-mannaka", "学校・家庭・地域が連携したこどもの育成", 6),
    ("1-1-2", "childcare-facility-safety", "保育・教育施設におけるこどもの安全確保", 9),
    ("1-1-3", "new-era-education", "地域資源を活用した教育の推進", 11),
    ("1-1-4", "attractive-school-education", "魅力ある学校教育の環境づくり", 7),
    ("1-2-1", "marriage-birth-childcare", "結婚・妊娠・出産・子育ての一貫支援", 10),
    ("1-2-2", "kodomo-time-workplace", "こども時間の拡大に向けた職場環境整備", 4),
    ("1-2-3", "children-family-support", "支援が必要なこども・家庭への対応", 11),
    ("2-1-1", "medical-nursing-services", "地域の医療・介護サービスの確保と充実", 5),
    ("2-1-2", "health-ikigai", "健康づくりと生きがいづくりの促進", 6),
    ("2-2-1", "kyosei-society", "地域共生社会の推進", 8),
    ("2-2-2", "gender-equal-society", "男女共同参画社会づくり", 3),
    ("2-2-3", "multicultural-society", "多文化共生社会の推進", 2),
    ("2-3-1", "safe-community", "犯罪・交通事故のない安全なまちづくり", 6),
    ("2-3-2", "food-safety-consumer", "食品の安全確保と消費生活の安定", 5),
    ("2-3-3", "carbon-neutral-society", "カーボンニュートラルな社会づくり", 4),
    ("2-3-4", "circular-society", "循環型社会づくり", 5),
    ("2-3-5", "water-air-biodiversity", "水・大気環境の確保と生物多様性の保全", 8),
    ("2-3-6", "animal-welfare", "動物愛護管理の推進", 3),
    ("3-1-1", "core-industries", "基幹産業の振興", 11),
    ("3-1-2", "sme-regional-industry", "中小・小規模事業者支援と地域産業の発展", 3),
    ("3-1-3", "business-attraction", "企業誘致の推進", 2),
    ("3-1-4", "startup-support", "スタートアップの創出と成長支援", 2),
    ("3-1-5", "company-human-resources", "企業の人材育成・確保", 8),
    ("3-1-6", "foreign-talent", "外国人材の受入れ・定着", 2),
    ("3-1-7", "prefectural-products", "県産品のブランド力向上と販路拡大", 4),
    ("3-2-1", "workable-workplace", "働きやすい職場環境づくり", 4),
    ("3-2-2", "women-workplace", "職業生活における女性活躍の推進", 4),
    ("3-3-1", "fisheries-growth", "持続的に成長する水産業づくり", 9),
    ("3-3-2", "agriculture-forestry-growth", "持続的に成長する農林業づくり", 7),
    ("3-3-3", "next-producers", "農林水産業の担い手の確保・育成", 6),
    ("4-1-1", "sustainable-tourism", "選ばれる持続可能な観光の推進", 4),
    ("4-1-2", "food-nigiwai", "長崎の食の賑わい創出", 2),
    ("4-1-3", "culture-sports-nigiwai", "文化・スポーツによる賑わいづくり", 8),
    ("4-1-4", "rural-nigiwai", "農山漁村の賑わいづくり", 3),
    ("4-1-5", "ui-turn", "UIターンの促進", 3),
    ("4-1-6", "digital-nomad", "デジタルノマド等の関係人口との交流促進", 3),
    ("4-2-1", "transport-network", "交通ネットワークの充実", 8),
    ("4-2-2", "shinkansen-full-standard", "九州新幹線西九州ルートの全線フル規格推進", 2),
    ("4-2-3", "international-peace", "国際交流と平和意識の醸成", 4),
    ("5-1-1", "resilient-land", "強靱な県土づくり", 8),
    ("5-1-2", "crisis-protection", "危機から命を守る体制づくり", 8),
    ("5-2-1", "vibrant-cities", "活力ある都市・地域づくり", 6),
    ("5-2-2", "islands-peninsulas", "離島・半島地域の維持・活性化", 4),
    ("5-2-3", "public-transport", "公共交通の維持・確保", 3),
    ("5-2-4", "digital-region", "デジタル技術による地域活性化と行政効率化", 4),
]

PILLAR_SOURCE = {
    "1": "nagasaki-pref-plan-p1-kodomo",
    "2": "nagasaki-pref-plan-p2-kurashi",
    "3": "nagasaki-pref-plan-p3-shigoto",
    "4": "nagasaki-pref-plan-p4-nigiwai",
    "5": "nagasaki-pref-plan-p5-machi",
}

PROJECT_IDS = [f"jp-local-420000-project-2026-{slug}" for _, slug, _, _ in EXPECTED]

# Stage 3 (Issue #1346) promise links, by project id.
_GOV_TERM = "jp-local-420000-executive-2026-03-02"
EXPECTED_PROMISE_LINKS = {
    "jp-local-420000-project-2026-shinkansen-full-standard": [
        f"{_GOV_TERM}-promise-002"
    ],
    "jp-local-420000-project-2026-marriage-birth-childcare": [
        f"{_GOV_TERM}-promise-003"
    ],
    "jp-local-420000-project-2026-kodomo-mannaka": [f"{_GOV_TERM}-promise-003"],
    "jp-local-420000-project-2026-kodomo-time-workplace": [
        f"{_GOV_TERM}-promise-004"
    ],
    "jp-local-420000-project-2026-workable-workplace": [f"{_GOV_TERM}-promise-004"],
    "jp-local-420000-project-2026-core-industries": [f"{_GOV_TERM}-promise-005"],
    "jp-local-420000-project-2026-business-attraction": [f"{_GOV_TERM}-promise-005"],
}


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_source_catalog_registers_the_plan_documents() -> None:
    catalog = _load(CATALOG)
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    assert catalog["review_status"] == "reviewed"
    records = {record["id"]: record for record in catalog["records"]}
    assert len(records) == 25
    expected_ids = {
        "nagasaki-pref-plan-page",
        "nagasaki-pref-plan-intro",
        "nagasaki-pref-plan-p1-kodomo",
        "nagasaki-pref-plan-p2-kurashi",
        "nagasaki-pref-plan-p3-shigoto",
        "nagasaki-pref-plan-p4-nigiwai",
        "nagasaki-pref-plan-p5-machi",
        "nagasaki-pref-plan-themes",
        "nagasaki-pref-plan-regions",
        "nagasaki-pref-plan-promotion",
        "nagasaki-pref-plan-appendix",
        "nagasaki-pref-kpi-page",
        "nagasaki-pref-kpi-basis-theme",
    } | {f"nagasaki-pref-kpi-basis-{a}-{b}" for a, bs in
         ((1, (1, 2)), (2, (1, 2, 3)), (3, (1, 2, 3)), (4, (1, 2)), (5, (1, 2))) for b in bs}
    assert set(records) == expected_ids
    for record in records.values():
        assert record["municipality_key"] == "nagasaki-prefecture"
        assert record["category"] == "comprehensive_plan"
        assert record["review_status"] == "reviewed"
        assert record["url"].startswith("https://www.pref.nagasaki.jp/")
    assert records["nagasaki-pref-plan-page"]["source_kind"] == "landing_page"
    assert records["nagasaki-pref-kpi-page"]["source_kind"] == "landing_page"
    # Split-volume and basis PDFs are pinned by content hash.
    for rid, record in records.items():
        if record["source_kind"] == "document":
            assert "SHA-256" in record["notes"], rid
    # The theme volume is catalogued but explicitly out of scope.
    assert "含めていない" in records["nagasaki-pref-kpi-basis-theme"]["notes"]


def test_selection_covers_all_45_measures() -> None:
    selection = _load(SELECTION)
    assert selection["issue"] == 1346
    assert selection["municipality_id"] == "jp-local-420000"
    assert selection["municipality_key"] == "nagasaki-prefecture"
    assert selection["population"]["project_count"] == 45
    assert selection["population"]["fiscal_year"] == 2026
    assert "245" in selection["population"]["description"]
    assert "29" in selection["population"]["description"]
    rows = selection["selections"]
    assert [row["project_id"] for row in rows] == PROJECT_IDS
    for row, (number, _slug, _plain, _n) in zip(rows, EXPECTED, strict=True):
        assert row["policy_number"] == number
        assert row["series_id"] == row["project_id"].replace(
            "project-2026", "project-series"
        )
        pillar, strategy, _measure = number.split("-")
        assert row["source_ids"] == [
            "nagasaki-pref-plan-page",
            PILLAR_SOURCE[pillar],
            f"nagasaki-pref-kpi-basis-{pillar}-{strategy}",
            "nagasaki-pref-plan-appendix",
        ]


def test_plan_review_records_stage_two_completion() -> None:
    review = _load(PACKAGE / "plan_review.json")
    assert review["id"] == "phase34-nagasaki-plan-review"
    assert review["review_status"] == "reviewed"
    assert "Stage 2 is complete" in review["next_action"]
    records = {r["evidence_role"]: r for r in review["records"]}
    # The stage-1 page count (148 pp. = the measures chapters only)
    # is corrected: the final book runs to 261 pages.
    assert "261頁" in records["policy_structure"]["statement"]
    assert "45施策" in records["policy_structure"]["statement"]
    assert "245" in records["implementation_layer"]["statement"]
    assert "29" in records["implementation_layer"]["statement"]
    assert "not_assessable" in records["progress_governance"]["statement"]
    assert "流用しない" in records["progress_governance"]["statement"]


def test_projects_register_all_45_measures() -> None:
    projects = _load(PACKAGE / "projects.json")
    assert [p["id"] for p in projects] == PROJECT_IDS
    for project, (number, _slug, plain, kpi_count) in zip(projects, EXPECTED, strict=True):
        assert project["municipality_id"] == "jp-local-420000"
        assert project["fiscal_year"] == 2026
        assert project["plain_title"] == plain
        assert project["review_status"] == "reviewed"
        assert project["confidence"] == "high"
        # Stage 3 (Issue #1346) linked four governor promises
        # bidirectionally to seven measures; the rest stay empty.
        assert project["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            project["id"], []
        )
        assert len(project["kpis"]) == kpi_count
        pillar, strategy, _measure = number.split("-")
        assert project["sources"] == [
            "nagasaki-pref-plan-page",
            PILLAR_SOURCE[pillar],
            f"nagasaki-pref-kpi-basis-{pillar}-{strategy}",
            "nagasaki-pref-plan-appendix",
        ]
        assert project["parent_policy"] == "長崎県総合計画みんなの未来図2030（2026年度〜2030年度）"
        assert "事業群（全" in project["purpose"]
        # No per-measure amounts are published; nothing is invented.
        (budget,) = project["budget_records"]
        assert budget["amount_yen"] is None
        assert budget["kind"] == "initial_budget"
        assert "公表していない" in budget["note"]
        # No measure-level overall rating is published.
        assert project["official_evaluation"]["rating"] is None
        assert project["official_evaluation"]["direction"] is None
        assert "公表していない" in project["official_evaluation"]["note"]
        # The responsible department is printed on the measure's
        # outcome-indicator sheet and is registered.
        assert project["responsible_department"]


def test_kpis_register_all_245_basis_indicators() -> None:
    schema = _load(ROOT / "schemas/kpi.schema.json")
    validator = jsonschema.Draft202012Validator(schema)
    kpis = _load(PACKAGE / "project_kpis.json")
    assert len(kpis) == 245
    assert len({k["id"] for k in kpis}) == 245
    counts = Counter(k["project_id"] for k in kpis)
    for project_id, (_number, _slug, _plain, kpi_count) in zip(
        PROJECT_IDS, EXPECTED, strict=True
    ):
        assert counts[project_id] == kpi_count
    # 67 measure-level outcome indicators and 178 project-group
    # indicators, as located in each KPI definition.
    assert sum(1 for k in kpis if "事業群" not in k["definition"]) == 67
    assert sum(1 for k in kpis if "事業群" in k["definition"]) == 178
    for kpi in kpis:
        assert list(validator.iter_errors(kpi)) == [], kpi["id"]
        assert kpi["review_status"] == "reviewed"
        assert kpi["confidence"] == "high"
        # FY2026 is the first year: no actuals, no grades yet.
        assert kpi["actuals"] == []
        assert kpi["assessment"] == "not_assessable"
        assert kpi["target"]["status"] == "available"
        assert len(kpi["sources"]) == 2
        assert kpi["sources"][1] == "nagasaki-pref-plan-appendix"
        assert "数値目標一覧" in kpi["definition"]
    # Target years are the printed ones: FY2030 for all but three
    # indicators (FY2029 x2, FY2028 x1) and one milestone whose
    # basis sheet prints no target year.
    assert Counter(k["target"]["period"] for k in kpis) == {
        "R12年度": 201,
        "R12年": 40,
        "R11年度": 2,
        "R10年度": 1,
        "印字なし": 1,
    }
    # 17 indicators publish no baseline (16 dashes, one deferred to
    # a sectoral plan); their values stay null, never zero-filled.
    unpublished = [k for k in kpis if k["baseline"]["status"] == "not_published"]
    assert len(unpublished) == 17
    assert all(k["baseline"]["value"] is None for k in unpublished)
    assert Counter(k["direction"] for k in kpis) == {
        "increase": 193,
        "maintain": 23,
        "decrease": 22,
        "not_applicable": 7,
    }


def test_kpi_spot_values_match_the_basis_documents() -> None:
    kpis = {k["id"]: k for k in _load(PACKAGE / "project_kpis.json")}
    kibo = kpis["jp-local-420000-project-2026-kodomo-mannaka-kpi-no01"]
    assert kibo["name"] == "今の自分が好きだと思うこどもの割合（自己肯定感の高さ）"
    assert kibo["baseline"]["value"] == "（小）78.9% （中）74.9% （高）71.5%"
    assert kibo["baseline"]["period"] == "R6年度"
    assert kibo["target"]["value"] == "（小・中・高） 上昇"
    assert kibo["target"]["period"] == "R12年度"

    gap = kpis["jp-local-420000-project-2026-marriage-birth-childcare-kpi-no03"]
    assert gap["name"] == "夫婦の予定こども数と理想こども数の差"
    assert gap["baseline"]["value"] == "0.39"
    assert gap["baseline"]["period"] == "R6年度"
    assert gap["target"]["value"] == "差の縮小"
    assert gap["target"]["period"] == "R12年度"
    assert gap["direction"] == "decrease"

    health = kpis["jp-local-420000-project-2026-health-ikigai-kpi-no01"]
    assert health["name"] == "健康寿命"
    assert health["baseline"]["value"] == (
        "平均寿命 男性81.13年 女性87.00年 健康寿命 男性72.24年 女性75.32年"
    )
    assert health["baseline"]["period"] == "R4年"
    # The printed target is qualitative: healthy life expectancy
    # must grow by more than life expectancy itself.
    assert health["target"]["value"] == "平均寿命の増加分を上回る健康寿命の増加"
    assert health["target"]["period"] == "R12年"
    assert health["unit"] == "年"
    assert health["direction"] == "increase"

    jiritsu = kpis["jp-local-420000-project-2026-health-ikigai-kpi-no02"]
    assert jiritsu["name"] == "平均自立期間"
    assert jiritsu["baseline"]["value"] == "男性79.9年 女性84.3年"
    assert jiritsu["target"]["value"] == "男性80.7年 女性85.1年"

    # The traffic-fatality baseline and target are deferred to the
    # sectoral traffic-safety plan; no number is invented.
    traffic = kpis["jp-local-420000-project-2026-safe-community-kpi-no02"]
    assert traffic["name"] == "年間の交通事故死者数"
    assert traffic["baseline"]["value"] is None
    assert traffic["baseline"]["status"] == "not_published"
    assert traffic["target"]["value"] == "「第12次長崎県交通安全計画（仮称）」における目標"
    assert traffic["direction"] == "not_applicable"

    # The Shinkansen milestone prints no target year.
    shinkansen = kpis["jp-local-420000-project-2026-shinkansen-full-standard-kpi-no01"]
    assert shinkansen["target"]["period"] == "印字なし"
    assert shinkansen["target"]["value"] == "全線フル規格の実現決定（早期）"

    cats = kpis["jp-local-420000-project-2026-animal-welfare-kpi-no01"]
    assert cats["name"] == "動物（犬・猫）の殺処分数"
    assert cats["baseline"]["value"] == 54
    assert cats["target"]["value"] == 0
    assert cats["target"]["period"] == "R11年度"
    assert cats["unit"] == "頭"

    foster = next(
        k for k in kpis.values()
        if k["project_id"].endswith("children-family-support")
        and "里親等への委託措置率" in k["name"]
    )
    assert foster["baseline"]["value"] == 19.4
    assert foster["target"]["value"] == 43.2
    assert foster["target"]["period"] == "R11年度"

    evacuation = next(
        k for k in kpis.values()
        if k["project_id"].endswith("crisis-protection") and "避難実施要領作成済市町数" in k["name"]
    )
    assert evacuation["target"]["value"] == 21
    assert evacuation["target"]["period"] == "R10年度"
    assert evacuation["unit"] == "市町"


def test_project_summaries_match_the_kpi_records() -> None:
    projects = _load(PACKAGE / "projects.json")
    kpis = {k["id"]: k for k in _load(PACKAGE / "project_kpis.json")}
    for project in projects:
        for index, summary in enumerate(project["kpis"], start=1):
            record = kpis[f"{project['id']}-kpi-no{index:02d}"]
            assert summary["name"] == record["name"]
            assert summary["unit"] == record["unit"]
            assert summary["baseline"] == record["baseline"]["value"]
            assert summary["target"] == record["target"]["value"]
            assert summary["actual"] is None
            assert summary["assessment"] == "not_assessable"


def test_evidence_packets_cover_every_project() -> None:
    packets = _load(PACKAGE / "project_evidence_packets.json")
    assert [p["subject_id"] for p in packets] == PROJECT_IDS
    counts = Counter(k["project_id"] for k in _load(PACKAGE / "project_kpis.json"))
    for packet in packets:
        assert packet["id"] == f"evidence-{packet['subject_id']}"
        assert packet["subject_type"] == "project"
        assert packet["review_status"] == "reviewed"
        claims = {c["field"]: c for c in packet["claims"]}
        assert claims["kpis"]["statement"].startswith(
            f"KPIは{counts[packet['subject_id']]}件"
        )
        assert "金額null" in claims["budget_records"]["statement"]
        assert "公表されていない" in claims["official_evaluation"]["statement"]
        # The unregistered theme-chapter indicators stay visible
        # as an open boundary on every packet.
        assert any("テーマ別" in q for q in packet["open_questions"])


def test_web_registry_wires_nagasaki() -> None:
    registry = REGISTRY.read_text(encoding="utf-8")
    assert '"nagasaki-prefecture"' in registry
    assert "normalizeNagasakiProjects" in registry
    assert "nagasaki_prefecture_project_sources.json" in registry
    assert "nagasaki_prefecture_priority_project_selection.json" in registry
    assert 'nagasakiPrefProjects' in registry
