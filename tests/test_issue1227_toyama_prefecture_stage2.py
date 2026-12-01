"""Issue #1227: Toyama Prefecture stage 2 (policy fields / KPIs).

The registration unit is the twelve policy fields of the Toyama
Prefecture Comprehensive Plan (adopted December 2025, FY2025-FY2029,
"Toward a well-being-leading region, Toyama, with a happiness
population of ten million"). Chapter 3 of the plan book states that
progress is managed by an annual policy evaluation per policy field,
verifying achievement of the outcome goals set per field, so the
policy fields are the unit that matches the plan's own
progress-management structure. The major measures under each field
are descriptive measures with no indicators or official evaluation of
their own and are not used as the registration unit; the two policy
pillars are recorded as parent_policy. The plan book prints the
outcome goals (policy indicators) per field as 〈現状〉〈目標〉 tables:
44 printed indicator names, of which seven names print their
components on separate rows (elementary/junior-high school pupils for
two education indicators, healthy life expectancy and cancer
mortality by sex, gender-equality perception for workplace/region,
and traffic accidents by occurrences/deaths), so 51 KPIs are
registered after splitting those rows into components. The plan book
prints no reference year for the current values, so the baseline
period is recorded as the printed current value （現状値）. Targets
printed as text or approximations ("100%に近づける", "増加", "減少",
"80万人", "10万人", etc.) are registered as printed, not converted.
The first policy evaluation under the plan is unpublished as of
2026-12-02, so no actual values or assessments are connected; every
assessment is not_assessable. The well-being indicators (ten in
total) are a separate subjective-indicator framework and are not
registered as policy indicators.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "toyama-prefecture"
MID = "jp-local-160008"
PREFIX = "jp-local-160008-project-2025-"
SRC_PORTAL = "toyama-pref-plan-portal"
SRC_BOOK = "toyama-pref-plan-booklet"
SRC_RELEASE = "toyama-pref-plan-release"
PILLAR1 = "政策の柱1「未来に向けた人づくり」"
PILLAR2 = "政策の柱2「新しい社会経済システムの構築」"

EXPECTED = [
    ("children-and-childcare", "こども・子育て", "childcare", PILLAR1, 6),
    ("education", "教育", "education", PILLAR1, 5),
    ("culture-and-sports", "文化・スポーツ", "culture", PILLAR1, 3),
    ("health-medical-welfare", "健康・医療・福祉", "health", PILLAR1, 7),
    ("startup", "スタートアップ", "industry", PILLAR1, 3),
    ("talent-and-coexistence", "人材活躍・共生", "employment", PILLAR1, 5),
    ("infrastructure-and-resilience", "インフラ・県土強靭化", "infrastructure", PILLAR2, 6),
    ("community-and-transport", "まちづくり・交通", "transport", PILLAR2, 2),
    ("agriculture-forestry-fisheries", "農林水産", "agriculture", PILLAR2, 3),
    ("industry-and-gx", "産業・GX", "industry", PILLAR2, 3),
    ("tourism", "観光", "tourism", PILLAR2, 3),
    ("environment", "環境", "environment", PILLAR2, 5),
]


TERM_PREFIX = "jp-local-160008-executive-2024-11-09-promise-"
# Stage 3 (governor promises from the 2024 election bulletin)
# linked six promises to eight policy fields bidirectionally;
# the remaining four fields have no bulletin counterpart.
EXPECTED_PROMISE_LINKS = {
    "children-and-childcare": [TERM_PREFIX + "001"],
    "education": [TERM_PREFIX + "002"],
    "culture-and-sports": [],
    "health-medical-welfare": [TERM_PREFIX + "003"],
    "startup": [],
    "talent-and-coexistence": [TERM_PREFIX + "003"],
    "infrastructure-and-resilience": [TERM_PREFIX + "004"],
    "community-and-transport": [TERM_PREFIX + "005"],
    "agriculture-forestry-fisheries": [TERM_PREFIX + "006"],
    "industry-and-gx": [],
    "tourism": [],
    "environment": [TERM_PREFIX + "006"],
}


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
        ROOT / "data" / "catalog" / "toyama_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {SRC_PORTAL, SRC_BOOK, SRC_RELEASE}
    for record in records.values():
        assert record["municipality_key"] == "toyama-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PORTAL]["url"].endswith("kj00002168/index.html")
    assert records[SRC_BOOK]["url"].endswith("toyamakensogokeikaku_2.pdf")
    # The plan book is the same file stage 1 recorded in the finance
    # source catalog (toyama-pref-plan-document).
    assert "64f1bebfdaecce9b510fb8612bdcc43f57ea00bc8606b222a2b82db8b9dee20c" in (
        records[SRC_BOOK]["notes"]
    )


def test_plan_review_covers_stage2() -> None:
    review = load_json(PKG / "plan_review.json")
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    joined = " ".join(r["statement"] for r in review["records"])
    assert "12の政策分野" in joined
    assert "政策評価" in joined
    assert "Stage 2 complete" in review["next_action"]
    assert "Issue #1227" in review["quality_boundary"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "段階2では、この12の政策分野を登録単位として全件登録した" in (
        structure["statement"]
    )
    assert "政策指標51件" in structure["review_note"]


def test_projects_register_all_12_policy_fields() -> None:
    items = projects()
    assert len(items) == 12
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t, *_ in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2025
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == EXPECTED[i][3]
        assert p["series_id"] == (
            f"jp-local-160008-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [SRC_PORTAL, SRC_BOOK]
        assert len(p["kpis"]) == EXPECTED[i][4]
        # Policy-field amounts are not published; the single budget
        # record documents the gap instead of inventing a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2025
        assert "政策分野単位の予算額・決算額を公表していない" in record["note"]
        # The first policy evaluation under the plan is unpublished,
        # so no official evaluation is connected yet.
        assert p["official_evaluation"] is None
        assert p["responsible_department"] is None
        assert p["target_population"] is None
        # Governor promises were registered at stage 3 and linked
        # bidirectionally (see the stage-3 test).
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS[EXPECTED[i][0]]


def test_kpis_register_all_51_printed_outcome_goals() -> None:
    items = kpis()
    assert len(items) == 51
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 51
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        # The first policy evaluation is unpublished, so nothing is
        # assessed and no actuals are connected.
        assert k["assessment"] == "not_assessable"
        assert k["actuals"] == []
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_BOOK]
        assert k["baseline"]["status"] == "available"
        assert k["baseline"]["value"] is not None
        # The plan book prints no reference year for current values.
        assert k["baseline"]["period"] == "現状値"
        assert k["baseline"]["source_ids"] == [SRC_BOOK]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        assert k["target"]["period"] == "2029年度"
        assert k["target"]["source_ids"] == [SRC_BOOK]
        assert "初回の政策評価は2026年12月2日時点で未公表" in k["definition"]
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][4] + 1)
        )


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    happy_e = by_id[PREFIX + "children-and-childcare-kpi-no01"]
    assert happy_e["name"] == "普段の生活の中で、幸せな気持ちになることがある割合（小学6年生）"
    assert happy_e["baseline"]["value"] == 91.0
    # The target is printed as text and registered as printed.
    assert happy_e["target"]["value"] == "100%に近づける"
    happy_j = by_id[PREFIX + "children-and-childcare-kpi-no02"]
    assert happy_j["baseline"]["value"] == 90.6
    waiting = by_id[PREFIX + "children-and-childcare-kpi-no04"]
    assert waiting["name"] == "放課後児童クラブの待機児童数"
    assert waiting["baseline"]["value"] == 102
    assert waiting["target"]["value"] == 0
    assert waiting["direction"] == "decrease"

    internship = by_id[PREFIX + "education-kpi-no03"]
    assert internship["name"] == "インターンシップ体験率"
    assert internship["baseline"]["value"] == 62.5
    assert internship["target"]["value"] == 90

    visitors = by_id[PREFIX + "culture-and-sports-kpi-no01"]
    assert visitors["baseline"]["value"] == 703082
    assert visitors["target"]["value"] == "80万人"
    pride = by_id[PREFIX + "culture-and-sports-kpi-no02"]
    assert pride["baseline"]["value"] == 21.1
    assert pride["target"]["value"] == 80

    life_m = by_id[PREFIX + "health-medical-welfare-kpi-no02"]
    assert life_m["name"] == "健康寿命（男性）"
    assert life_m["baseline"]["value"] == 72.06
    assert life_m["target"]["value"] == "平均寿命の増加を上回る増加"
    life_f = by_id[PREFIX + "health-medical-welfare-kpi-no03"]
    assert life_f["baseline"]["value"] == 75.63
    cancer_m = by_id[PREFIX + "health-medical-welfare-kpi-no04"]
    assert cancer_m["baseline"]["value"] == 74.6
    assert cancer_m["target"]["value"] == "減少"
    assert cancer_m["direction"] == "decrease"

    startups = by_id[PREFIX + "startup-kpi-no02"]
    assert startups["baseline"]["value"] == 28
    assert startups["target"]["value"] == 56
    participants = by_id[PREFIX + "startup-kpi-no01"]
    assert participants["target"]["value"] == 800
    assert "5年間の累計" in participants["definition"]

    equality = by_id[PREFIX + "talent-and-coexistence-kpi-no01"]
    assert equality["name"] == "男女の地位の平等感（職場）"
    assert equality["baseline"]["value"] == 26.9
    assert equality["target"]["value"] == 80

    disaster = by_id[PREFIX + "infrastructure-and-resilience-kpi-no01"]
    assert disaster["baseline"]["value"] == 44
    assert disaster["target"]["value"] == 1200
    accidents = by_id[PREFIX + "infrastructure-and-resilience-kpi-no05"]
    assert accidents["baseline"]["value"] == 1858
    assert accidents["target"]["value"] == "1,858件以下"
    deaths = by_id[PREFIX + "infrastructure-and-resilience-kpi-no06"]
    assert deaths["target"]["value"] == "22人以下"

    transit = by_id[PREFIX + "community-and-transport-kpi-no02"]
    assert transit["baseline"]["value"] == 43.7
    assert transit["target"]["value"] == "50回以上"

    farm = by_id[PREFIX + "agriculture-forestry-fisheries-kpi-no01"]
    assert farm["baseline"]["value"] == 71.0
    assert farm["target"]["value"] == 77
    experience = by_id[PREFIX + "agriculture-forestry-fisheries-kpi-no03"]
    assert experience["baseline"]["value"] == 79554
    assert experience["target"]["value"] == "10万人"

    locations = by_id[PREFIX + "industry-and-gx-kpi-no02"]
    assert locations["baseline"]["value"] == 53
    assert locations["target"]["value"] == "68件以上"

    spending = by_id[PREFIX + "tourism-kpi-no01"]
    assert spending["baseline"]["value"] == 1815
    assert spending["target"]["value"] == 2250
    assert spending["unit"] == "億円"

    air = by_id[PREFIX + "environment-kpi-no04"]
    assert air["baseline"]["value"] == 100
    assert air["target"]["value"] == 100
    assert air["direction"] == "maintain"
    water = by_id[PREFIX + "environment-kpi-no05"]
    assert water["baseline"]["value"] == 96
    assert water["target"]["value"] == 100


def test_embedded_kpis_match_detailed_kpis() -> None:
    detailed = {k["id"]: k for k in kpis()}
    for p in projects():
        for embedded in p["kpis"]:
            matches = [
                k for k in detailed.values()
                if k["project_id"] == p["id"] and k["name"] == embedded["name"]
            ]
            assert len(matches) == 1, (p["id"], embedded["name"])
            k = matches[0]
            assert embedded["unit"] == k["unit"]
            assert embedded["baseline"] == k["baseline"]["value"]
            assert embedded["target"] == k["target"]["value"]
            assert embedded["actual"] is None
            assert embedded["assessment"] == "not_assessable"


def test_selection_catalog_covers_population() -> None:
    catalog = load_json(
        ROOT
        / "data"
        / "catalog"
        / "toyama_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1227
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 12
    assert catalog["population"]["fiscal_year"] == 2025
    assert len(catalog["selections"]) == 12
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["area_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 12
    project_ids = {p["id"] for p in projects()}
    for packet in items:
        assert packet["subject_type"] == "project"
        assert packet["subject_id"] in project_ids
        assert packet["id"] == f"evidence-{packet['subject_id']}"
        assert packet["review_status"] == "reviewed"
        fields = {c["field"] for c in packet["claims"]}
        assert fields == {
            "registration_unit",
            "official_title",
            "selection",
            "purpose",
            "responsible_department",
            "budget_records",
            "official_evaluation",
            "kpis",
            "review_basis",
        }
        assert packet["open_questions"]
        joined = " ".join(c["statement"] for c in packet["claims"])
        assert "政策分野" in joined
        assert "未公表" in joined
        review_basis = next(
            c for c in packet["claims"] if c["field"] == "review_basis"
        )
        assert "所有者本人のレビューではない" in review_basis["statement"]
