"""Issue #1161: Kochi City stage-2 registration (latter basic plan measures).

The registration unit is the measure (施策) of the 2011 Kochi City
Comprehensive Plan, latter basic plan (FY2021-FY2030).  Of the 54
numbered measures, four (18, 45, 50, 51) are re-listings of other
measures under a second policy and are folded into their originals,
leaving 50 registered measures and 131 outcome-indicator KPIs.
"""
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MID = "jp-local-392014"
SOURCES_PATH = ROOT / "data/catalog/kochi_city_project_sources.json"
SELECTION_PATH = ROOT / "data/catalog/kochi_city_priority_project_selection.json"
PROJECTS_PATH = ROOT / "data/reviewed/kochi-city/projects.json"
KPIS_PATH = ROOT / "data/reviewed/kochi-city/project_kpis.json"
PACKETS_PATH = ROOT / "data/reviewed/kochi-city/project_evidence_packets.json"
REGISTRY_PATH = ROOT / "apps/web/lib/projectRegistry.ts"

EXPECTED_IDS = [
    "jp-local-392014-project-2021-nature-conservation",
    "jp-local-392014-project-2021-nature-engagement",
    "jp-local-392014-project-2021-pollution-prevention",
    "jp-local-392014-project-2021-regional-culture",
    "jp-local-392014-project-2021-recycling-society",
    "jp-local-392014-project-2021-waste-treatment",
    "jp-local-392014-project-2021-low-carbon-society",
    "jp-local-392014-project-2021-peace-human-rights",
    "jp-local-392014-project-2021-gender-equality",
    "jp-local-392014-project-2021-community-activation",
    "jp-local-392014-project-2021-community-disaster-resilience",
    "jp-local-392014-project-2021-community-welfare",
    "jp-local-392014-project-2021-npo-volunteer",
    "jp-local-392014-project-2021-ikigai-care-prevention",
    "jp-local-392014-project-2021-elderly-life-support",
    "jp-local-392014-project-2021-disability-support",
    "jp-local-392014-project-2021-disability-participation",
    "jp-local-392014-project-2021-livelihood-support",
    "jp-local-392014-project-2021-medical-crisis-system",
    "jp-local-392014-project-2021-hygiene-animal-welfare",
    "jp-local-392014-project-2021-lifelong-health",
    "jp-local-392014-project-2021-childcare-support",
    "jp-local-392014-project-2021-child-growth-support",
    "jp-local-392014-project-2021-school-education",
    "jp-local-392014-project-2021-education-environment",
    "jp-local-392014-project-2021-youth-development",
    "jp-local-392014-project-2021-high-school-education",
    "jp-local-392014-project-2021-lifelong-learning",
    "jp-local-392014-project-2021-lifelong-sports",
    "jp-local-392014-project-2021-arts-culture",
    "jp-local-392014-project-2021-cultural-heritage",
    "jp-local-392014-project-2021-agriculture",
    "jp-local-392014-project-2021-forestry-fisheries",
    "jp-local-392014-project-2021-local-industry",
    "jp-local-392014-project-2021-tourism",
    "jp-local-392014-project-2021-commerce",
    "jp-local-392014-project-2021-business-creation-investment",
    "jp-local-392014-project-2021-work-environment",
    "jp-local-392014-project-2021-balanced-urban-form",
    "jp-local-392014-project-2021-transport-system",
    "jp-local-392014-project-2021-urban-beauty-greenery",
    "jp-local-392014-project-2021-water-supply",
    "jp-local-392014-project-2021-life-protection-measures",
    "jp-local-392014-project-2021-fire-emergency-medical",
    "jp-local-392014-project-2021-disaster-recovery",
    "jp-local-392014-project-2021-recovery-system",
    "jp-local-392014-project-2021-exchange-collaboration",
    "jp-local-392014-project-2021-migration-settlement",
    "jp-local-392014-project-2021-administrative-reform-finance",
    "jp-local-392014-project-2021-public-facilities",
]
EXPECTED_TITLES = [
    "豊かな自然を育む緑と水辺の保全",
    "豊かな自然とのふれあい",
    "地球にやさしい環境汚染の防止",
    "地域文化の継承と発展",
    "循環型社会の形成の推進",
    "廃棄物の適正処理による環境負荷の低減",
    "低炭素社会の推進",
    "平和理念の普及と人権尊重の社会づくり",
    "男女が共に活躍できる社会づくり",
    "地域の絆を強める地域コミュニティの活性化",
    "地域防災力の向上（命をつなぐ対策の推進）",
    "地域住民の支え合いによる地域福祉の推進",
    "ＮＰＯ・ボランティア活動の推進",
    "生きがいづくりと介護予防の推進",
    "高齢者の地域生活支援",
    "障がいのある人への支援",
    "障がいのある人の社会参加の促進",
    "生活困窮者の自立支援",
    "地域医療体制と健康危機管理体制の確立",
    "衛生的な生活環境づくりと動物愛護の推進",
    "生涯を通じた心身の健康づくり支援",
    "子ども・子育て支援の充実",
    "心と体の健やかな成長への支援",
    "生きる力を育む学校教育の充実",
    "安全で安心な教育環境の整備",
    "青少年の健全な心と体の育成",
    "高等学校教育の充実",
    "学びが広がる生涯学習の推進",
    "ライフステージに応じた生涯スポーツの推進",
    "多様で魅力的な芸術・文化活動の推進",
    "先人から受け継いだ歴史文化・文化財保護の推進",
    "大地の恵みを活かした農業の振興",
    "山・川・海の恵みを活かした林業・漁業の振興",
    "地場企業の強みを活かした産業の振興",
    "観光魅力創造・まごころ観光の推進",
    "魅力あふれる商業の振興",
    "新たな事業の創出と企業誘致",
    "いきいきと働ける環境づくり",
    "地域特性を活かした、バランスの取れた都市の形成",
    "安全で円滑な交通体系の整備",
    "魅力あふれる都市美・水と緑の整備",
    "安全で安定した水道水の供給",
    "命を守る対策の推進",
    "消防・救急・医療体制の強化",
    "災害からの迅速な復旧",
    "復旧・復興体制の強化",
    "多様な交流・連携の推進",
    "新しい人の流れを生み出す移住・定住の促進",
    "市民から信頼される行政改革・財政の健全化",
    "持続可能な公共施設の提供",
]
EXPECTED_POLICIES = [
    "政策1", "政策1", "政策1", "政策2", "政策3", "政策3", "政策3",
    "政策4", "政策4", "政策5", "政策5", "政策5", "政策5",
    "政策6", "政策6", "政策6", "政策6", "政策6",
    "政策7", "政策7", "政策7",
    "政策8", "政策8", "政策8", "政策8", "政策8", "政策8",
    "政策9", "政策9", "政策9", "政策9",
    "政策10", "政策10", "政策10",
    "政策11", "政策11", "政策11", "政策11",
    "政策12", "政策12", "政策12", "政策12",
    "政策13", "政策13", "政策13", "政策13",
    "政策14", "政策14", "政策14", "政策14",
]
EXPECTED_PILLARS = [
    "共生の環", "共生の環", "共生の環", "共生の環", "共生の環", "共生の環",
    "共生の環", "共生の環", "共生の環", "共生の環", "共生の環", "共生の環",
    "共生の環",
    "安心の環", "安心の環", "安心の環", "安心の環", "安心の環", "安心の環",
    "安心の環", "安心の環",
    "育みの環", "育みの環", "育みの環", "育みの環", "育みの環", "育みの環",
    "育みの環", "育みの環", "育みの環", "育みの環",
    "地産の環", "地産の環", "地産の環", "地産の環", "地産の環", "地産の環",
    "地産の環",
    "まちの環", "まちの環", "まちの環", "まちの環", "まちの環", "まちの環",
    "まちの環", "まちの環",
    "自立の環", "自立の環", "自立の環", "自立の環",
]
EXPECTED_POLICY_AREAS = [
    "environment", "environment", "environment", "culture", "environment",
    "environment", "environment", "governance", "governance", "governance",
    "disaster_prevention", "welfare", "governance", "welfare", "welfare",
    "welfare", "welfare", "welfare", "health", "health", "health",
    "childcare", "childcare", "education", "education", "education",
    "education", "education", "sports", "culture", "culture", "agriculture",
    "agriculture", "industry", "tourism", "industry", "industry",
    "employment", "infrastructure", "transport", "infrastructure",
    "infrastructure", "disaster_prevention", "safety", "disaster_prevention",
    "disaster_prevention", "governance", "governance", "governance",
    "infrastructure",
]
EXPECTED_KPI_COUNTS = [
    3, 1, 4, 3, 2, 2, 3, 2, 3, 4, 3, 2, 3, 2, 3, 2, 2, 2, 2, 3, 2, 2, 3, 5,
    4, 2, 2, 2, 3, 2, 3, 4, 3, 2, 5, 2, 2, 2, 3, 2, 2, 2, 3, 3, 2, 3, 2, 3,
    3, 2,
]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validator(name: str) -> Draft202012Validator:
    schema = load(ROOT / "schemas" / name)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def test_kochi_city_project_sources_are_schema_valid() -> None:
    catalog = load(SOURCES_PATH)
    validator("source_catalog.schema.json").validate(catalog)
    ids = [record["id"] for record in catalog["records"]]
    assert len(ids) == len(set(ids)) == 4
    assert all(
        record["municipality_key"] == "kochi-city" for record in catalog["records"]
    )


def test_selection_rule_is_plan_listing_order() -> None:
    selection = load(SELECTION_PATH)
    assert selection["municipality_id"] == MID
    assert selection["issue"] == 1161
    assert selection["population"]["item_count"] == 50
    assert selection["population"]["unit"] == "measure"
    assert "金額の大小では選ばない" in selection["selection_rule"]
    selected = selection["selections"]
    assert [item["project_id"] for item in selected] == EXPECTED_IDS
    assert [item["official_title"] for item in selected] == EXPECTED_TITLES
    assert [item["policy"] for item in selected] == EXPECTED_POLICIES
    assert [item["pillar"] for item in selected] == EXPECTED_PILLARS
    # The plan prints no responsible department per measure.
    assert [item["department"] for item in selected] == [None] * 50


def test_registration_unit_is_the_measure() -> None:
    # Stage 1's plan_review fixed the promotion frame as the 54
    # measures under the fourteen policies; the four re-listed
    # measures (18, 45, 50, 51) carry identical content and are
    # folded into their originals instead of separate records.
    selection = load(SELECTION_PATH)
    description = selection["population"]["description"]
    assert "登録単位は施策とした" in description
    assert "再掲を除く50施策" in description
    assert "対応付けは行っていない" in description
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "registration_unit")
        assert "「施策」とした" in claim["statement"]
        assert "再掲を除く" in claim["statement"]


def test_selected_projects_match_records() -> None:
    projects = {record["id"]: record for record in load(PROJECTS_PATH)}
    selection = load(SELECTION_PATH)
    assert len(projects) == 50
    for item in selection["selections"]:
        record = projects[item["project_id"]]
        validator("project.schema.json").validate(record)
        assert record["series_id"] == item["series_id"]
        assert record["official_title"] == item["official_title"]
        assert record["parent_policy"].startswith(item["policy"] + " ")
        assert record["responsible_department"] is None
        assert record["municipality_id"] == MID
        assert record["fiscal_year"] == 2021
        assert record["review_status"] == "reviewed"
        # Promise links are stage 3; nothing is connected yet.
        assert record["related_promise_ids"] == []
        assert "target_population" in record
    areas = [projects[pid]["policy_area"] for pid in EXPECTED_IDS]
    assert areas == EXPECTED_POLICY_AREAS


def test_budget_amounts_are_unregistered_with_reasons() -> None:
    # The plan publishes no budget or settlement amount per measure
    # and the implementation plan is per project, so amounts stay
    # null and are never aggregated or zero-filled.
    for record in load(PROJECTS_PATH):
        assert len(record["budget_records"]) == 1
        budget = record["budget_records"][0]
        assert budget["kind"] == "initial_budget"
        assert budget["fiscal_year"] == 2021
        assert budget["amount_yen"] is None
        assert "未登録" in budget["note"]
        assert "0では補完しない" in budget["note"]


def test_official_evaluation_is_unpublished_and_documented() -> None:
    # The city manages progress through administrative-project
    # evaluation sharing the plan's outcome indicators, but no
    # per-measure rating or per-indicator actual is published on
    # the city's official pages at registration time.
    for record in load(PROJECTS_PATH):
        assert record["official_evaluation"] is None
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "official_evaluation")
        assert "公表されていない" in claim["statement"]
        assert "欠損明示" in claim["statement"]


def test_review_is_delegated_not_owner_review() -> None:
    # The review/promotion decision rests on the owner's 2026-11-15
    # delegation to Muse and must not be recorded as the owner's
    # own review.
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "review_provenance")
        assert "2026-11-15" in claim["statement"]
        assert "所有者本人のレビューとしては記録しない" in claim["statement"]


def test_kpis_follow_the_published_indicator_list() -> None:
    projects = load(PROJECTS_PATH)
    counts = [len(record["kpis"]) for record in projects]
    assert counts == EXPECTED_KPI_COUNTS
    assert sum(counts) == 131
    by_project = {
        record["id"]: {kpi["name"]: kpi for kpi in record["kpis"]}
        for record in projects
    }
    agriculture = by_project["jp-local-392014-project-2021-agriculture"]
    sales = agriculture["農産物の販売額"]
    assert (sales["baseline"], sales["target"], sales["actual"]) == (7903, 8040, None)
    assert sales["assessment"] == "not_assessable"
    assert sales["unit"] == "百万円"
    retention = agriculture["認定新規就農者の定着率"]
    # The baseline is printed as "（令和６年度に測定）" (to be measured
    # in FY2024); it stays unpublished (null), never zero-filled.
    assert (retention["baseline"], retention["target"]) == (None, 100)
    tourism = by_project["jp-local-392014-project-2021-tourism"]
    foreign = tourism["外国人延べ宿泊者数"]
    assert (foreign["baseline"], foreign["target"]) == (6.9, 29.0)
    assert foreign["unit"] == "万人泊"
    commerce = by_project["jp-local-392014-project-2021-commerce"]
    vacant = commerce["商店街の空き店舗率"]
    # The target is printed as "16.6％以下" and kept in printed form.
    assert (vacant["baseline"], vacant["target"]) == (17.5, "16.6％以下")
    health = by_project["jp-local-392014-project-2021-elderly-life-support"]
    lifespan = health["健康寿命（65歳の平均自立期間）"]
    # The printed sex-specific pair is kept as one printed string.
    assert lifespan["baseline"] == "男性：17.47年女性：20.97年"
    assert lifespan["target"] == "男性：18.77年女性：22.27年"
    # No indicator carries an actual or a grade.
    for record in projects:
        for kpi in record["kpis"]:
            assert kpi["actual"] is None
            assert kpi["assessment"] == "not_assessable"


def test_detailed_kpis_are_schema_valid_and_linked() -> None:
    kpis = load(KPIS_PATH)
    assert len(kpis) == 131
    project_ids = {record["id"] for record in load(PROJECTS_PATH)}
    for kpi in kpis:
        validator("kpi.schema.json").validate(kpi)
        assert kpi["project_id"] in project_ids
        assert kpi["id"].startswith(kpi["project_id"] + "-kpi-")
        assert kpi["assessment"] == "not_assessable"
        assert kpi["actuals"] == []
        assert "not_assessable とした" in kpi["definition"]
    periods = {kpi["target"]["period"] for kpi in kpis}
    assert periods == {"令和12年度"}
    trade = next(
        kpi for kpi in kpis if kpi["name"] == "販路拡大支援対象事業者の商談成約額"
    )
    assert trade["baseline"]["period"] == "令和元年度"
    assert trade["baseline"]["value"] == 102986
    assert trade["target"]["value"] == 200000
    investment = next(
        kpi for kpi in kpis if kpi["name"] == "市内企業の有形固定資産投資総額"
    )
    assert investment["baseline"]["value"] == 558205
    assert investment["target"]["value"] == 975833
    council = next(
        kpi for kpi in kpis if kpi["name"] == "地域内連携協議会※の認定地域数"
    )
    assert council["baseline"]["value"] == 27
    assert council["target"]["value"] == 41
    # Indicators whose target (or baseline) is printed only as a
    # footnote reference stay unpublished: the value is never
    # synthesized from the referenced plan.
    unpublished_targets = [
        kpi for kpi in kpis if kpi["target"]["status"] == "not_published"
    ]
    assert len(unpublished_targets) == 9
    for kpi in unpublished_targets:
        assert kpi["target"]["value"] is None
    unpublished_baselines = [
        kpi for kpi in kpis if kpi["baseline"]["status"] == "not_published"
    ]
    assert len(unpublished_baselines) == 3
    for kpi in unpublished_baselines:
        assert kpi["baseline"]["value"] is None


def test_evidence_packets_are_schema_valid() -> None:
    packets = load(PACKETS_PATH)
    assert len(packets) == 50
    project_ids = {record["id"] for record in load(PROJECTS_PATH)}
    for packet in packets:
        validator("evidence_packet.schema.json").validate(packet)
        assert packet["subject_type"] == "project"
        assert packet["subject_id"] in project_ids
        assert packet["id"] == f"evidence-{packet['subject_id']}"
        fields = {claim["field"] for claim in packet["claims"]}
        assert fields == {
            "registration_unit",
            "official_title",
            "parent_policy",
            "purpose",
            "responsible_department",
            "official_evaluation",
            "budget_records.initial_budget",
            "kpis",
            "review_provenance",
        }
        # The announced abolition of the current plan at the end of
        # FY2026 and the transition to the next plan stay recorded
        # as an open question, separate from the nominal period.
        joined = "".join(packet["open_questions"])
        assert "高知市未来ビジョン（仮称）" in joined
        assert "令和8年度末" in joined


def test_web_registry_wires_kochi_city() -> None:
    text = REGISTRY_PATH.read_text(encoding="utf-8")
    assert '"kochi-city"' in text
    assert "kochiCityProjects" in text
    assert "kochi_city_project_sources.json" in text
    assert "data/reviewed/kochi-city/projects.json" in text
