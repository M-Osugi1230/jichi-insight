"""Issue #1266: Gifu Prefecture stage 2 (policies / KPIs).

The registration unit is the measure of the "Seiryu-no-Kuni
Gifu" Creation Strategy (FY2023-FY2027, adopted March 2023).
The plan's structure is three policy pillars, nine directions
and 41 measures, verified against the main volume's
policy-structure chapter. The current target version is the
policy volume as revised in March 2026, which kept that
structure: Governor Ezaki's two-focus framework (the FY2026
budget theme "a strong Gifu that opens the future") is the
FY2026 budget compilation framework shown in the budget
outline and the governor's assembly answers, not a
reorganisation of the strategy. A successor top-level plan,
the Gifu Prefecture Future Strategy, is being drafted in
FY2026 (final draft to the assembly in February 2027).

The policy volume prints 192 KPI entries, one of which is a
re-listing of the Ayu Park KPI under the agriculture
human-resources measure, leaving 191 unique KPIs; three
measures set no KPI. Actual values and progress rates are
connected from the FY2025 implementation-status report
(June 2026), which evaluates the pre-revision structure
(190 numbered KPIs): 13 of its KPIs were dropped by the
revision and are not registered, and the 14 KPIs newly set
or redefined by the revision carry no connected actuals.
Where the report's baselines or targets differ from the
revised policy volume, the volume is authoritative and the
difference is recorded in the KPI definition. The report
publishes progress rates but no letter grades, so every
assessment is not_assessable.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "gifu-prefecture"
MID = "jp-local-210005"
PREFIX = "jp-local-210005-project-2023-"
SRC_PORTAL = "gifu-pref-strategy-portal"
SRC_MAIN = "gifu-pref-strategy-main-volume"
SRC_POLICY = "gifu-pref-strategy-policy-volume-2026"
SRC_STATUS = "gifu-pref-strategy-fy2025-status-report"
SRC_BUDGET = "gifu-pref-budget-fy2026-overview"
SRC_FUTURE = "gifu-pref-future-strategy-status"

# Governor promises were registered at stage 3 (Issue #1266)
# and linked bidirectionally to 22 of the 41 measures (27
# pairs); the stage-3 test pins the promise side.
_TERM = "jp-local-210005-executive-2025-02-06"
EXPECTED_PROMISE_LINKS = {
    "furusato-education": [f"{_TERM}-promise-009"],
    "seamless-education": [f"{_TERM}-promise-009"],
    "school-social-education": [f"{_TERM}-promise-009"],
    "gender-equality-society": [
        f"{_TERM}-promise-001",
        f"{_TERM}-promise-002",
    ],
    "disability-inclusion-society": [f"{_TERM}-promise-003"],
    "all-ages-society": [f"{_TERM}-promise-001", f"{_TERM}-promise-003"],
    "medical-care-childcare-hr": [f"{_TERM}-promise-002"],
    "childrearing-community": [f"{_TERM}-promise-002"],
    "medical-care-services": [f"{_TERM}-promise-004"],
    "disaster-crisis-resilience": [
        f"{_TERM}-promise-004",
        f"{_TERM}-promise-008",
    ],
    "community-support-hr": [f"{_TERM}-promise-003"],
    "living-infrastructure": [f"{_TERM}-promise-004"],
    "seiryu-culture-arts": [f"{_TERM}-promise-010"],
    "decarbonized-society": [f"{_TERM}-promise-006"],
    "environment-preservation": [f"{_TERM}-promise-005"],
    "sports-prefecture": [f"{_TERM}-promise-010"],
    "seiryu-brand": [f"{_TERM}-promise-007"],
    "industry-hr": [f"{_TERM}-promise-001"],
    "industry-vitality": [f"{_TERM}-promise-007", f"{_TERM}-promise-008"],
    "sustainable-tourism": [f"{_TERM}-promise-007"],
    "future-agriculture-rural": [
        f"{_TERM}-promise-005",
        f"{_TERM}-promise-008",
    ],
    "future-forest": [f"{_TERM}-promise-006"],
}

# (id suffix, official title, policy area, parent policy, KPI count)
EXPECTED = [
    (
        "furusato-education",
        "地域や企業等と連携したふるさと教育の展開",
        "education",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「未来を支える人」",
        2,
    ),
    (
        "industry-education",
        "地域の声を反映した産業教育の展開",
        "education",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「未来を支える人」",
        6,
    ),
    (
        "seamless-education",
        "幼児期から高等教育まで切れ目のない教育の展開",
        "education",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「未来を支える人」",
        3,
    ),
    (
        "school-social-education",
        "学校教育と社会教育との連携",
        "education",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「未来を支える人」",
        0,
    ),
    (
        "digital-education",
        "デジタル社会に対応した教育の展開",
        "education",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「未来を創る人」",
        4,
    ),
    (
        "sdgs-education",
        "ＳＤＧｓを推進する教育の展開",
        "education",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「未来を創る人」",
        2,
    ),
    (
        "global-education",
        "グローバル社会に対応した教育の展開",
        "education",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「未来を創る人」",
        3,
    ),
    (
        "gender-equality-society",
        "性差に関わらず活躍できる社会の確立",
        "welfare",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「誰もがともに活躍できる共創社会」",
        3,
    ),
    (
        "disability-inclusion-society",
        "障がいのある人もない人も共に活躍できる社会の確立",
        "welfare",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「誰もがともに活躍できる共創社会」",
        8,
    ),
    (
        "foreign-residents-society",
        "外国籍の方も活躍できる社会の確立",
        "welfare",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「誰もがともに活躍できる共創社会」",
        5,
    ),
    (
        "all-ages-society",
        "若者から高齢者まで年齢に関わらず活躍できる社会の確立",
        "welfare",
        "第1の柱「「清流の国ぎふ」を支える人づくり」・方向「誰もがともに活躍できる共創社会」",
        2,
    ),
    (
        "infectious-disease-resilience",
        "感染症に強い地域づくり",
        "health",
        "第2の柱「健やかで安らかな地域づくり」・方向「健やかに暮らせる地域」",
        0,
    ),
    (
        "medical-care-childcare-hr",
        "医療・介護・子育てを支える人材の育成・確保",
        "health",
        "第2の柱「健やかで安らかな地域づくり」・方向「健やかに暮らせる地域」",
        10,
    ),
    (
        "childrearing-community",
        "子どもを産み育てやすい地域づくり",
        "childcare",
        "第2の柱「健やかで安らかな地域づくり」・方向「健やかに暮らせる地域」",
        12,
    ),
    (
        "medical-care-services",
        "医療・介護サービスの充実",
        "health",
        "第2の柱「健やかで安らかな地域づくり」・方向「健やかに暮らせる地域」",
        8,
    ),
    (
        "health-promotion-all-ages",
        "全世代の生きがい・健康づくり",
        "health",
        "第2の柱「健やかで安らかな地域づくり」・方向「健やかに暮らせる地域」",
        4,
    ),
    (
        "poverty-escape-support",
        "貧困からの脱却支援",
        "welfare",
        "第2の柱「健やかで安らかな地域づくり」・方向「安らかに暮らせる地域」",
        3,
    ),
    (
        "abuse-dv-prevention",
        "虐待・家庭内暴力の防止と被害者の支援",
        "welfare",
        "第2の柱「健やかで安らかな地域づくり」・方向「安らかに暮らせる地域」",
        2,
    ),
    (
        "loneliness-isolation-measures",
        "孤独・孤立対策の推進",
        "welfare",
        "第2の柱「健やかで安らかな地域づくり」・方向「安らかに暮らせる地域」",
        5,
    ),
    (
        "employment-business-continuity",
        "雇用・企業活動の維持再生",
        "employment",
        "第2の柱「健やかで安らかな地域づくり」・方向「安らかに暮らせる地域」",
        2,
    ),
    (
        "crime-traffic-prevention",
        "犯罪・交通事故防止の推進",
        "safety",
        "第2の柱「健やかで安らかな地域づくり」・方向「安らかに暮らせる地域」",
        4,
    ),
    (
        "disaster-crisis-resilience",
        "災害と危機事案に強い岐阜県づくり",
        "disaster_prevention",
        "第2の柱「健やかで安らかな地域づくり」・方向「安らかに暮らせる地域」",
        12,
    ),
    (
        "community-support-hr",
        "地域を支援する人材の育成・確保",
        "welfare",
        "第2の柱「健やかで安らかな地域づくり」・方向「誰もが暮らしやすい地域」",
        2,
    ),
    (
        "regional-dispersion-environment",
        "新次元の地方分散に向けた環境整備",
        "other",
        "第2の柱「健やかで安らかな地域づくり」・方向「誰もが暮らしやすい地域」",
        4,
    ),
    (
        "public-transport-living-services",
        "地域公共交通体系など生活サービスの再編・効率化",
        "transport",
        "第2の柱「健やかで安らかな地域づくり」・方向「誰もが暮らしやすい地域」",
        4,
    ),
    (
        "digital-government",
        "行政のデジタル化の推進",
        "digital",
        "第2の柱「健やかで安らかな地域づくり」・方向「誰もが暮らしやすい地域」",
        8,
    ),
    (
        "admin-service-coordination",
        "行政サービスの連携・横断的な実施",
        "governance",
        "第2の柱「健やかで安らかな地域づくり」・方向「誰もが暮らしやすい地域」",
        0,
    ),
    (
        "living-infrastructure",
        "生活を支えるインフラの整備",
        "infrastructure",
        "第2の柱「健やかで安らかな地域づくり」・方向「誰もが暮らしやすい地域」",
        2,
    ),
    (
        "seiryu-culture-arts",
        "「清流の国ぎふ」の文化・芸術の創造・伝承・発信",
        "culture",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「地域の魅力・清流文化の創造・伝承・発信」",
        3,
    ),
    (
        "decarbonized-society",
        "「脱炭素社会ぎふ」の実現",
        "environment",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「地域の魅力・清流文化の創造・伝承・発信」",
        4,
    ),
    (
        "environment-preservation",
        "美しく豊かな環境の保全・継承",
        "environment",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「地域の魅力・清流文化の創造・伝承・発信」",
        4,
    ),
    (
        "sports-prefecture",
        "「スポーツ立県・ぎふ」の推進",
        "sports",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「地域の魅力・清流文化の創造・伝承・発信」",
        4,
    ),
    (
        "seiryu-brand",
        "「『清流の国ぎふ』ブランド」づくり",
        "industry",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「地域の魅力・清流文化の創造・伝承・発信」",
        9,
    ),
    (
        "industry-hr",
        "産業を支える人材の育成・確保",
        "employment",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「次世代を見据えた産業の振興」",
        5,
    ),
    (
        "industry-dx",
        "ＤＸによる産業活性化",
        "industry",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「次世代を見据えた産業の振興」",
        3,
    ),
    (
        "industry-vitality",
        "県内産業の活力の強化と新事業展開の推進",
        "industry",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「次世代を見据えた産業の振興」",
        11,
    ),
    (
        "sustainable-tourism",
        "世界に選ばれる持続可能な観光地域づくり",
        "tourism",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「次世代を見据えた産業の振興」",
        4,
    ),
    (
        "wide-area-network-infrastructure",
        "産業を支える広域ネットワーク・インフラの整備",
        "transport",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「次世代を見据えた産業の振興」",
        1,
    ),
    (
        "agriculture-forestry-fisheries-hr",
        "農林畜水産業を支える人材の育成・確保",
        "agriculture",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「農林畜水産業の活性化」",
        2,
    ),
    (
        "future-agriculture-rural",
        "「未来を支える農業・農村づくり」の推進",
        "agriculture",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「農林畜水産業の活性化」",
        14,
    ),
    (
        "future-forest",
        "「未来を支える森林づくり」の推進",
        "agriculture",
        "第3の柱「地域にあふれる魅力と活力づくり」・方向「農林畜水産業の活性化」",
        7,
    ),]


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
        ROOT / "data" / "catalog" / "gifu_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {
        SRC_PORTAL,
        SRC_MAIN,
        SRC_POLICY,
        SRC_STATUS,
        SRC_BUDGET,
        SRC_FUTURE,
    }
    for record in records.values():
        assert record["municipality_key"] == "gifu-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PORTAL]["url"].endswith("page/174830.html")
    assert records[SRC_MAIN]["url"].endswith("342328.pdf")
    assert records[SRC_POLICY]["url"].endswith("493529.pdf")
    assert records[SRC_STATUS]["url"].endswith("504784.pdf")
    assert records[SRC_BUDGET]["url"].endswith("499006.pdf")
    assert records[SRC_FUTURE]["url"].endswith("page/494003.html")


def test_plan_review_covers_stage2() -> None:
    review = load_json(PKG / "plan_review.json")
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    assert "Stage 2 complete" in review["next_action"]
    assert "#1266" in review["next_action"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "41施策" in structure["statement"]
    assert "固有は191件" in structure["statement"]
    assert "KPI 191件" in structure["review_note"]
    governance = next(
        r for r in review["records"] if r["evidence_role"] == "progress_governance"
    )
    assert "予算編成の枠組み" in governance["statement"]
    assert "岐阜県未来戦略（案）" in governance["statement"]
    assert "予算編成の枠組み" in governance["review_note"]


def test_projects_register_all_41_measures() -> None:
    items = projects()
    assert len(items) == 41
    assert [p["id"] for p in items] == [PREFIX + suffix for suffix, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t, *_ in EXPECTED]
    for i, p in enumerate(items):
        suffix = EXPECTED[i][0]
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2023
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == EXPECTED[i][3]
        assert p["series_id"] == "jp-local-210005-project-series-" + suffix
        assert p["sources"] == [SRC_PORTAL, SRC_MAIN, SRC_POLICY, SRC_STATUS]
        assert len(p["kpis"]) == EXPECTED[i][4]
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert "施策単位の予算額・決算額を公表していない" in record["note"]
        evaluation = p["official_evaluation"]
        assert evaluation is not None
        assert "本サイトの評価ではない" in evaluation["note"]
        assert "not_assessable" in evaluation["rating"]
        assert p["responsible_department"] is None
        assert p["target_population"] is None
        # Governor promises were registered at stage 3 (Issue
        # #1266) and linked bidirectionally (see
        # EXPECTED_PROMISE_LINKS); the stage-3 test pins the
        # promise side.
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            EXPECTED[i][0], []
        )


def test_kpis_register_all_191_unique_indicators() -> None:
    items = kpis()
    assert len(items) == 191
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 191
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        # The prefecture publishes no grades, so nothing is converted.
        assert k["assessment"] == "not_assessable"
        assert k["causality_note"] is None
        assert "県はKPIごとの等級評価" in k["definition"]
        assert "not_assessable" in k["definition"]
        for part in ("baseline", "target"):
            assert k[part]["status"] == "available"
            assert k[part]["value"] is not None
            assert k[part]["period"]
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    for i, p in enumerate(projects()):
        if EXPECTED[i][4] == 0:
            assert p["id"] not in by_project
        else:
            assert sorted(by_project[p["id"]]) == list(
                range(1, EXPECTED[i][4] + 1)
            )
    # 167 KPIs have a published FY2025 actual, 10 have none
    # published, and the 14 KPIs newly set or redefined by the
    # March 2026 revision have no connected actuals.
    assert (
        sum(
            1
            for k in items
            if k["actuals"] and k["actuals"][0]["status"] == "available"
        )
        == 167
    )
    assert (
        sum(
            1
            for k in items
            if k["actuals"] and k["actuals"][0]["status"] == "not_published"
        )
        == 10
    )
    assert sum(1 for k in items if k["actuals"] == []) == 14
    # The re-listed Ayu Park KPI is registered once, under its
    # home measure (the brand measure), not under agriculture HR.
    ayu = [k for k in items if "あゆパーク" in k["name"]]
    assert len(ayu) == 1
    assert ayu[0]["project_id"] == PREFIX + "seiryu-brand"


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    cefr = by_id[PREFIX + "global-education-kpi-no001"]
    assert cefr["name"] == "CEFRのA2レベル相当（英検準2級等）以上の英語力を有する高校生の割合"
    assert cefr["baseline"]["value"] == 45.5
    assert cefr["baseline"]["period"] == "2022年度"
    assert cefr["target"]["value"] == 60
    assert cefr["actuals"][0]["value"] == 47.1
    assert cefr["actuals"][0]["period"] == "2024年度"

    # Compound indicator registered as printed, not split.
    combined = by_id[PREFIX + "furusato-education-kpi-no001"]
    assert combined["baseline"]["value"] == "小学校98.6%・中学校95.7%"
    assert combined["target"]["value"] == "小学校100%・中学校100%"
    assert combined["actuals"][0]["value"] == "小学校99.4%・中学校94.3%"

    beds = by_id[PREFIX + "disability-inclusion-society-kpi-no004"]
    assert beds["name"] == "精神病床における１年以上長期入院患者"
    assert beds["baseline"]["value"] == "65歳以上1,148人・65歳未満905人"
    assert beds["target"]["value"] == "65歳以上1,100人・65歳未満817人"
    assert beds["direction"] == "decrease"
    assert "遡及修正" in beds["definition"]

    # The revised volume is authoritative over the status report.
    hida = next(k for k in kpis() if k["name"] == "飛騨牛認定頭数")
    assert hida["baseline"]["value"] == 10237
    assert hida["baseline"]["period"] == "2024年度"
    assert hida["target"]["value"] == 11000
    assert hida["target"]["period"] == "2030年度"
    assert "飛騨牛年間認定頭数" in hida["definition"]
    assert "9,784頭（2019年度）" in hida["definition"]

    # Textual target, registered as printed.
    crime = next(k for k in kpis() if k["name"] == "刑法犯認知件数")
    assert crime["target"]["value"] == "毎年、直近5年の平均値を下回る"
    assert crime["baseline"]["value"] == "直近5年の平均値"
    assert crime["direction"] == "decrease"
    assert crime["actuals"][0]["value"] == 12847

    # A KPI newly set by the revision has no connected actuals.
    gifudo = next(k for k in kpis() if "GIFU-DO" in k["name"])
    assert gifudo["target"]["value"] == 350000
    assert gifudo["target"]["period"] == "2030年度"
    assert gifudo["actuals"] == []

    # Biennial-survey KPIs keep the plan-book name; the status
    # report's "(隔年調査)" suffix is recorded in the definition.
    doctor = next(k for k in kpis() if k["name"].startswith("目標医師数"))
    assert doctor["baseline"]["value"] == 4505
    assert doctor["target"]["value"] == 4703
    assert "隔年調査" in doctor["definition"]


def test_embedded_kpis_match_detailed_kpis() -> None:
    detailed = {k["id"]: k for k in kpis()}
    for p in projects():
        mine = [k for k in detailed.values() if k["project_id"] == p["id"]]
        assert len(mine) == len(p["kpis"])
        for embedded, k in zip(p["kpis"], mine, strict=True):
            assert embedded["name"] == k["name"]
            assert embedded["unit"] == k["unit"]
            assert embedded["baseline"] == k["baseline"]["value"]
            assert embedded["target"] == k["target"]["value"]
            expected_actual = k["actuals"][0]["value"] if k["actuals"] else None
            assert embedded["actual"] == expected_actual
            assert embedded["assessment"] == "not_assessable"


def test_selection_catalog_covers_population() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "gifu_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1266
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 41
    assert catalog["population"]["fiscal_year"] == 2023
    assert "固有のKPIは191件" in catalog["population"]["description"]
    assert len(catalog["selections"]) == 41
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["area_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 41
    project_ids = {p["id"] for p in projects()}
    expected_fields = {
        "registration_unit",
        "official_title",
        "selection",
        "purpose",
        "responsible_department",
        "budget_records",
        "official_evaluation",
        "kpis",
        "plan_transition_check",
        "review_basis",
    }
    for packet in items:
        assert packet["subject_type"] == "project"
        assert packet["subject_id"] in project_ids
        assert packet["id"] == f"evidence-{packet['subject_id']}"
        fields = {c["field"] for c in packet["claims"]}
        assert fields == expected_fields
        basis = next(c for c in packet["claims"] if c["field"] == "review_basis")
        assert "所有者本人のレビューではない" in basis["statement"]
        transition = next(
            c for c in packet["claims"] if c["field"] == "plan_transition_check"
        )
        assert "岐阜県未来戦略（案）" in transition["statement"]
        assert "予算編成の枠組み" in transition["statement"]
