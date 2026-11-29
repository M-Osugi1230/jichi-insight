from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
MID = "jp-local-372013"
SOURCES_PATH = ROOT / "data/catalog/takamatsu_city_project_sources.json"
SELECTION_PATH = ROOT / "data/catalog/takamatsu_city_priority_project_selection.json"
PROJECTS_PATH = ROOT / "data/reviewed/takamatsu-city/projects.json"
KPIS_PATH = ROOT / "data/reviewed/takamatsu-city/project_kpis.json"
PACKETS_PATH = ROOT / "data/reviewed/takamatsu-city/project_evidence_packets.json"
REGISTRY_PATH = ROOT / "apps/web/lib/projectRegistry.ts"

SLUGS = [
    "childbirth-childrearing",
    "welfare-society",
    "health-society",
    "education",
    "lifelong-learning",
    "diversity-society",
    "industry-promotion",
    "regional-vitality",
    "culture-sports",
    "disaster-resilience",
    "safe-secure-environment",
    "living-environment",
    "urban-space",
    "urban-transport",
    "decarbonized-society",
    "collaboration-community",
    "administrative-fiscal-management",
]
EXPECTED_IDS = [f"{MID}-project-2026-{slug}" for slug in SLUGS]

# Stage 3 (Issue #1128) registered seven promises from the 2023
# mayoral election bulletin and linked eleven of the policies.
_TERM = "jp-local-372013-executive-2023-05-02"
EXPECTED_PROMISE_LINKS = {
    f"{MID}-project-2026-childbirth-childrearing": [f"{_TERM}-promise-001"],
    f"{MID}-project-2026-decarbonized-society": [f"{_TERM}-promise-002"],
    f"{MID}-project-2026-urban-space": [f"{_TERM}-promise-002"],
    f"{MID}-project-2026-collaboration-community": [f"{_TERM}-promise-003"],
    f"{MID}-project-2026-diversity-society": [f"{_TERM}-promise-003"],
    f"{MID}-project-2026-disaster-resilience": [f"{_TERM}-promise-004"],
    f"{MID}-project-2026-safe-secure-environment": [f"{_TERM}-promise-004"],
    f"{MID}-project-2026-health-society": [f"{_TERM}-promise-005"],
    f"{MID}-project-2026-welfare-society": [f"{_TERM}-promise-005"],
    f"{MID}-project-2026-industry-promotion": [f"{_TERM}-promise-006"],
    f"{MID}-project-2026-culture-sports": [f"{_TERM}-promise-007"],
}

EXPECTED_TITLES = [
    "子どもが健やかに生まれ育つ社会の形成",
    "支え合う福祉社会の形成",
    "心身ともに健康に暮らせる社会の実現",
    "個性を伸ばし、一人ひとりが輝く教育の充実",
    "生涯にわたり学べる社会の実現",
    "多様性を尊重する社会の確立",
    "人と活力であふれる産業の振興",
    "地域活力の創造",
    "文化芸術・スポーツの振興",
    "災害・パンデミックに強い社会の形成",
    "安全・安心が守られる社会環境の充実",
    "暮らしを支える生活環境の向上",
    "機能性の高い都市空間の形成",
    "交流・連携を支える都市交通の充実",
    "環境と共生する脱炭素社会の実現",
    "地域社会を支える連携・協働の推進",
    "自立的で推進力のある行財政運営の確立",
]

# The seventeen policies sit under the six goals (まちづくりの目標)
# of the basic concept: 3 / 3 / 3 / 3 / 3 / 2.
EXPECTED_PILLARS = (
    ["誰もが自分らしく健やかに暮らせるまち"] * 3
    + ["人を育み、多様な生き方が尊重されるまち"] * 3
    + ["魅力ある資源をいかし、都市の活力を創造するまち"] * 3
    + ["安全・安心に暮らせるまち"] * 3
    + ["都市機能と自然が調和し、快適さと利便性を兼ね備えたまち"] * 3
    + ["さまざまな主体がつながり、ともに力を発揮できるまち"] * 2
)
EXPECTED_POLICIES = [f"政策{n}" for n in (
    11, 12, 13, 21, 22, 23, 31, 32, 33, 41, 42, 43, 51, 52, 53, 61, 62
)]

EXPECTED_POLICY_AREAS = [
    "childcare",
    "welfare",
    "health",
    "education",
    "education",
    "governance",
    "industry",
    "tourism",
    "culture",
    "disaster_prevention",
    "safety",
    "infrastructure",
    "infrastructure",
    "transport",
    "environment",
    "governance",
    "governance",
]

# Each of the 43 measures carries exactly two outcome indicators in
# the period-2 plan, so each policy holds 2 x (its measure count)
# KPIs: 86 in total.
EXPECTED_KPI_COUNTS = [4, 8, 4, 4, 4, 4, 6, 6, 4, 4, 6, 8, 4, 4, 4, 8, 4]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def validator(name: str) -> Draft202012Validator:
    schema = load(ROOT / "schemas" / name)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def test_takamatsu_city_project_sources_are_schema_valid() -> None:
    catalog = load(SOURCES_PATH)
    validator("source_catalog.schema.json").validate(catalog)
    ids = [record["id"] for record in catalog["records"]]
    assert len(ids) == len(set(ids)) == 4
    assert all(
        record["municipality_key"] == "takamatsu-city" for record in catalog["records"]
    )
    assert "takamatsu-city-machizukuri-plan-period2" in ids


def test_selection_rule_is_plan_listing_order() -> None:
    selection = load(SELECTION_PATH)
    assert selection["municipality_id"] == MID
    assert selection["issue"] == 1120
    assert selection["population"]["item_count"] == 17
    assert selection["population"]["unit"] == "policy"
    assert "金額の大小では選ばない" in selection["selection_rule"]
    selected = selection["selections"]
    assert [item["project_id"] for item in selected] == EXPECTED_IDS
    assert [item["official_title"] for item in selected] == EXPECTED_TITLES
    assert [item["policy"] for item in selected] == EXPECTED_POLICIES
    assert [item["pillar"] for item in selected] == EXPECTED_PILLARS
    # The plan prints a responsible section per initiative, not per
    # policy, so no department is registered at policy level.
    assert [item["department"] for item in selected] == [None] * 17


def test_registration_unit_is_the_policy() -> None:
    # Stage 1's plan_review fixed the registration unit as the
    # policy (17 items). Outcome indicators are set per measure, so
    # each policy carries all of its measures' indicators as KPIs.
    # The registration covers the period-2 plan only; no mapping to
    # period-1 indicators is made.
    selection = load(SELECTION_PATH)
    description = selection["population"]["description"]
    assert "登録単位は政策とした" in description
    assert "版をまたぐ対応付けは行っていない" in description
    for packet in load(PACKETS_PATH):
        claim = next(c for c in packet["claims"] if c["field"] == "registration_unit")
        assert "「政策」とした" in claim["statement"]
        assert "対応付けは行っていない" in claim["statement"]


def test_selected_projects_match_records() -> None:
    projects = {record["id"]: record for record in load(PROJECTS_PATH)}
    selection = load(SELECTION_PATH)
    assert len(projects) == 17
    for item in selection["selections"]:
        record = projects[item["project_id"]]
        validator("project.schema.json").validate(record)
        assert record["series_id"] == item["series_id"]
        assert record["official_title"] == item["official_title"]
        assert record["parent_policy"] == item["pillar"]
        assert record["responsible_department"] is None
        assert record["municipality_id"] == MID
        assert record["fiscal_year"] == 2026
        assert record["review_status"] == "reviewed"
        # Stage 3 registered seven promises from the 2023 mayoral
        # election bulletin and linked eleven of the seventeen
        # policies; the remaining six carry no promise link.
        assert record["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            record["id"], []
        )
        assert "target_population" in record
    areas = [projects[pid]["policy_area"] for pid in EXPECTED_IDS]
    assert areas == EXPECTED_POLICY_AREAS


def test_budget_amounts_are_unregistered_with_reasons() -> None:
    # The period-2 plan prints costs per initiative only; no total
    # per policy is published. Amounts therefore stay null and are
    # never aggregated from the per-initiative figures or
    # zero-filled.
    for record in load(PROJECTS_PATH):
        assert len(record["budget_records"]) == 1
        budget = record["budget_records"][0]
        assert budget["kind"] == "initial_budget"
        assert budget["fiscal_year"] == 2026
        assert budget["amount_yen"] is None
        assert "未登録" in budget["note"]
        assert "0では補完しない" in budget["note"]


def test_official_evaluation_is_unpublished_and_documented() -> None:
    # The city publishes neither an overall rating per policy nor a
    # per-indicator grade, so official_evaluation stays null and
    # every KPI assessment is not_assessable.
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


def test_kpi_values_match_the_plan_as_printed() -> None:
    projects = load(PROJECTS_PATH)
    counts = [len(record["kpis"]) for record in projects]
    assert counts == EXPECTED_KPI_COUNTS
    assert sum(counts) == 86
    by_project = {
        record["id"]: {kpi["name"]: kpi for kpi in record["kpis"]}
        for record in projects
    }
    # Printed as-is values verified against the plan PDF: the
    # agricultural output target is lower than the baseline while
    # the printed direction is "increase".
    industry = by_project[f"{MID}-project-2026-industry-promotion"]
    output = industry["市内の農業産出額"]
    assert (output["baseline"], output["target"]) == (142.7, 127.5)
    assert output["unit"] == "億円"
    assert output["actual"] is None
    assert output["assessment"] == "not_assessable"
    # GHG emissions rise in absolute terms while the printed
    # direction is "decrease" (the plan's reduction framing).
    decarb = by_project[f"{MID}-project-2026-decarbonized-society"]
    ghg = decarb["本市域の温室効果ガス排出量"]
    assert (ghg["baseline"], ghg["target"]) == (2227, 2370)
    assert ghg["unit"] == "千t-CO2"
    waste = decarb["１人１日当たりのごみ排出量"]
    assert (waste["baseline"], waste["target"]) == (848, 855)
    assert waste["unit"] == "g"
    childcare = by_project[f"{MID}-project-2026-childbirth-childrearing"]
    waiting = childcare["保育施設等の待機児童数"]
    assert (waiting["baseline"], waiting["target"]) == (0, 0)
    assert waiting["unit"] == "人"


def test_detailed_kpis_are_schema_valid_and_linked() -> None:
    kpis = load(KPIS_PATH)
    assert len(kpis) == 86
    project_ids = {record["id"] for record in load(PROJECTS_PATH)}
    for kpi in kpis:
        validator("kpi.schema.json").validate(kpi)
        assert kpi["project_id"] in project_ids
        assert kpi["id"].startswith(kpi["project_id"] + "-kpi-")
        # The period-2 plan period has not started, so no actuals are
        # published and no indicator carries a city grade.
        assert kpi["assessment"] == "not_assessable"
        assert kpi["actuals"] == []
        assert "not_assessableとした" in kpi["definition"]
        assert kpi["baseline"]["status"] == "available"
        assert kpi["target"]["status"] == "available"
        assert kpi["target"]["period"] in (
            "令和10年度",
            "令和9年2月～令和10年1月",
        )
    # The corporate-tax indicator's periods follow the taxation
    # window printed in the plan, not the fiscal-year default.
    corp = next(
        kpi for kpi in kpis if "法人市民税法人税割の対象法人数" in kpi["name"]
    )
    assert corp["baseline"]["period"] == "令和5年2月～令和6年1月"
    assert corp["baseline"]["value"] == 3845
    assert corp["target"]["value"] == 4000
    assert corp["unit"] == "件"
    # Seven indicators print an (R7) note on their baseline value.
    r7 = [kpi for kpi in kpis if kpi["baseline"]["period"] == "令和7年度"]
    assert len(r7) == 7
    # The food-poisoning comparison indicator prints no unit.
    food = next(kpi for kpi in kpis if "食中毒患者数" in kpi["name"])
    assert food["unit"] == "なし"
    assert (food["baseline"]["value"], food["target"]["value"]) == (1.3, 1)


def test_evidence_packets_are_schema_valid() -> None:
    packets = load(PACKETS_PATH)
    assert len(packets) == 17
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


def test_web_registry_wires_takamatsu_city() -> None:
    text = REGISTRY_PATH.read_text(encoding="utf-8")
    assert '"takamatsu-city"' in text
    assert "takamatsuCityProjects" in text
    assert "takamatsu_city_project_sources.json" in text
    assert "data/reviewed/takamatsu-city/projects.json" in text
