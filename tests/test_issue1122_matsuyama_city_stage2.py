from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MID = "jp-local-382019"
SOURCES_PATH = ROOT / "data/catalog/matsuyama_city_project_sources.json"
SELECTION_PATH = ROOT / "data/catalog/matsuyama_city_priority_project_selection.json"
PROJECTS_PATH = ROOT / "data/reviewed/matsuyama-city/projects.json"
KPIS_PATH = ROOT / "data/reviewed/matsuyama-city/project_kpis.json"
PACKETS_PATH = ROOT / "data/reviewed/matsuyama-city/project_evidence_packets.json"
REGISTRY_PATH = ROOT / "apps/web/lib/projectRegistry.ts"

EXPECTED_IDS = [
    "jp-local-382019-project-2025-marriage-childbirth-support",
    "jp-local-382019-project-2025-seamless-childcare-support",
    "jp-local-382019-project-2025-school-education",
    "jp-local-382019-project-2025-children-lead-city",
    "jp-local-382019-project-2025-social-security-operation",
    "jp-local-382019-project-2025-elderly-welfare",
    "jp-local-382019-project-2025-disability-welfare",
    "jp-local-382019-project-2025-community-welfare",
    "jp-local-382019-project-2025-health-promotion",
    "jp-local-382019-project-2025-medical-health-system",
    "jp-local-382019-project-2025-diverse-values",
    "jp-local-382019-project-2025-attachment-pride",
    "jp-local-382019-project-2025-community-activities",
    "jp-local-382019-project-2025-lifelong-learning-sports-culture",
    "jp-local-382019-project-2025-information-outreach",
    "jp-local-382019-project-2025-city-appeal",
    "jp-local-382019-project-2025-human-resources-economy",
    "jp-local-382019-project-2025-regional-industry",
    "jp-local-382019-project-2025-industry-infrastructure",
    "jp-local-382019-project-2025-mobility-environment",
    "jp-local-382019-project-2025-transport-infrastructure",
    "jp-local-382019-project-2025-urban-space-vitality",
    "jp-local-382019-project-2025-safe-urban-infrastructure",
    "jp-local-382019-project-2025-decarbonization-circular",
    "jp-local-382019-project-2025-coexist-with-nature",
    "jp-local-382019-project-2025-disaster-resilience",
    "jp-local-382019-project-2025-fire-emergency-rescue",
    "jp-local-382019-project-2025-crime-traffic-consumer-safety",
    "jp-local-382019-project-2025-collaboration-promotion",
    "jp-local-382019-project-2025-sustainable-administration",
    "jp-local-382019-project-2025-dx-promotion",
    "jp-local-382019-project-2025-citizen-participation-public-relations",
]

EXPECTED_TITLES = [
    "結婚・出産を望む人への支援",
    "切れ目のない子育て支援",
    "学校教育の推進",
    "こどもが主役のまちづくりの推進",
    "持続可能な社会保障制度の運営",
    "高齢者福祉の充実",
    "障がい者福祉の充実",
    "地域福祉の促進",
    "健康づくりの推進",
    "医療・保健・衛生体制の整備",
    "多様な価値観が認められるまちづくりの推進",
    "愛着と誇りが高まる地域づくりの推進",
    "地域活動・市民活動の活性化",
    "生涯学習、生涯スポーツ・文化芸術活動の推進",
    "人と仕事を呼び込む情報発信",
    "人を引き付けるまちの魅力向上",
    "地域経済を支える人づくりの推進",
    "地域産業の振興",
    "産業を支える基盤づくりの推進",
    "良好な移動環境の整備",
    "交通基盤の整備",
    "にぎわいのある都市空間の形成",
    "安全な都市基盤の整備",
    "脱炭素・循環型まちづくりの推進",
    "自然と共生するまちづくりの推進",
    "地域の防災力向上",
    "消防・救急・救助体制の整備",
    "防犯・交通安全・消費者保護の推進",
    "連携の強化・促進",
    "持続可能な行財政運営の推進",
    "DX の推進",
    "市民参画と広報・広聴の促進",
]

# The 32 measures sit under the plan's 11 policies: 4/4/2/4/2/3/2/2/2/3/4.
EXPECTED_PILLARS = (
    ["こどもを輝く未来へつなぐ"] * 4
    + ["人と人の支えあいをつなぐ"] * 4
    + ["健康をつなぐ"] * 2
    + ["自分らしさと誇りをつなぐ"] * 4
    + ["ワクワクを全国・世界へつなぐ"] * 2
    + ["人と仕事と暮らしをつなぐ"] * 3
    + ["まちとまちをつなぐ"] * 2
    + ["にぎわいと住みやすいまちをつなぐ"] * 2
    + ["豊かな自然と暮らしをつなぐ"] * 2
    + ["安全と安心をつなぐ"] * 3
    + ["つなぐを支える"] * 4
)
EXPECTED_POLICIES = (
    ["政策01"] * 4
    + ["政策02"] * 4
    + ["政策03"] * 2
    + ["政策04"] * 4
    + ["政策05"] * 2
    + ["政策06"] * 3
    + ["政策07"] * 2
    + ["政策08"] * 2
    + ["政策09"] * 2
    + ["政策10"] * 3
    + ["政策11"] * 4
)

EXPECTED_POLICY_AREAS = [
    "childcare",
    "childcare",
    "education",
    "childcare",
    "welfare",
    "welfare",
    "welfare",
    "welfare",
    "health",
    "health",
    "governance",
    "culture",
    "governance",
    "culture",
    "tourism",
    "tourism",
    "employment",
    "industry",
    "industry",
    "transport",
    "transport",
    "infrastructure",
    "infrastructure",
    "environment",
    "environment",
    "disaster_prevention",
    "safety",
    "safety",
    "governance",
    "finance",
    "digital",
    "governance",
]

# Bidirectional promise links added at stage 3 (Issue #1130): the
# mayor's 14 bulletin blocks linked to the measures whose themes
# correspond (inferred correspondence, capped at low / inferred).
_TERM = "jp-local-382019-executive-2026-11-28"
_P = "jp-local-382019-project-2025-{}"
EXPECTED_PROMISE_LINKS = {
    _P.format("seamless-childcare-support"): [
        f"{_TERM}-promise-001",
        f"{_TERM}-promise-002",
        f"{_TERM}-promise-007",
    ],
    _P.format("school-education"): [
        f"{_TERM}-promise-001",
        f"{_TERM}-promise-007",
    ],
    _P.format("elderly-welfare"): [
        f"{_TERM}-promise-002",
        f"{_TERM}-promise-010",
    ],
    _P.format("community-welfare"): [f"{_TERM}-promise-010"],
    _P.format("medical-health-system"): [
        f"{_TERM}-promise-002",
        f"{_TERM}-promise-010",
    ],
    _P.format("information-outreach"): [f"{_TERM}-promise-014"],
    _P.format("city-appeal"): [
        f"{_TERM}-promise-004",
        f"{_TERM}-promise-014",
    ],
    _P.format("human-resources-economy"): [
        f"{_TERM}-promise-003",
        f"{_TERM}-promise-008",
        f"{_TERM}-promise-012",
        f"{_TERM}-promise-013",
    ],
    _P.format("regional-industry"): [
        f"{_TERM}-promise-003",
        f"{_TERM}-promise-004",
        f"{_TERM}-promise-012",
        f"{_TERM}-promise-013",
    ],
    _P.format("mobility-environment"): [
        f"{_TERM}-promise-001",
        f"{_TERM}-promise-006",
        f"{_TERM}-promise-011",
    ],
    _P.format("transport-infrastructure"): [
        f"{_TERM}-promise-005",
        f"{_TERM}-promise-006",
    ],
    _P.format("urban-space-vitality"): [
        f"{_TERM}-promise-004",
        f"{_TERM}-promise-005",
    ],
    _P.format("disaster-resilience"): [f"{_TERM}-promise-009"],
    _P.format("fire-emergency-rescue"): [f"{_TERM}-promise-009"],
    _P.format("dx-promotion"): [f"{_TERM}-promise-011"],
}

# Outcome indicators per measure in the plan's indicator list
# (資料編「指標一覧」): 103 in total.
EXPECTED_KPI_COUNTS = [
    2, 4, 4, 6, 2, 2, 3, 2, 2, 5, 4, 5, 2, 3, 3, 5,
    2, 5, 4, 2, 2, 5, 3, 3, 3, 4, 2, 3, 2, 4, 3, 2,
]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validator(name: str) -> Draft202012Validator:
    schema = load(ROOT / "schemas" / name)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def test_matsuyama_city_project_sources_are_schema_valid() -> None:
    catalog = load(SOURCES_PATH)
    validator("source_catalog.schema.json").validate(catalog)
    ids = [record["id"] for record in catalog["records"]]
    assert len(ids) == len(set(ids)) == 3
    assert all(
        record["municipality_key"] == "matsuyama-city" for record in catalog["records"]
    )


def test_selection_rule_is_plan_listing_order() -> None:
    selection = load(SELECTION_PATH)
    assert selection["municipality_id"] == MID
    assert selection["issue"] == 1122
    assert selection["population"]["item_count"] == 32
    assert selection["population"]["unit"] == "measure"
    assert "金額の大小では選ばない" in selection["selection_rule"]
    selected = selection["selections"]
    assert [item["project_id"] for item in selected] == EXPECTED_IDS
    assert [item["official_title"] for item in selected] == EXPECTED_TITLES
    assert [item["policy"] for item in selected] == EXPECTED_POLICIES
    assert [item["pillar"] for item in selected] == EXPECTED_PILLARS
    # The plan prints no responsible department per measure.
    assert [item["department"] for item in selected] == [None] * 32


def test_registration_unit_is_the_measure() -> None:
    # Stage 1's plan_review fixed the registration unit as the
    # measure (32 items) under the 11 policies, and the final plan
    # book defines each measure with its initiatives and outcome
    # indicators. Policy indicators belong to the policy level and
    # are not attributed to measures.
    selection = load(SELECTION_PATH)
    description = selection["population"]["description"]
    assert "登録単位は施策とした" in description
    assert "対応付けは行っていない" in description
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "registration_unit")
        assert "「施策」とした" in claim["statement"]
        assert "対応付けは行っていない" in claim["statement"]


def test_selected_projects_match_records() -> None:
    projects = {record["id"]: record for record in load(PROJECTS_PATH)}
    selection = load(SELECTION_PATH)
    assert len(projects) == 32
    for item in selection["selections"]:
        record = projects[item["project_id"]]
        validator("project.schema.json").validate(record)
        assert record["series_id"] == item["series_id"]
        assert record["official_title"] == item["official_title"]
        assert record["parent_policy"] == item["pillar"]
        assert record["responsible_department"] is None
        assert record["municipality_id"] == MID
        assert record["fiscal_year"] == 2025
        assert record["review_status"] == "reviewed"
        # Stage 3 (Issue #1130) registered the mayor's 14 promises
        # and linked them to the measures by inferred thematic
        # correspondence; the exact links are pinned in
        # test_issue1130_matsuyama_stage3.py.  Measures without a
        # corresponding promise block stay empty.
        assert record["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            item["project_id"], []
        )
        assert "target_population" in record
    areas = [projects[pid]["policy_area"] for pid in EXPECTED_IDS]
    assert areas == EXPECTED_POLICY_AREAS


def test_budget_amounts_are_unregistered_with_reasons() -> None:
    # The plan publishes no budget or settlement amount per measure
    # and the implementation plan is per initiative, so amounts stay
    # null and are never aggregated or zero-filled.
    for record in load(PROJECTS_PATH):
        assert len(record["budget_records"]) == 1
        budget = record["budget_records"][0]
        assert budget["kind"] == "initial_budget"
        assert budget["fiscal_year"] == 2025
        assert budget["amount_yen"] is None
        assert "未登録" in budget["note"]
        assert "0では補完しない" in budget["note"]


def test_official_evaluation_is_unpublished_and_documented() -> None:
    # The city defines an annual check of its policy/outcome
    # indicators but publishes no overall rating per measure, and no
    # FY2025 actuals were published at registration time, so
    # official_evaluation stays null and the gap is documented.
    for record in load(PROJECTS_PATH):
        assert record["official_evaluation"] is None
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "official_evaluation")
        assert "総合評価（評定）は公表していない" in claim["statement"]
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
    assert sum(counts) == 103
    by_project = {
        record["id"]: {kpi["name"]: kpi for kpi in record["kpis"]}
        for record in projects
    }
    marriage = by_project["jp-local-382019-project-2025-marriage-childbirth-support"]
    couples = marriage["市の出会い・交流事業のイベントでのカップル成立数"]
    assert (couples["baseline"], couples["target"], couples["actual"]) == (59, 60, None)
    assert couples["assessment"] == "not_assessable"
    assert couples["unit"] == "組"
    care = marriage["出産後に受けた公的な保健指導・ケアに対し満足している者の割合"]
    # The target is printed as "93.0以上" and kept in printed form.
    assert (care["baseline"], care["target"]) == (92.7, "93.0以上")
    medical = by_project["jp-local-382019-project-2025-medical-health-system"]
    tuberculosis = medical["結核り患率"]
    # The plan prints both the baseline and the target as "10未満";
    # the printed form is kept as a string.
    assert (tuberculosis["baseline"], tuberculosis["target"]) == ("10未満", "10未満")
    assert tuberculosis["assessment"] == "not_assessable"
    disaster = by_project["jp-local-382019-project-2025-disaster-resilience"]
    stockpile = disaster["食料備蓄数"]
    assert (stockpile["baseline"], stockpile["target"]) == (124900, 124900)
    admin = by_project["jp-local-382019-project-2025-sustainable-administration"]
    facilities = admin["公共施設の削減量"]
    assert (facilities["baseline"], facilities["target"]) == (-16323, "▲30,400以上")
    # No indicator carries an actual or a grade: the city has not
    # published FY2025 actuals or any per-measure rating.
    for record in projects:
        for kpi in record["kpis"]:
            assert kpi["actual"] is None
            assert kpi["assessment"] == "not_assessable"


def test_detailed_kpis_are_schema_valid_and_linked() -> None:
    kpis = load(KPIS_PATH)
    assert len(kpis) == 103
    project_ids = {record["id"] for record in load(PROJECTS_PATH)}
    for kpi in kpis:
        validator("kpi.schema.json").validate(kpi)
        assert kpi["project_id"] in project_ids
        assert kpi["id"].startswith(kpi["project_id"] + "-kpi-")
        assert kpi["assessment"] == "not_assessable"
        assert kpi["actuals"] == []
        assert "not_assessable とした" in kpi["definition"]
    periods = {kpi["target"]["period"] for kpi in kpis}
    assert periods == {"令和11年度", "令和10年度", "令和11年"}
    ghg = next(kpi for kpi in kpis if kpi["name"] == "松山市役所の温室効果ガス排出量")
    assert ghg["direction"] == "decrease"
    assert ghg["baseline"]["period"] == "令和4年度"
    assert ghg["baseline"]["value"] == 10.2
    assert ghg["target"]["period"] == "令和10年度"
    line = next(kpi for kpi in kpis if kpi["name"] == "市LINE公式アカウントの利用登録者数")
    assert line["baseline"]["period"] == "令和6年"
    assert line["baseline"]["value"] == 104226
    assert line["target"]["period"] == "令和11年"
    # Five indicators print "－" as their baseline because the value
    # was not fixed when the baseline was set; the baseline stays
    # unpublished (null), never zero-filled.
    unpublished = [kpi for kpi in kpis if kpi["baseline"]["status"] == "not_published"]
    assert len(unpublished) == 5
    for kpi in unpublished:
        assert kpi["baseline"]["value"] is None
        assert kpi["target"]["status"] == "available"


def test_evidence_packets_are_schema_valid() -> None:
    packets = load(PACKETS_PATH)
    assert len(packets) == 32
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


def test_web_registry_wires_matsuyama_city() -> None:
    text = REGISTRY_PATH.read_text(encoding="utf-8")
    assert '"matsuyama-city"' in text
    assert "matsuyamaCityProjects" in text
    assert "matsuyama_city_project_sources.json" in text
    assert "data/reviewed/matsuyama-city/projects.json" in text
