"""Issue #1265: Nagano Prefecture stage 2 (plan measures / KPIs).

The registration unit is the thirty-four measures of Part 4,
"Comprehensive Development of Measures", of the Shiawase
Shinshu Sozo Plan 3.0 (the prefecture's comprehensive
five-year plan, FY2023-FY2027), grouped under five policy
pillars and twenty measure groups. Each measure prints an
achievement-target table, and the prefecture itself counts
the framework as "40 major targets, 128 measure achievement
targets"; the prefecture also publishes progress for these
indicators in its policy evaluation, so the measures are the
unit that matches both the plan's official structure and the
official evaluation's publication unit. The 128 count is the
listing-based count of the plan appendix's target list: 127
unique indicators plus the renewable-energy output indicator
listed under two measures (registered under both). The
digital-training enrolment indicator re-listed under measure
3-1-2 is marked as a re-listing in the evaluation materials
and is registered only under its primary measure (2-1-3).
The eight New-Era Creation Projects are cross-measure
projects with no target tables of their own, and the plan's
basic goal is a plan-wide goal, so neither is a registration
unit. Composite indicators printed as one indicator are
registered as printed, not split into components.

FY2025 actual values and the prefecture's own progress
categories are registered from the FY2026 policy evaluation
(published September 2026). Across the summary table's 136
sub-units the official aggregate is A58, B12, C34, D28 and 4
without judgement (major targets: A20, B4, C13, D7 over 44
sub-units); the extraction used here reproduces both
aggregates exactly. The categories are converted as
A=mostly_achieved, B=in_progress, C=partially_achieved,
D=not_achieved and no-judgement=not_assessable, documented in
every KPI definition; they are not the site's own evaluation.
For the three composite indicators whose components fall in
different categories, the slowest component's category is
adopted and documented.

On 27 March 2026 the prefecture revised seven targets in
line with individual plans; the revised values are
registered as the targets, with the originally printed
values and the revision documented per KPI. Where the
evaluation's retroactively revised baselines differ from the
plan book, the plan book values are registered and the
differences documented.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nagano-prefecture"
MID = "jp-local-200000"
PREFIX = "jp-local-200000-project-2023-"
SRC_PORTAL = "nagano-pref-plan3-portal"
SRC_POINT = "nagano-pref-plan3-point"
SRC_BOOK4 = "nagano-pref-plan3-part4"
SRC_APX = "nagano-pref-plan3-appendix"
SRC_EVAL_OV = "nagano-pref-r8-evaluation-overview"
SRC_EVAL = "nagano-pref-r8-evaluation-detail"
SRC_REV = "nagano-pref-plan3-target-revision"
P1 = "持続可能で安定した暮らしを守る"
P2 = "創造的で強靱な産業の発展を支援する"
P3 = "快適でゆとりのある社会生活を創造する"
P4 = "誰にでも居場所と出番がある社会をつくる"
P5 = "誰もが主体的に学ぶことができる環境をつくる"

EXPECTED = [
    (
        "decarbonization",
        "持続可能な脱炭素社会の創出",
        "environment",
        "持続可能で安定した暮らしを守る／"
        "地球環境を保全する", 5,
    ),
    (
        "nature-coexistence",
        "人と自然が共生する社会の実現",
        "environment",
        "持続可能で安定した暮らしを守る／"
        "地球環境を保全する", 2,
    ),
    (
        "living-environment",
        "良好な生活環境保全の推進",
        "environment",
        "持続可能で安定した暮らしを守る／"
        "地球環境を保全する", 4,
    ),
    (
        "disaster-resilience",
        "災害に強い県づくりの推進",
        "disaster_prevention",
        "持続可能で安定した暮らしを守る／"
        "災害に強い県づくりを推進する", 8,
    ),
    (
        "infrastructure-maintenance",
        "社会的なインフラの維持・発展",
        "infrastructure",
        "持続可能で安定した暮らしを守る／"
        "社会的なインフラの維持・発展を図る", 3,
    ),
    (
        "public-transport",
        "公共交通の充実をはじめ移動の利便性・快適性の向上",
        "transport",
        "持続可能で安定した暮らしを守る／"
        "公共交通の充実をはじめ移動の利便性・快適性を向上する", 2,
    ),
    (
        "health-promotion",
        "健康づくりの推進",
        "health",
        "持続可能で安定した暮らしを守る／"
        "健康づくり支援と医療・介護サービスの充実を図る", 4,
    ),
    (
        "medical-care-system",
        "充実した医療・介護提供体制の構築",
        "health",
        "持続可能で安定した暮らしを守る／"
        "健康づくり支援と医療・介護サービスの充実を図る", 6,
    ),
    (
        "public-safety",
        "県民生活の安全確保",
        "safety",
        "持続可能で安定した暮らしを守る／"
        "県民生活の安全を確保する", 5,
    ),
    (
        "growth-industries",
        "成長産業の創出・振興",
        "industry",
        "創造的で強靱な産業の発展を支援する／"
        "産業の生産性と県民所得の向上を図る", 12,
    ),
    (
        "earning-power-brand",
        "稼ぐ力とブランド力の向上",
        "industry",
        "創造的で強靱な産業の発展を支援する／"
        "産業の生産性と県民所得の向上を図る", 4,
    ),
    (
        "industrial-human-resources",
        "産業人材の育成・確保",
        "employment",
        "創造的で強靱な産業の発展を支援する／"
        "産業の生産性と県民所得の向上を図る", 4,
    ),
    (
        "circular-economy",
        "循環経済への転換の挑戦",
        "environment",
        "創造的で強靱な産業の発展を支援する／"
        "人や社会に配慮した環境再生的で分配的な経済を実現する", 3,
    ),
    (
        "local-economic-circulation",
        "地域内経済循環の推進",
        "industry",
        "創造的で強靱な産業の発展を支援する／"
        "人や社会に配慮した環境再生的で分配的な経済を実現する", 3,
    ),
    (
        "construction-workforce",
        "地域の建設業等における担い手の確保の推進",
        "industry",
        "創造的で強靱な産業の発展を支援する／"
        "地域に根差した産業を活性化させる", 2,
    ),
    (
        "service-industry-vitality",
        "サービス産業等の活力向上",
        "industry",
        "創造的で強靱な産業の発展を支援する／"
        "地域に根差した産業を活性化させる", 2,
    ),
    (
        "attractive-spaces",
        "地域の特徴と自然の恵みを生かした快適で魅力ある空間づくりの推進",
        "environment",
        "快適でゆとりのある社会生活を創造する／"
        "住む人も訪れる人も快適な空間をつくる", 3,
    ),
    (
        "digital-living",
        "デジタルの力を活用した便利で快適な暮らしの実現",
        "digital",
        "快適でゆとりのある社会生活を創造する／"
        "住む人も訪れる人も快適な空間をつくる", 2,
    ),
    (
        "regional-vitality",
        "地域活力の維持・発展",
        "other",
        "快適でゆとりのある社会生活を創造する／"
        "住む人も訪れる人も快適な空間をつくる", 5,
    ),
    (
        "wide-area-exchange",
        "本州中央部広域交流圏の形成",
        "transport",
        "快適でゆとりのある社会生活を創造する／"
        "住む人も訪れる人も快適な空間をつくる", 1,
    ),
    (
        "migration-exchange",
        "移住・交流・多様なかかわりの展開",
        "other",
        "快適でゆとりのある社会生活を創造する／"
        "住む人も訪れる人も快適な空間をつくる", 4,
    ),
    (
        "mountain-tourism",
        "世界水準の山岳高原観光地づくりの推進",
        "tourism",
        "快適でゆとりのある社会生活を創造する／"
        "住む人も訪れる人も快適な空間をつくる", 3,
    ),
    (
        "culture-arts",
        "文化芸術の振興と文化芸術の力の様々な分野への活用",
        "culture",
        "快適でゆとりのある社会生活を創造する／"
        "文化、スポーツの振興などゆとりある暮らしを創造する", 2,
    ),
    (
        "sports-promotion",
        "「信州やまなみ国スポ・全障スポ」の開催を契機としたスポーツ振興の推進",
        "sports",
        "快適でゆとりのある社会生活を創造する／"
        "文化、スポーツの振興などゆとりある暮らしを創造する", 4,
    ),
    (
        "marriage-childrearing",
        "若者の結婚・出産・子育ての希望実現",
        "childcare",
        "誰にでも居場所と出番がある社会をつくる／"
        "子どもや若者の幸福追求を最大限支援する", 5,
    ),
    (
        "children-youth-dreams",
        "子ども・若者が夢を持てる社会の創造",
        "childcare",
        "誰にでも居場所と出番がある社会をつくる／"
        "子どもや若者の幸福追求を最大限支援する", 3,
    ),
    (
        "fair-society",
        "年齢、性別、国籍、障がいの有無や経済状況等が障壁とならない公正な社会の創出",
        "welfare",
        "誰にでも居場所と出番がある社会をつくる／"
        "年齢、性別、国籍、障がいの有無や経済状況等が障壁とならない公正な社会をつくる", 2,
    ),
    (
        "work-style-reform",
        "働き方改革の推進と就労支援の強化",
        "employment",
        "誰にでも居場所と出番がある社会をつくる／"
        "働き方改革を推進し、就労支援を強化する", 3,
    ),
    (
        "women-empowerment",
        "女性が自分らしく輝ける環境づくり",
        "employment",
        "誰にでも居場所と出番がある社会をつくる／"
        "女性が自分らしく輝ける環境をつくる", 3,
    ),
    (
        "senior-participation",
        "高齢者の活躍の支援",
        "welfare",
        "誰にでも居場所と出番がある社会をつくる／"
        "高齢者の活躍を支援する", 3,
    ),
    (
        "self-directed-learning",
        "一人ひとりが自分にとっての幸せを実現できる学びの推進",
        "education",
        "誰もが主体的に学ぶことができる環境をつくる／"
        "一人ひとりが自分にとっての幸せを実現できる学びを推進する", 7,
    ),
    (
        "inclusive-learning",
        "一人の子どもも取り残されない「多様性を包み込む」学びの環境の創出",
        "education",
        "誰もが主体的に学ぶことができる環境をつくる／"
        "一人の子どもも取り残されない「多様性を包み込む」学びの環境をつくる", 4,
    ),
    (
        "higher-education",
        "高等教育の振興による地域の中核となる人材の育成",
        "education",
        "誰もが主体的に学ぶことができる環境をつくる／"
        "高等教育の振興により地域の中核となる人材を育成する", 3,
    ),
    (
        "lifelong-learning",
        "学びの共創による地域づくりの推進と生涯を通じた多様な学びの創造",
        "education",
        "誰もが主体的に学ぶことができる環境をつくる／"
        "学びの共創による地域づくりを推進し、生涯を通じた多様な学びを創造する", 2,
    ),
]

# Governor promises were registered at stage 3 (Issue #1265) and
# linked bidirectionally to nineteen of the thirty-four measures
# (twenty-one pairs); the stage-3 test pins the promise side.
_TERM = "jp-local-200000-executive-2026-09-01"
EXPECTED_PROMISE_LINKS = {
    "decarbonization": [f"{_TERM}-promise-006"],
    "nature-coexistence": [f"{_TERM}-promise-005", f"{_TERM}-promise-006"],
    "disaster-resilience": [f"{_TERM}-promise-004"],
    "public-transport": [f"{_TERM}-promise-004"],
    "medical-care-system": [f"{_TERM}-promise-004"],
    "growth-industries": [f"{_TERM}-promise-002", f"{_TERM}-promise-005"],
    "earning-power-brand": [f"{_TERM}-promise-002"],
    "industrial-human-resources": [f"{_TERM}-promise-002"],
    "regional-vitality": [f"{_TERM}-promise-005"],
    "mountain-tourism": [f"{_TERM}-promise-007"],
    "culture-arts": [f"{_TERM}-promise-007"],
    "sports-promotion": [f"{_TERM}-promise-007"],
    "fair-society": [f"{_TERM}-promise-003"],
    "women-empowerment": [f"{_TERM}-promise-003"],
    "senior-participation": [f"{_TERM}-promise-003"],
    "children-youth-dreams": [f"{_TERM}-promise-003"],
    "self-directed-learning": [f"{_TERM}-promise-001"],
    "inclusive-learning": [f"{_TERM}-promise-001"],
    "lifelong-learning": [f"{_TERM}-promise-001"],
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
        ROOT / "data" / "catalog" / "nagano_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {
        SRC_PORTAL, SRC_POINT, SRC_BOOK4, SRC_APX,
        SRC_EVAL_OV, SRC_EVAL, SRC_REV,
    }
    for record in records.values():
        assert record["municipality_key"] == "nagano-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PORTAL]["url"].endswith("keikaku_kouhyou_20230324.html")
    assert records[SRC_POINT]["url"].endswith("20_point.pdf")
    assert "f2dd22f25fb292102ab897159ac9c32f84c2b18a72c3dc617a2d6f2741f2c58e" in (
        records[SRC_POINT]["notes"]
    )
    assert records[SRC_BOOK4]["url"].endswith("04_4hen.pdf")
    assert "00249c8355d56b396ef21111bab43495702adeb7d3c62906297080eb8dbdaee6" in (
        records[SRC_BOOK4]["notes"]
    )
    assert records[SRC_APX]["url"].endswith("08_huzoku.pdf")
    assert records[SRC_EVAL]["url"].endswith(
        "2_r8seisakuhyoka_sesakunosougoutekitenkai.pdf"
    )
    assert records[SRC_REV]["url"].endswith("20260327houkoku7.pdf")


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
    assert "Issue #1265" in review["quality_boundary"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "段階2では、この34の施策を登録単位として全件登録し" in (
        structure["statement"]
    )
    assert "施策達成目標128" in structure["statement"]
    assert "達成目標128件（主要目標40を含む）" in structure["review_note"]


def test_projects_register_all_34_measures() -> None:
    items = projects()
    assert len(items) == 34
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t, *_ in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2023
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == EXPECTED[i][3]
        assert p["series_id"] == (
            f"jp-local-200000-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [SRC_PORTAL, SRC_BOOK4, SRC_APX, SRC_EVAL]
        assert len(p["kpis"]) == EXPECTED[i][4]
        # Measure-level amounts are not published; the single
        # budget record documents the gap instead of inventing
        # a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2023
        assert "施策単位の予算額・決算額を公表していない" in record["note"]
        # The prefecture publishes progress categories per KPI,
        # not a per-measure rating, so the direction stays null.
        assert p["official_evaluation"] is not None
        assert p["official_evaluation"]["direction"] is None
        assert p["official_evaluation"]["rating"] is None
        assert "進捗区分" in p["official_evaluation"]["note"]
        assert p["responsible_department"] is None
        # Governor promises were registered at stage 3 and linked
        # bidirectionally (see EXPECTED_PROMISE_LINKS).
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            EXPECTED[i][0], []
        )


def test_kpis_register_all_128_plan_kpis() -> None:
    items = kpis()
    assert len(items) == 128
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 128
    # The converted categories reconcile with the prefecture's
    # own published aggregates: the summary table's 136
    # sub-units (A58/B12/C34/D28/no-judgement 4) merge into the
    # 128 registered KPIs as below.
    assert Counter(k["assessment"] for k in items) == Counter({
        "mostly_achieved": 50,
        "in_progress": 12,
        "partially_achieved": 35,
        "not_achieved": 28,
        "not_assessable": 3,
    })
    # Major targets (stars): 40 unique indicators, with the
    # renewable-energy indicator registered under two measures.
    stars = [k for k in items if "主要目標（★）である" in k["definition"]]
    assert len(stars) == 41
    assert len({k["name"] for k in stars}) == 40
    # Seven targets carry the 27 March 2026 revision source.
    revised = [
        k for k in items if SRC_REV in k["target"]["source_ids"]
    ]
    assert len(revised) == 7
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_BOOK4, SRC_EVAL]
        assert k["baseline"]["source_ids"] == [SRC_BOOK4]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        if SRC_REV in k["target"]["source_ids"]:
            assert k["target"]["source_ids"] == [SRC_BOOK4, SRC_REV]
        else:
            assert k["target"]["source_ids"] == [SRC_BOOK4]
        # The assessment is a documented conversion of the
        # prefecture's own progress categories.
        assert "本サイト独自の評価ではない" in k["definition"]
        assert "Ａ＝mostly_achieved" in k["definition"]
        # Baselines the plan does not print are explicit gaps.
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        assert len(k["actuals"]) == 1
        actual = k["actuals"][0]
        assert actual["source_ids"] == [SRC_EVAL]
        if actual["status"] == "not_published":
            assert actual["value"] is None
            assert k["assessment"] == "not_assessable"
        else:
            assert actual["status"] == "available"
            assert actual["value"] is not None
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    assert sum(
        1 for k in items if k["baseline"]["status"] == "not_published"
    ) == 5
    assert sum(
        1 for k in items if k["actuals"][0]["status"] == "not_published"
    ) == 3
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][4] + 1)
        )


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    # The plan book baseline is registered; the evaluation's
    # retroactively revised baseline is documented.
    ghg = by_id[PREFIX + "decarbonization-kpi-no01"]
    assert ghg["baseline"]["value"] == 14572
    assert ghg["actuals"][0]["value"] == 13708
    assert "14,379" in ghg["definition"]
    assert ghg["assessment"] == "partially_achieved"

    zeh = by_id[PREFIX + "decarbonization-kpi-no04"]
    assert zeh["baseline"]["status"] == "not_published"
    assert zeh["baseline"]["value"] is None
    assert zeh["actuals"][0]["value"] == 71.1

    # The renewable-energy indicator is registered under both
    # measures that list it, as in the plan.
    renewable = [
        k for k in kpis() if k["name"] == "再生可能エネルギー生産量"
    ]
    assert len(renewable) == 2
    assert {k["project_id"] for k in renewable} == {
        PREFIX + "decarbonization",
        PREFIX + "local-economic-circulation",
    }

    # Revised target (waste per capita): revised value and
    # period registered, original documented.
    waste = by_id[PREFIX + "living-environment-kpi-no04"]
    assert waste["target"]["value"] == 757
    assert waste["target"]["period"] == "2026年度"
    assert waste["target"]["source_ids"] == [SRC_BOOK4, SRC_REV]
    assert "790グラム" in waste["definition"]

    # The individual evacuation-plan rate reached 100 percent.
    evac = by_id[PREFIX + "disaster-resilience-kpi-no07"]
    assert evac["actuals"][0]["value"] == "100.0％（77市町村）"
    assert evac["assessment"] == "mostly_achieved"

    # Health expectancy is tracked by national rank in the
    # evaluation; both sexes reached rank 1.
    health = by_id[PREFIX + "health-promotion-kpi-no01"]
    assert health["actuals"][0]["value"] == "男性 全国1位・女性 全国1位"
    assert health["assessment"] == "mostly_achieved"
    lifespan = by_id[PREFIX + "health-promotion-kpi-no02"]
    assert lifespan["actuals"][0]["status"] == "not_published"
    assert lifespan["assessment"] == "not_assessable"

    # The airport indicator is published in thousands.
    airport = by_id[PREFIX + "wide-area-exchange-kpi-no01"]
    assert airport["unit"] == "千人"
    assert airport["baseline"]["value"] == 130
    assert airport["target"]["value"] == 267
    assert airport["actuals"][0]["value"] == 249

    # Tourism targets are the revised (March 2026) values; the
    # baselines are the COVID-depressed 2021 values.
    tourism = by_id[PREFIX + "mountain-tourism-kpi-no01"]
    assert tourism["baseline"]["value"] == 5154
    assert tourism["baseline"]["period"] == "2021年"
    assert tourism["target"]["value"] == 11500
    assert tourism["actuals"][0]["value"] == 10866
    inbound = by_id[PREFIX + "mountain-tourism-kpi-no02"]
    assert inbound["baseline"]["value"] == 0
    assert inbound["target"]["value"] == 1750
    assert inbound["assessment"] == "in_progress"

    # Child cafes: components split A/C, slowest adopted.
    cafes = by_id[PREFIX + "children-youth-dreams-kpi-no01"]
    assert cafes["baseline"]["value"] == "159か所・46市町村"
    assert cafes["actuals"][0]["value"] == "242か所・57市町村"
    assert cafes["assessment"] == "partially_achieved"
    assert "最も進捗が遅れている構成要素" in cafes["definition"]

    # Male childcare leave moved to the revised 64.4 percent.
    leave = by_id[PREFIX + "marriage-childrearing-kpi-no05"]
    assert leave["target"]["value"] == 64.4
    assert leave["actuals"][0]["value"] == 50.6
    assert leave["assessment"] == "in_progress"

    # The Arts Council baseline discrepancy is documented; the
    # plan book value is registered.
    arts = by_id[PREFIX + "culture-arts-kpi-no02"]
    assert arts["baseline"]["value"] == 165
    assert arts["actuals"][0]["value"] == 305
    assert "197団体" in arts["definition"]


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
            assert embedded["assessment"] == k["assessment"]
            actual = k["actuals"][0]
            if actual["status"] == "available":
                assert embedded["actual"] == actual["value"]
            else:
                assert embedded["actual"] is None


def test_selection_catalog_covers_population() -> None:
    catalog = load_json(
        ROOT
        / "data"
        / "catalog"
        / "nagano_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1265
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 34
    assert catalog["population"]["fiscal_year"] == 2023
    assert "128件" in catalog["population"]["description"]
    assert len(catalog["selections"]) == 34
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["policy_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 34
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
        assert "34施策" in joined
        assert "128件" in joined
