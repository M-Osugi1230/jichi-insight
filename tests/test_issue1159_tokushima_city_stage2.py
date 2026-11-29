from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MID = "jp-local-362018"
SOURCES_PATH = ROOT / "data/catalog/tokushima_city_project_sources.json"
SELECTION_PATH = ROOT / "data/catalog/tokushima_city_priority_project_selection.json"
PROJECTS_PATH = ROOT / "data/reviewed/tokushima-city/projects.json"
KPIS_PATH = ROOT / "data/reviewed/tokushima-city/project_kpis.json"
PACKETS_PATH = ROOT / "data/reviewed/tokushima-city/project_evidence_packets.json"
PLAN_REVIEW_PATH = ROOT / "data/reviewed/tokushima-city/plan_review.json"
REGISTRY_PATH = ROOT / "apps/web/lib/projectRegistry.ts"

_P = "jp-local-362018-project-2025-{}"

_TERM = "jp-local-362018-executive-2024-04-18"
_PP = "jp-local-362018-project-2025-"
# Stage 3 (Issue #1167) connected the mayor's registered promises
# to the measures whose themes correspond (inferred links).
EXPECTED_PROMISE_LINKS = {
    _PP + "compact-city-development": [
        f"{_TERM}-promise-002",
        f"{_TERM}-promise-005",
    ],
    _PP + "commerce-industry": [f"{_TERM}-promise-004"],
    _PP + "tourism-exchange": [f"{_TERM}-promise-007"],
    _PP + "child-rearing-support": [
        f"{_TERM}-promise-008",
        f"{_TERM}-promise-009",
        f"{_TERM}-promise-010",
        f"{_TERM}-promise-016",
    ],
    _PP + "trusted-education-environment": [
        f"{_TERM}-promise-011",
        f"{_TERM}-promise-012",
    ],
    _PP + "health-promotion": [
        f"{_TERM}-promise-014",
        f"{_TERM}-promise-017",
    ],
    _PP + "elderly-welfare": [f"{_TERM}-promise-015"],
    _PP + "disaster-prevention": [
        f"{_TERM}-promise-018",
        f"{_TERM}-promise-019",
    ],
    _PP + "fire-emergency": [f"{_TERM}-promise-020"],
    _PP + "recycling-waste": [f"{_TERM}-promise-021"],
}

EXPECTED_IDS = [
    _P.format("compact-city-development"),
    _P.format("multifunctional-urban-space"),
    _P.format("environment-conservation"),
    _P.format("recycling-waste"),
    _P.format("sewage-measures"),
    _P.format("agriculture-forestry-fisheries"),
    _P.format("commerce-industry"),
    _P.format("work-environment"),
    _P.format("tourism-exchange"),
    _P.format("national-connections"),
    _P.format("disaster-prevention"),
    _P.format("fire-emergency"),
    _P.format("life-safety"),
    _P.format("local-roads"),
    _P.format("water-supply"),
    _P.format("rainwater-measures"),
    _P.format("housing-environment"),
    _P.format("health-promotion"),
    _P.format("social-security"),
    _P.format("community-welfare"),
    _P.format("elderly-welfare"),
    _P.format("disability-welfare"),
    _P.format("child-rearing-support"),
    _P.format("school-education-vitality"),
    _P.format("trusted-education-environment"),
    _P.format("youth-development"),
    _P.format("human-rights-multicultural"),
    _P.format("gender-equality"),
    _P.format("culture-sports"),
    _P.format("lifelong-learning-cultural-properties"),
    _P.format("community-autonomy-collaboration"),
]

EXPECTED_TITLES = [
    "コンパクトで機能的なまちづくり",
    "多機能な都市空間の創出",
    "環境の保全と向上",
    "循環型社会・廃棄物処理の推進",
    "汚水対策の推進",
    "農林水産業の振興",
    "商工業等の振興",
    "働く環境づくりの推進",
    "観光・交流の促進",
    "全国との多様なつながりの拡大",
    "防災・減災対策の推進",
    "消防・救急体制の充実",
    "生活安全の推進",
    "生活道路の整備",
    "上水道の整備",
    "雨水対策の推進",
    "住環境の整備",
    "健康づくりの推進",
    "社会保障の充実",
    "地域福祉の充実",
    "高齢者福祉の充実",
    "障害者福祉の充実",
    "子ども・子育て支援の充実",
    "「生きる力」を育む学校教育の推進",
    "信頼される教育環境の実現",
    "心豊かでたくましい青少年の育成",
    "人権尊重・多文化共生社会の実現",
    "男女共同参画社会の実現",
    "文化芸術・スポーツの振興",
    "生涯を通じた学びと文化財の継承",
    "地域自治・協働の推進",
]

# The 31 measures sit under the plan's 6 policies: 5/5/7/5/4/5.
EXPECTED_PILLARS = (
    ["政策1 魅力あふれる都市空間の創造"] * 5
    + ["政策2 持続可能な徳島経済の創出"] * 5
    + ["政策3 安全安心な生活環境の整備"] * 7
    + ["政策4 生涯健やかな暮らしの実現"] * 5
    + ["政策5 こどもまんなか社会の推進"] * 4
    + ["政策6 誰もが活躍できる場の提供"] * 5
)
EXPECTED_POLICIES = (
    ["政策1"] * 5 + ["政策2"] * 5 + ["政策3"] * 7
    + ["政策4"] * 5 + ["政策5"] * 4 + ["政策6"] * 5
)

EXPECTED_POLICY_AREAS = [
    "infrastructure", "infrastructure", "environment", "environment",
    "infrastructure", "agriculture", "industry", "employment", "tourism",
    "other", "disaster_prevention", "safety", "safety", "infrastructure",
    "infrastructure", "infrastructure", "housing", "health", "welfare",
    "welfare", "welfare", "welfare", "childcare", "education", "education",
    "education", "other", "other", "culture", "culture", "governance",
]

# Official measure ratings from the FY2026 (R8) evaluation committee's
# evaluation sheets: A x17, B x13, C x1, D x0.
EXPECTED_GRADES = [
    "C", "A", "A", "B", "A", "A", "B", "A", "B", "A",
    "A", "B", "B", "A", "B", "A", "A", "B", "B", "B",
    "A", "B", "A", "A", "A", "A", "B", "B", "B", "A", "A",
]

# KPIs per measure in the plan book's KPI tables: 106 in total.
EXPECTED_KPI_COUNTS = [
    3, 3, 3, 2, 3, 4, 3, 3, 3, 3,
    3, 3, 4, 4, 3, 3, 3, 5, 4, 3,
    3, 4, 3, 5, 3, 4, 4, 3, 5, 4, 3,
]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validator(name: str) -> Draft202012Validator:
    schema = load(ROOT / "schemas" / name)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def test_tokushima_city_project_sources_are_schema_valid() -> None:
    catalog = load(SOURCES_PATH)
    validator("source_catalog.schema.json").validate(catalog)
    ids = [record["id"] for record in catalog["records"]]
    assert len(ids) == len(set(ids)) == 5
    assert all(
        record["municipality_key"] == "tokushima-city" for record in catalog["records"]
    )
    assert all(
        record["url"].startswith("https://www.city.tokushima.tokushima.jp/")
        for record in catalog["records"]
    )


def test_selection_rule_is_plan_listing_order() -> None:
    selection = load(SELECTION_PATH)
    assert selection["municipality_id"] == MID
    assert selection["issue"] == 1159
    assert selection["population"]["item_count"] == 31
    assert selection["population"]["unit"] == "measure"
    assert "金額の大小では選ばない" in selection["selection_rule"]
    selected = selection["selections"]
    assert [item["project_id"] for item in selected] == EXPECTED_IDS
    assert [item["official_title"] for item in selected] == EXPECTED_TITLES
    assert [item["policy"] for item in selected] == EXPECTED_POLICIES
    assert [item["pillar"] for item in selected] == EXPECTED_PILLARS
    assert [item["measure"] for item in selected] == [
        f"施策{i:02d}" for i in range(1, 32)
    ]
    # Departments are the plan's main-business departments per measure.
    assert all(item["department"] for item in selected)


def test_registration_unit_is_the_measure() -> None:
    # Stage 1's plan_review kept the measures under the six policies
    # as the promotion unit; the plan book defines each measure with
    # its vision, directions and KPIs, and the city's evaluation
    # sheets also evaluate per measure.  The nine comprehensive
    # outcome indicators belong to the policy level and are not
    # attributed to measures.
    selection = load(SELECTION_PATH)
    description = selection["population"]["description"]
    assert "登録単位は施策とした" in description
    assert "対応付けは、公式対応表がないため行っていない" in description
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "registration_unit")
        assert "「施策」とした" in claim["statement"]
        assert "対応付けは、公式対応表がないため行っていない" in claim["statement"]


def test_selected_projects_match_records() -> None:
    projects = {record["id"]: record for record in load(PROJECTS_PATH)}
    selection = load(SELECTION_PATH)
    assert len(projects) == 31
    for item in selection["selections"]:
        record = projects[item["project_id"]]
        validator("project.schema.json").validate(record)
        assert record["series_id"] == item["series_id"]
        assert record["official_title"] == item["official_title"]
        assert record["parent_policy"] == item["pillar"]
        assert record["responsible_department"] == item["department"]
        assert record["municipality_id"] == MID
        assert record["fiscal_year"] == 2025
        assert record["review_status"] == "reviewed"
        # Promise links were a stage-3 task; stage 2 left them
        # empty, and stage 3 (Issue #1167) connected 17 of the
        # mayor's 22 registered promises to 10 of the measures.
        assert record["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            item["project_id"], []
        )
        assert "target_population" in record
    areas = [projects[pid]["policy_area"] for pid in EXPECTED_IDS]
    assert areas == EXPECTED_POLICY_AREAS


def test_budget_amounts_are_unregistered_with_reasons() -> None:
    # The plan publishes no budget or settlement amount per measure
    # and the action plan is per project, so amounts stay null and
    # are never aggregated or zero-filled.
    for record in load(PROJECTS_PATH):
        assert len(record["budget_records"]) == 1
        budget = record["budget_records"][0]
        assert budget["kind"] == "initial_budget"
        assert budget["fiscal_year"] == 2025
        assert budget["amount_yen"] is None
        assert "未登録" in budget["note"]
        assert "0では補完しない" in budget["note"]


def test_official_evaluations_match_the_evaluation_sheets() -> None:
    # The R8 evaluation committee published a rating per measure
    # (A x17, B x13, C x1); ratings are the city's own and are kept
    # in published form.
    projects = load(PROJECTS_PATH)
    grades = []
    for record in projects:
        evaluation = record["official_evaluation"]
        assert evaluation is not None
        grades.append(evaluation["rating"].split("：")[0])
        assert "市の公式評価であり" in evaluation["note"]
        assert "Jichi Insight独自の評価ではない" in evaluation["note"]
    assert grades == EXPECTED_GRADES
    assert Counter(grades) == {"A": 17, "B": 13, "C": 1}
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "official_evaluation")
        assert "評定" in claim["statement"]
        assert "市の公式評価であり" in claim["statement"]


def test_review_is_delegated_not_owner_review() -> None:
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "review_provenance")
        assert "2026-11-15" in claim["statement"]
        assert "所有者本人のレビューとしては記録しない" in claim["statement"]


def test_kpis_follow_the_plan_book_tables() -> None:
    projects = load(PROJECTS_PATH)
    counts = [len(record["kpis"]) for record in projects]
    assert counts == EXPECTED_KPI_COUNTS
    assert sum(counts) == 106
    by_project = {
        record["id"]: {kpi["name"]: kpi for kpi in record["kpis"]}
        for record in projects
    }
    compact = by_project[_P.format("compact-city-development")]
    bus = compact["市バスの一日平均乗車人員"]
    # The target is printed as "8,091以上" and kept in printed form.
    assert (bus["baseline"], bus["target"]) == (8091, "8,091以上")
    assert bus["assessment"] == "not_achieved"
    environment = by_project[_P.format("environment-conservation")]
    ghg = environment["市域からの温室効果ガス総排出量"]
    assert (ghg["baseline"], ghg["target"], ghg["actual"]) == (171.0, 129.5, 152.8)
    # FY2027 value is still pending, so the sheet shows "ー".
    assert ghg["assessment"] == "not_assessable"
    housing = by_project[_P.format("housing-environment")]
    retrofits = housing["既存木造住宅の耐震改修工事等件数（累計）"]
    # The plan prints a projected baseline (1,414); the evaluation
    # sheet's confirmed baseline 1,399 is adopted and documented.
    assert retrofits["baseline"] == 1399
    youth = by_project[_P.format("youth-development")]
    nonattendance = youth[
        "不登校児童生徒のうち、学校内外の機関等で専門的な相談・指導等を受けた割合"
    ]
    # The plan book's FY2022 baseline is canonical; the sheet's 58.4
    # differs and is recorded as a discrepancy between official sources.
    assert nonattendance["baseline"] == 39.4
    disaster = by_project[_P.format("disaster-prevention")]
    training = disaster["職員防災訓練の達成率"]
    assert (training["baseline"], training["actual"]) == (None, None)
    assert training["assessment"] == "not_assessable"


def test_detailed_kpis_are_schema_valid_and_linked() -> None:
    kpis = load(KPIS_PATH)
    assert len(kpis) == 106
    project_ids = {record["id"] for record in load(PROJECTS_PATH)}
    for kpi in kpis:
        validator("kpi.schema.json").validate(kpi)
        assert kpi["project_id"] in project_ids
        assert kpi["id"].startswith(kpi["project_id"] + "-kpi-")
        assert "換算は本サイトの記録方法であり" in kpi["definition"]
    assert Counter(kpi["assessment"] for kpi in kpis) == {
        "achieved": 39,
        "mostly_achieved": 39,
        "not_achieved": 18,
        "not_assessable": 10,
    }
    assert Counter(kpi["direction"] for kpi in kpis) == {
        "increase": 93,
        "maintain": 7,
        "decrease": 6,
    }
    # 197 published actuals (FY2024 and FY2025) are connected.
    assert sum(len(kpi["actuals"]) for kpi in kpis) == 197
    periods = {kpi["target"]["period"] for kpi in kpis}
    assert periods == {"令和11年度", "令和10年度", "令和12年度"}
    bus = next(kpi for kpi in kpis if kpi["name"] == "市バスの一日平均乗車人員")
    assert bus["target"]["value"] == "8,091以上"
    assert bus["direction"] == "maintain"
    ghg = next(kpi for kpi in kpis if kpi["name"] == "市域からの温室効果ガス総排出量")
    assert ghg["direction"] == "decrease"
    assert ghg["baseline"]["period"] == "令和3年度"
    assert [a["value"] for a in ghg["actuals"]] == [152.8]
    diabetes = next(kpi for kpi in kpis if kpi["name"] == "糖尿病有病者及び予備群の割合")
    # The FY2025 actual is published as a projected figure (見込).
    assert [a["value"] for a in diabetes["actuals"]] == [21.1, 22.1]
    assert "見込" in diabetes["definition"]
    tourism = next(kpi for kpi in kpis if kpi["name"] == "観光客入り込み数")
    assert [(a["period"], a["value"]) for a in tourism["actuals"]] == [
        ("令和6年度", 177),
        ("令和7年度", 203),
    ]
    assert tourism["assessment"] == "achieved"
    # Seven indicators print "―" as their baseline; the baseline
    # stays unpublished (null), never zero-filled.
    unpublished = [kpi for kpi in kpis if kpi["baseline"]["status"] == "not_published"]
    assert len(unpublished) == 7
    for kpi in unpublished:
        assert kpi["baseline"]["value"] is None
        assert kpi["target"]["status"] == "available"


def test_evidence_packets_are_schema_valid() -> None:
    packets = load(PACKETS_PATH)
    assert len(packets) == 31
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
        assert packet["open_questions"]
        joined = "\n".join(packet["open_questions"])
        assert "総合的な成果指標9件" in joined
        assert "接続していない" in joined


def test_plan_review_records_stage2_registration() -> None:
    plan_review = load(PLAN_REVIEW_PATH)
    # Stage-1 pins stay untouched.
    assert plan_review["reviewed_at"] == "2026-11-17"
    assert plan_review["review_status"] == "reviewed"
    by_id = {record["id"]: record for record in plan_review["records"]}
    assert len(by_id) == 8
    registration = by_id["tokushima-stage2-measure-kpi-registration"]
    assert registration["decision"] == "accepted"
    assert registration["evidence_role"] == "current_plan_structure"
    assert "31施策" in registration["statement"]
    assert "106件" in registration["statement"]
    evaluation = by_id["tokushima-r8-evaluation-results"]
    assert evaluation["evidence_role"] == "evaluation_governance"
    assert "A17施策" in evaluation["statement"]
    outcome = by_id["tokushima-comprehensive-outcome-indicators-progress"]
    assert outcome["evidence_role"] == "latest_completed_annual_progress"
    assert "9件" in outcome["statement"]
    assert "施策のKPIには含めず" in outcome["statement"]


def test_web_registry_wires_tokushima_city() -> None:
    text = REGISTRY_PATH.read_text(encoding="utf-8")
    assert "import tokushimaCityProjects from " in text
    assert '"../../../data/reviewed/tokushima-city/projects.json"' in text
    assert '"../../../data/reviewed/tokushima-city/project_kpis.json"' in text
    assert '"../../../data/reviewed/tokushima-city/project_evidence_packets.json"' in text
    assert '"tokushima-city"' in text
    assert '"tokushima-city": { name: "徳島市"' in text
    assert "...(tokushimaCityProjectSources.records as SourceRecord[])" in text
