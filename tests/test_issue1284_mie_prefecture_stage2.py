"""Issue #1284: Mie Prefecture stage 2 (plan measures / KPIs).

The registration unit is the fifty-six measures of Chapter 3
of the Mie Genki Plan (the mid-term strategic plan for
FY2022-FY2026, adopted together with the long-term vision
"Kyojin-na Umashikuni Vision Mie" in October 2022), grouped
under sixteen policies and the vision's four basic
directions. The "seven challenges" of Chapter 2 are
cross-cutting themes with no KPI tables of their own and are
not registration units. Composite indicators printed as one
indicator are registered as printed, not split.

The plan book's per-measure KPI tables print 198 indicators
in total (the footnote line in measure 7-2's table is not an
indicator). FY2025 actual values and the prefecture's own
evaluations are registered from the FY2026 prefectural
report (Reiwa 8 Kensei Report): the committee-draft full
text as corrected by the prefecture's official change sheet
and errata notice (three indicators), the formal edition
being published in instalments. Every KPI rating was also
reconciled with the report's official summary list; all 198
agreed. The prefecture's grades are converted as
a=achieved, b=mostly_achieved, c=partially_achieved,
d=not_achieved and undetermined=not_assessable, documented
in every KPI definition; they are not the site's own
evaluation. The prefecture sets annual targets in each
year's report; for 32 KPIs the current FY2026 target differs
from the plan book's printed target, and the current
official value is registered with both values documented.
Where the report's baseline column differs from the plan
book, the plan book value is registered and the difference
documented.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "mie-prefecture"
MID = "jp-local-240001"
PREFIX = "jp-local-240001-project-2022-"
TERM_ID = "jp-local-240001-executive-2025-09-13"

# Stage 3 (Issue #1284) linked the governor's eight bulletin
# promises to twenty-five of the fifty-six measures (twenty-
# eight pairs), inferred from the item and measure wording;
# the remaining thirty-one measures have no bulletin
# counterpart. Item 8 (the round-table dialogues) has no
# corresponding measure and stays unlinked.
EXPECTED_PROMISE_LINKS = {
    PREFIX + "disaster-response-capacity": [f"{TERM_ID}-promise-001"],
    PREFIX + "community-disaster-resilience": [f"{TERM_ID}-promise-001"],
    PREFIX + "regional-medical-system": [f"{TERM_ID}-promise-001"],
    PREFIX + "long-term-care-foundation": [f"{TERM_ID}-promise-001"],
    PREFIX + "health-promotion": [
        f"{TERM_ID}-promise-001",
        f"{TERM_ID}-promise-006",
    ],
    PREFIX + "child-rich-environment": [f"{TERM_ID}-promise-002"],
    PREFIX + "early-childhood-education-care": [f"{TERM_ID}-promise-002"],
    PREFIX + "agriculture-promotion": [
        f"{TERM_ID}-promise-002",
        f"{TERM_ID}-promise-003",
    ],
    PREFIX + "bullying-free-learning": [f"{TERM_ID}-promise-002"],
    PREFIX + "secure-learning-for-all": [f"{TERM_ID}-promise-002"],
    PREFIX + "sme-promotion": [f"{TERM_ID}-promise-003"],
    PREFIX + "decarbonized-society": [f"{TERM_ID}-promise-003"],
    PREFIX + "fisheries-promotion": [f"{TERM_ID}-promise-003"],
    PREFIX + "strategic-tourism-attraction": [f"{TERM_ID}-promise-004"],
    PREFIX + "sustainable-tourism-destinations": [f"{TERM_ID}-promise-004"],
    PREFIX + "public-transport": [
        f"{TERM_ID}-promise-004",
        f"{TERM_ID}-promise-005",
    ],
    PREFIX + "disaster-resilient-land": [f"{TERM_ID}-promise-005"],
    PREFIX + "roads-ports-infrastructure": [f"{TERM_ID}-promise-005"],
    PREFIX + "human-rights-society": [f"{TERM_ID}-promise-006"],
    PREFIX + "culture-lifelong-learning": [f"{TERM_ID}-promise-006"],
    PREFIX + "community-and-para-sports": [f"{TERM_ID}-promise-006"],
    PREFIX + "competitive-sports": [f"{TERM_ID}-promise-006"],
    PREFIX + "diversity-womens-advancement": [f"{TERM_ID}-promise-007"],
    PREFIX + "migration-promotion": [f"{TERM_ID}-promise-007"],
    PREFIX
    + "municipal-collaboration-regional-revitalization": [
        f"{TERM_ID}-promise-007"
    ],
}

SRC_PAGE = "mie-pref-plan-page"
SRC_VISION = "mie-pref-vision-document"
SRC_PLAN = "mie-pref-genki-plan-document"
SRC_REPORT_PAGE = "mie-pref-kensei-report-2026-page"
SRC_REPORT = "mie-pref-kensei-report-2026-draft"
SRC_CHANGES = "mie-pref-kensei-report-2026-changes"
SRC_ERRATA = "mie-pref-kensei-report-2026-errata"

EXPECTED = [
    (
        "disaster-response-capacity",
        "災害対応力の充実・強化",
        "disaster_prevention",
        "I 安全・安心の確保／"
        "政策1 防災・減災、県土の強靱化", 4,
    ),
    (
        "community-disaster-resilience",
        "地域防災力の向上",
        "disaster_prevention",
        "I 安全・安心の確保／"
        "政策1 防災・減災、県土の強靱化", 4,
    ),
    (
        "disaster-resilient-land",
        "災害に強い県土づくり",
        "disaster_prevention",
        "I 安全・安心の確保／"
        "政策1 防災・減災、県土の強靱化", 6,
    ),
    (
        "regional-medical-system",
        "地域医療提供体制の確保",
        "health",
        "I 安全・安心の確保／"
        "政策2 医療・介護・健康", 7,
    ),
    (
        "infectious-disease-control",
        "感染症対策の推進",
        "health",
        "I 安全・安心の確保／"
        "政策2 医療・介護・健康", 3,
    ),
    (
        "long-term-care-foundation",
        "介護の基盤整備と人材確保",
        "health",
        "I 安全・安心の確保／"
        "政策2 医療・介護・健康", 3,
    ),
    (
        "health-promotion",
        "健康づくりの推進",
        "health",
        "I 安全・安心の確保／"
        "政策2 医療・介護・健康", 3,
    ),
    (
        "crime-safe-community",
        "犯罪に強いまちづくり",
        "safety",
        "I 安全・安心の確保／"
        "政策3 暮らしの安全", 4,
    ),
    (
        "traffic-safety",
        "交通安全対策の推進",
        "safety",
        "I 安全・安心の確保／"
        "政策3 暮らしの安全", 3,
    ),
    (
        "consumer-safety",
        "消費生活の安全確保",
        "safety",
        "I 安全・安心の確保／"
        "政策3 暮らしの安全", 3,
    ),
    (
        "food-safety-hygiene",
        "食の安全・安心と暮らしの衛生の確保",
        "safety",
        "I 安全・安心の確保／"
        "政策3 暮らしの安全", 4,
    ),
    (
        "decarbonized-society",
        "脱炭素社会の実現",
        "environment",
        "I 安全・安心の確保／"
        "政策4 環境", 3,
    ),
    (
        "circular-society",
        "循環型社会の構築",
        "environment",
        "I 安全・安心の確保／"
        "政策4 環境", 4,
    ),
    (
        "natural-environment",
        "自然環境の保全と活用",
        "environment",
        "I 安全・安心の確保／"
        "政策4 環境", 2,
    ),
    (
        "living-environment",
        "生活環境の保全",
        "environment",
        "I 安全・安心の確保／"
        "政策4 環境", 4,
    ),
    (
        "sustainable-tourism-destinations",
        "持続可能な観光地づくり",
        "tourism",
        "II 活力ある産業・地域づくり／"
        "政策5 観光・魅力発信", 3,
    ),
    (
        "strategic-tourism-attraction",
        "戦略的な観光誘客",
        "tourism",
        "II 活力ある産業・地域づくり／"
        "政策5 観光・魅力発信", 3,
    ),
    (
        "mie-appeal-communication",
        "三重の魅力発信",
        "tourism",
        "II 活力ある産業・地域づくり／"
        "政策5 観光・魅力発信", 4,
    ),
    (
        "agriculture-promotion",
        "農業の振興",
        "industry",
        "II 活力ある産業・地域づくり／"
        "政策6 農林水産業", 4,
    ),
    (
        "forestry-promotion",
        "林業の振興と森林づくり",
        "industry",
        "II 活力ある産業・地域づくり／"
        "政策6 農林水産業", 4,
    ),
    (
        "fisheries-promotion",
        "水産業の振興",
        "industry",
        "II 活力ある産業・地域づくり／"
        "政策6 農林水産業", 5,
    ),
    (
        "farming-mountain-fishing-villages",
        "農山漁村の振興",
        "industry",
        "II 活力ある産業・地域づくり／"
        "政策6 農林水産業", 3,
    ),
    (
        "sme-promotion",
        "中小企業・小規模企業の振興",
        "industry",
        "II 活力ある産業・地域づくり／"
        "政策7 産業振興", 4,
    ),
    (
        "manufacturing-industry",
        "ものづくり産業の振興",
        "industry",
        "II 活力ある産業・地域づくり／"
        "政策7 産業振興", 3,
    ),
    (
        "business-attraction-reinvestment",
        "企業誘致の推進と県内再投資の促進",
        "industry",
        "II 活力ある産業・地域づくり／"
        "政策7 産業振興", 3,
    ),
    (
        "international-expansion",
        "国際展開の推進",
        "industry",
        "II 活力ある産業・地域づくり／"
        "政策7 産業振興", 2,
    ),
    (
        "youth-employment-retention",
        "若者の就労支援・県内定着促進",
        "employment",
        "II 活力ある産業・地域づくり／"
        "政策8 人材の育成・確保", 3,
    ),
    (
        "diverse-flexible-workstyles",
        "多様で柔軟な働き方の推進",
        "employment",
        "II 活力ある産業・地域づくり／"
        "政策8 人材の育成・確保", 3,
    ),
    (
        "municipal-collaboration-regional-revitalization",
        "市町との連携による地域活性化",
        "other",
        "II 活力ある産業・地域づくり／"
        "政策9 地域づくり", 3,
    ),
    (
        "migration-promotion",
        "移住の促進",
        "other",
        "II 活力ある産業・地域づくり／"
        "政策9 地域づくり", 3,
    ),
    (
        "southern-region-revitalization",
        "南部地域の活性化",
        "other",
        "II 活力ある産業・地域づくり／"
        "政策9 地域づくり", 2,
    ),
    (
        "higashi-kishu-revitalization",
        "東紀州地域の活性化",
        "other",
        "II 活力ある産業・地域づくり／"
        "政策9 地域づくり", 4,
    ),
    (
        "societal-dx",
        "社会におけるDXの推進",
        "digital",
        "II 活力ある産業・地域づくり／"
        "政策10 デジタル社会の推進", 2,
    ),
    (
        "administrative-dx",
        "行政サービスのDX推進",
        "digital",
        "II 活力ある産業・地域づくり／"
        "政策10 デジタル社会の推進", 2,
    ),
    (
        "roads-ports-infrastructure",
        "道路・港湾整備の推進",
        "infrastructure",
        "II 活力ある産業・地域づくり／"
        "政策11 交通・暮らしの基盤", 8,
    ),
    (
        "public-transport",
        "公共交通の確保・充実",
        "transport",
        "II 活力ある産業・地域づくり／"
        "政策11 交通・暮らしの基盤", 3,
    ),
    (
        "safe-comfortable-housing-towns",
        "安全で快適な住まいまちづくり",
        "infrastructure",
        "II 活力ある産業・地域づくり／"
        "政策11 交通・暮らしの基盤", 4,
    ),
    (
        "stable-water-supply-land-use",
        "水の安定供給と土地の適正な利用",
        "infrastructure",
        "II 活力ある産業・地域づくり／"
        "政策11 交通・暮らしの基盤", 3,
    ),
    (
        "human-rights-society",
        "人権が尊重される社会づくり",
        "welfare",
        "III 共生社会の実現／"
        "政策12 人権・ダイバーシティ", 3,
    ),
    (
        "diversity-womens-advancement",
        "ダイバーシティと女性活躍の推進",
        "welfare",
        "III 共生社会の実現／"
        "政策12 人権・ダイバーシティ", 3,
    ),
    (
        "multicultural-coexistence",
        "多文化共生の推進",
        "welfare",
        "III 共生社会の実現／"
        "政策12 人権・ダイバーシティ", 2,
    ),
    (
        "community-welfare",
        "地域福祉の推進",
        "welfare",
        "III 共生社会の実現／"
        "政策13 福祉", 3,
    ),
    (
        "disability-welfare",
        "障がい者福祉の推進",
        "welfare",
        "III 共生社会の実現／"
        "政策13 福祉", 5,
    ),
    (
        "foundational-skills",
        "未来の礎となる力の育成",
        "education",
        "III 共生社会の実現／"
        "政策14 教育", 3,
    ),
    (
        "future-creating-skills",
        "未来を創造し社会の担い手となる力の育成",
        "education",
        "III 共生社会の実現／"
        "政策14 教育", 5,
    ),
    (
        "special-needs-education",
        "特別支援教育の推進",
        "education",
        "III 共生社会の実現／"
        "政策14 教育", 3,
    ),
    (
        "bullying-free-learning",
        "いじめや暴力のない学びの場づくり",
        "education",
        "III 共生社会の実現／"
        "政策14 教育", 3,
    ),
    (
        "secure-learning-for-all",
        "誰もが安心して学べる教育の推進",
        "education",
        "III 共生社会の実現／"
        "政策14 教育", 3,
    ),
    (
        "learning-environment",
        "学びを支える教育環境の整備",
        "education",
        "III 共生社会の実現／"
        "政策14 教育", 6,
    ),
    (
        "child-rich-environment",
        "子どもが豊かに育つ環境づくり",
        "childcare",
        "IV 未来を拓くひとづくり／"
        "政策15 子ども", 3,
    ),
    (
        "early-childhood-education-care",
        "幼児教育・保育の充実",
        "childcare",
        "IV 未来を拓くひとづくり／"
        "政策15 子ども", 3,
    ),
    (
        "child-abuse-prevention-social-care",
        "児童虐待の防止と社会的養育の推進",
        "childcare",
        "IV 未来を拓くひとづくり／"
        "政策15 子ども", 3,
    ),
    (
        "marriage-pregnancy-childbirth-support",
        "結婚・妊娠・出産の支援",
        "childcare",
        "IV 未来を拓くひとづくり／"
        "政策15 子ども", 4,
    ),
    (
        "culture-lifelong-learning",
        "文化と生涯学習の振興",
        "culture",
        "IV 未来を拓くひとづくり／"
        "政策16 文化・スポーツ", 3,
    ),
    (
        "competitive-sports",
        "競技スポーツの推進",
        "sports",
        "IV 未来を拓くひとづくり／"
        "政策16 文化・スポーツ", 4,
    ),
    (
        "community-and-para-sports",
        "地域スポーツと障がい者スポーツの推進",
        "sports",
        "IV 未来を拓くひとづくり／"
        "政策16 文化・スポーツ", 4,
    ),
]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def projects():
    return load_json(PKG / "projects.json")


def kpis():
    return load_json(PKG / "project_kpis.json")


def packets():
    return load_json(PKG / "project_evidence_packets.json")


def test_project_source_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog" / "mie_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {
        SRC_PAGE, SRC_VISION, SRC_PLAN, SRC_REPORT_PAGE,
        SRC_REPORT, SRC_CHANGES, SRC_ERRATA,
    }
    for record in records.values():
        assert record["municipality_key"] == "mie-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"] == "https://www.pref.mie.lg.jp/VISION/"
    assert records[SRC_PLAN]["url"].endswith("001063702.pdf")
    assert "2ea2f3be21c17ee74a01ca3ef41a9650eb187f950d6a8d8cd7f9c536435507d1" in (
        records[SRC_PLAN]["notes"]
    )
    assert records[SRC_REPORT]["url"].endswith("001259704.pdf")
    assert "95462261ff3ae67d1e13f4eb608e3dddac2ac79394963971d8ea2f302e8e9bd4" in (
        records[SRC_REPORT]["notes"]
    )
    assert records[SRC_CHANGES]["url"].endswith("001262329.pdf")
    assert records[SRC_ERRATA]["url"].endswith("001261148.pdf")
    assert records[SRC_REPORT_PAGE]["url"].endswith("m0036300340.htm")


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
    assert "Issue #1284" in review["quality_boundary"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "段階2では、この56の施策を登録単位として全件登録し" in (
        structure["statement"]
    )
    assert "KPI 198件" in structure["statement"]


def test_projects_register_all_56_measures() -> None:
    items = projects()
    assert len(items) == 56
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t, *_ in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2022
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == EXPECTED[i][3]
        assert p["series_id"] == (
            "jp-local-240001-project-series-" + EXPECTED[i][0]
        )
        assert p["sources"] == [SRC_PAGE, SRC_VISION, SRC_PLAN, SRC_REPORT]
        assert len(p["kpis"]) == EXPECTED[i][4]
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2022
        assert "県民一人あたりのコスト" in record["note"]
        evaluation = p["official_evaluation"]
        assert evaluation is not None
        assert evaluation["direction"] is None
        assert evaluation["rating"] is not None
        assert "本サイト独自の評価ではない" in evaluation["note"]
        # Mie prints a lead department per measure in the plan book.
        assert p["responsible_department"]
        # Promise links were added at stage 3 (Issue #1284);
        # measures without a bulletin counterpart stay unlinked.
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            p["id"], []
        )
    # The prefecture's overall ratings: A 26, B 27, C 3.
    assert Counter(p["official_evaluation"]["rating"][0] for p in items) == (
        Counter({"Ａ": 26, "Ｂ": 27, "Ｃ": 3})
    )


def test_kpis_register_all_198_plan_kpis() -> None:
    items = kpis()
    assert len(items) == 198
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 198
    # The converted categories reconcile with the prefecture's
    # own published grades (a/b/c/d/undetermined) exactly.
    assert Counter(k["assessment"] for k in items) == Counter({
        "achieved": 122,
        "mostly_achieved": 50,
        "partially_achieved": 10,
        "not_achieved": 11,
        "not_assessable": 5,
    })
    # Thirty-two targets carry the report as a second source:
    # the prefecture's annual target setting superseded the
    # plan book's printed FY2026 target.
    revised = [
        k for k in items if k["target"]["source_ids"] == [SRC_PLAN, SRC_REPORT]
    ]
    assert len(revised) == 32
    # Three actuals carry an official correction source.
    corrected = [
        k for k in items
        if SRC_CHANGES in k["actuals"][0]["source_ids"]
        or SRC_ERRATA in k["actuals"][0]["source_ids"]
    ]
    assert len(corrected) == 3
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_PLAN, SRC_REPORT]
        assert k["baseline"]["source_ids"] == [SRC_PLAN]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        # The assessment is a documented conversion of the
        # prefecture's own KPI grades.
        assert "本サイト独自の評価ではない" in k["definition"]
        assert "ａ＝achieved" in k["definition"]
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        assert len(k["actuals"]) == 1
        actual = k["actuals"][0]
        assert actual["source_ids"][0] == SRC_REPORT
        if actual["status"] == "not_published":
            assert actual["value"] is None
            assert k["assessment"] == "not_assessable"


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}
    # Measure 1-1, KPI 1: training sessions, plan 14 -> 21.
    k = by_id[PREFIX + "disaster-response-capacity-kpi-no01"]
    assert k["name"] == "県の災害等への対応力を向上させるために実施する訓練の回数"
    assert k["unit"] == "回"
    assert k["baseline"]["value"] == 14
    assert k["baseline"]["period"] == "2021年度"
    assert k["target"]["value"] == 21
    assert k["target"]["period"] == "2026年度"
    assert k["actuals"][0]["value"] == 21
    assert k["actuals"][0]["period"] == "2025年度"
    assert k["assessment"] == "achieved"
    # Measure 1-3, KPI 1: sediment volume; the current FY2026
    # target (144万㎥) supersedes the plan book's 185万m3.
    k = by_id[PREFIX + "disaster-resilient-land-kpi-no01"]
    assert k["baseline"]["value"] == "270万m3（東京ドーム0.3杯分）"
    assert k["target"]["value"] == "144万㎥(△126万㎥)"
    assert k["target"]["source_ids"] == [SRC_PLAN, SRC_REPORT]
    assert "185万m3" in k["definition"]
    assert k["assessment"] == "partially_achieved"
    # Measure 2-3, KPI 2: care workers; the errata notice
    # corrected the FY2025-column actual to 31,855 (FY2024
    # statistic, published with a one-year lag).
    k = by_id[PREFIX + "long-term-care-foundation-kpi-no02"]
    assert k["name"] == "県内の介護職員数"
    assert k["actuals"][0]["value"] == "31,855人（６年度）"
    assert k["actuals"][0]["period"] == "2024年度"
    assert k["actuals"][0]["source_ids"] == [SRC_REPORT, SRC_ERRATA]
    assert "36,625人（６年度）" in k["definition"]
    assert k["assessment"] == "mostly_achieved"
    # Measure 13-2, KPI 1: group-home residents; the change
    # sheet replaced the provisional 2,854 with the confirmed
    # 2,944.
    k = by_id[PREFIX + "disability-welfare-kpi-no01"]
    assert k["actuals"][0]["value"] == 2944
    assert k["actuals"][0]["source_ids"] == [SRC_REPORT, SRC_CHANGES]
    assert "2,854人" in k["definition"]
    assert "124.2％" in k["definition"]
    assert k["assessment"] == "achieved"
    # Measure 15-2, KPI 1: waiting children; plan baseline 50
    # vs the report's baseline column 64 (documented), target
    # zero, FY2025 actual 73 confirmed by the change sheet.
    k = by_id[PREFIX + "early-childhood-education-care-kpi-no01"]
    assert k["baseline"]["value"] == 50
    assert "64人" in k["definition"]
    assert k["target"]["value"] == 0
    assert k["actuals"][0]["value"] == 73
    assert k["actuals"][0]["source_ids"] == [SRC_REPORT, SRC_CHANGES]
    assert k["assessment"] == "not_achieved"
    # Measure 14-3, KPI 3: training participants; the current
    # FY2026 target 180 supersedes the plan book's 150.
    k = by_id[PREFIX + "special-needs-education-kpi-no03"]
    assert k["target"]["value"] == 180
    assert k["target"]["source_ids"] == [SRC_PLAN, SRC_REPORT]
    assert "150人" in k["definition"]
    # Measure 11-1, KPI 2: the plan target (opening of the
    # Isobe BP / full Ise-Shima link road) was achieved in
    # FY2024, so the report's follow-on FY2026 milestone is
    # the registered target.
    k = by_id[PREFIX + "roads-ports-infrastructure-kpi-no02"]
    assert k["target"]["value"] == (
        "国道167号（五知～白木）道路改良（3km）の設計推進"
    )
    assert k["actuals"][0]["value"] == (
        "国道167号（五知～白木）道路改良（3km）の設計着手"
    )
    assert k["assessment"] == "achieved"
    # Measure 5-2, KPI 1: tourism spending; the prefecture
    # marks the FY2025 actual as still being compiled and the
    # grade undetermined, so nothing is imputed.
    k = by_id[PREFIX + "strategic-tourism-attraction-kpi-no01"]
    assert k["name"] == "観光消費額"
    assert k["actuals"][0]["status"] == "not_published"
    assert k["actuals"][0]["value"] is None
    assert k["assessment"] == "not_assessable"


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
        ROOT / "data" / "catalog" / "mie_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1284
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 56
    assert catalog["population"]["fiscal_year"] == 2022
    assert "198件" in catalog["population"]["description"]
    assert len(catalog["selections"]) == 56
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["policy_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 56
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
        assert "56施策" in joined
        assert "198件" in joined
