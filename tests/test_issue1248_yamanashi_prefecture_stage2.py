"""Issue #1248: Yamanashi Prefecture stage 2 (policies / KPIs).

The registration unit is the policy of the action plan (Chapter 3)
of the Yamanashi Prefecture Comprehensive Plan (2023 edition,
adopted 13 October 2023, FY2023-FY2026). The plan's structure is
two basic strategies over five strategies, with 18 policy slots of
which two (Strategy 4 policies 1 and 3) are re-listings of Strategy
2 policies, so 16 unique policies are registered as projects. The
KPI population is the prefecture's FY2024 implementation-status
report ("総合計画 令和6年度における成果指標（数値目標）の達成状況",
a Yamanashi Policy Council document), which prints, per
strategy-policy-measure, each outcome indicator's baseline, target,
FY2024 current value, progress rate and responsible department:
248 printed rows, of which 32 rows belong to the re-listed
policies, leaving 216 unique KPIs. Per-policy counts of indicators
with a published progress rate were cross-checked against the
report's own summary chart (227 indicators) and matched for all 18
policy slots. Baselines and targets follow the plan book where the
two documents differ, with the difference recorded in the KPI
definition (notably the national-resilience KPI target: the plan
book prints 90%以上 while the status report prints 60%以上).
The prefecture publishes progress rates but no letter grades, so
every assessment is not_assessable and the published progress rate
is recorded in each KPI definition instead of being converted.
Compound indicators whose values split by component (elementary /
junior-high vs high school, public schools vs prefectural schools,
crop or certification type) are registered per printed row. FY2026
is the plan's final year; as of 2026-12-02 no successor plan had
been announced on official prefectural pages.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "yamanashi-prefecture"
MID = "jp-local-190004"
PREFIX = "jp-local-190004-project-2023-"
SRC_PORTAL = "yamanashi-plan-portal"
SRC_STRUCTURE = "yamanashi-plan-structure"
SRC_STATUS = "yamanashi-plan-fy2024-status"
SRC_COUNCIL = "yamanashi-plan-council"

S1 = "戦略1 強靱な「やまなし」を創る道"
S2 = "戦略2 活力ある「やまなし」を育む道"
S3 = "戦略3 開かれた「やまなし」へ集う道"
S4 = "戦略4 躍動する「やまなし」へ進む道"
S5 = "戦略5 先進地「やまなし」を叶える道"

# (id suffix, official title, policy area, parent policy, KPI count)
EXPECTED = [
    (
        "strategy-1-infectious-disease-resilience",
        "感染症に強靱な地域づくり",
        "health_welfare",
        S1,
        5,
    ),
    ("strategy-1-disaster-resilience", "防災・減災、県土の強靱化", "disaster_safety", S1, 19),
    ("strategy-1-regional-economy-resilience", "地域経済基盤の強靱化", "industry", S1, 18),
    ("strategy-1-safe-community", "安全・安心、快適なまちづくり", "public_safety", S1, 23),
    ("strategy-2-childrearing-support", "子育て支援の充実", "children_family", S2, 5),
    ("strategy-2-inclusive-society", "共生社会化の推進", "welfare", S2, 17),
    ("strategy-2-livelihood-infrastructure", "生活基盤の保障", "medical_welfare", S2, 22),
    (
        "strategy-2-recovery-rechallenge",
        "困難からの脱却・再挑戦に開かれた社会づくり",
        "social_support",
        S2,
        8,
    ),
    ("strategy-2-human-resources", "地域を担う人財づくり", "human_resources", S2, 15),
    (
        "strategy-3-transport-network",
        "海と空に開かれた「開の国」交通ネットワークの充実",
        "transport",
        S3,
        3,
    ),
    ("strategy-3-natural-capital-region", "「自然首都圏」創出のための基盤整備", "migration", S3, 2),
    ("strategy-3-quality-space", "「上質な空間」づくり", "environment", S3, 10),
    ("strategy-4-education", "教育の充実", "education", S4, 13),
    ("strategy-5-regional-economy-profitability", "地域経済の収益力向上", "economy", S5, 37),
    ("strategy-5-culture-arts", "文化芸術の振興", "culture", S5, 10),
    ("strategy-5-sports", "スポーツの振興", "sports", S5, 9),
]

STRATEGY_SRC = {
    "strategy-1": "yamanashi-plan-strategy-1",
    "strategy-2": "yamanashi-plan-strategy-2",
    "strategy-3": "yamanashi-plan-strategy-3",
    "strategy-4": "yamanashi-plan-strategy-4",
    "strategy-5": "yamanashi-plan-strategy-5",
}


def strategy_src(project_id: str) -> str:
    for key, src in STRATEGY_SRC.items():
        if f"-{key}-" in project_id:
            return src
    raise AssertionError(project_id)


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
        ROOT / "data" / "catalog" / "yamanashi_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {
        SRC_PORTAL,
        SRC_STRUCTURE,
        SRC_STATUS,
        SRC_COUNCIL,
        *STRATEGY_SRC.values(),
        "yamanashi-plan-promotion",
    }
    for record in records.values():
        assert record["municipality_key"] == "yamanashi-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PORTAL]["url"].endswith(
        "seisaku/sogokeikaku/shin-sougoukeikaku.html"
    )
    assert records[SRC_STRUCTURE]["url"].endswith("documents/107891/07_seisakutaikei.pdf")
    assert records["yamanashi-plan-strategy-1"]["url"].endswith(
        "documents/107891/08_sennryaku1.pdf"
    )
    assert records["yamanashi-plan-strategy-5"]["url"].endswith(
        "documents/107891/12_sennryaku5.pdf"
    )
    assert records[SRC_STATUS]["url"].endswith("documents/96713/04_r7sougoukeikaku-houkoku.pdf")
    assert records[SRC_COUNCIL]["url"].endswith("seisaku/seisakuhyougikai/top.html")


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
    assert "#1248" in review["next_action"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "固有の政策16件を登録単位" in structure["statement"]
    assert "成果指標216件" in structure["statement"]
    assert "KPI 216件" in structure["review_note"]
    governance = next(
        r for r in review["records"] if r["evidence_role"] == "progress_governance"
    )
    assert "次期計画の策定動向は2026年12月2日時点で県公式の公表を確認できなかった" in (
        governance["review_note"]
    )


def test_projects_register_all_16_unique_policies() -> None:
    items = projects()
    assert len(items) == 16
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
        assert p["series_id"] == "jp-local-190004-project-series-" + suffix
        assert p["sources"] == [
            SRC_PORTAL,
            SRC_STRUCTURE,
            strategy_src(p["id"]),
            SRC_STATUS,
        ]
        assert len(p["kpis"]) == EXPECTED[i][4]
        # Policy-level amounts are not published; the single budget
        # record documents the gap instead of inventing a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert "政策・戦略単位の予算額・決算額を公表していない" in record["note"]
        # The prefecture publishes progress rates but no grades.
        evaluation = p["official_evaluation"]
        assert evaluation is not None
        assert "本サイトの評価ではない" in evaluation["note"]
        assert "not_assessable" in evaluation["rating"]
        assert p["responsible_department"] is None
        assert p["target_population"] is None
        # Stage 3 (governor promises, Issue #1248) linked nine
        # policies to bulletin items bidirectionally; the other
        # seven policies have no bulletin counterpart and stay
        # unlinked.
        term = "jp-local-190004-executive-2023-02-17"
        expected_links = {
            "strategy-1-disaster-resilience": [f"{term}-promise-001"],
            "strategy-1-regional-economy-resilience": [f"{term}-promise-001"],
            "strategy-2-livelihood-infrastructure": [f"{term}-promise-001"],
            "strategy-2-inclusive-society": [f"{term}-promise-002"],
            "strategy-2-recovery-rechallenge": [f"{term}-promise-002"],
            "strategy-3-natural-capital-region": [f"{term}-promise-002"],
            "strategy-3-transport-network": [f"{term}-promise-002"],
            "strategy-4-education": [f"{term}-promise-002"],
            "strategy-5-regional-economy-profitability": [
                f"{term}-promise-001",
                f"{term}-promise-002",
            ],
        }
        assert p["related_promise_ids"] == expected_links.get(EXPECTED[i][0], [])


def test_kpis_register_all_216_unique_indicators() -> None:
    items = kpis()
    assert len(items) == 216
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 216
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        # The prefecture publishes no grades, so nothing is converted.
        assert k["assessment"] == "not_assessable"
        assert k["causality_note"] is None
        assert k["sources"] == [strategy_src(k["project_id"]), SRC_STATUS]
        for part in ("baseline", "target"):
            srcs = k[part]["source_ids"]
            assert srcs and set(srcs) <= {strategy_src(k["project_id"]), SRC_STATUS}
            assert SRC_STATUS in srcs
            if k[part]["status"] == "available":
                assert k[part]["value"] is not None
            else:
                assert k[part]["value"] is None
        assert len(k["actuals"]) == 1
        actual = k["actuals"][0]
        assert actual["source_ids"] == [SRC_STATUS]
        if actual["status"] == "available":
            assert actual["value"] is not None
        else:
            assert actual["value"] is None
        assert "県は成果指標ごとの等級評価" in k["definition"]
        assert "not_assessable" in k["definition"]
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][4] + 1)
        )
    # 23 baselines, 1 target and 9 FY2024 actuals are not published
    # in the status report and are recorded as gaps, not filled.
    assert sum(1 for k in items if k["baseline"]["status"] == "not_published") == 23
    assert sum(1 for k in items if k["target"]["status"] == "not_published") == 1
    assert sum(1 for k in items if k["actuals"][0]["status"] == "not_published") == 9
    # The re-listed Strategy 4 policies are not registered twice:
    # their indicators live under the Strategy 2 projects only.
    assert not any("strategy-4-inclusive-society" in i for i in ids)
    assert not any("strategy-4-human-resources" in i for i in ids)


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    doctor = by_id[PREFIX + "strategy-1-infectious-disease-resilience-kpi-no001"]
    assert doctor["name"] == "感染症専門医（試験有資格者を含む）"
    assert doctor["baseline"]["value"] == 2
    assert doctor["target"]["value"] == 5
    assert doctor["actuals"][0]["value"] == 2
    # The status report publishes no progress rate for this indicator.
    assert "公表されていない" in doctor["definition"]

    ycat = by_id[PREFIX + "strategy-1-infectious-disease-resilience-kpi-no003"]
    assert ycat["baseline"]["value"] == 45
    assert ycat["target"]["value"] == 100
    assert ycat["actuals"][0]["value"] == 122
    assert "140.0%" in ycat["definition"]

    # Plan book is authoritative for the resilience KPI target.
    resilience = by_id[PREFIX + "strategy-1-disaster-resilience-kpi-no001"]
    assert resilience["name"] == "最終目標を達成した重要業績指標の割合"
    assert resilience["baseline"]["value"] == 14
    assert resilience["target"]["value"] == "90%以上"
    assert resilience["actuals"][0]["value"] == 14.1
    assert "60%以上" in resilience["definition"]

    # The Kyōnan consumption target is printed as a relative value
    # in the plan book and registered in that form.
    kyonan = by_id[PREFIX + "strategy-1-regional-economy-resilience-kpi-no009"]
    assert kyonan["name"] == "峡南地域における一人当たり平均観光消費額"
    assert kyonan["baseline"]["value"] == 12753
    assert kyonan["baseline"]["period"] == "2023年度"
    assert kyonan["target"]["value"] == "10%UP（R5比）"
    assert kyonan["actuals"][0]["value"] == 15920
    assert "14,028円" in kyonan["definition"]

    monitoring = by_id[PREFIX + "strategy-1-regional-economy-resilience-kpi-no016"]
    assert monitoring["name"] == "モニタリング検査数"
    assert monitoring["baseline"]["value"] == 113
    assert monitoring["target"]["value"] == 113
    assert monitoring["direction"] == "maintain"

    social = by_id[PREFIX + "strategy-3-natural-capital-region-kpi-no001"]
    assert social["name"] == "社会増減（20歳～49歳）"
    assert social["baseline"]["value"] == "1,209人の転出超過"
    assert social["target"]["value"] == "転出超過数の半減（604人）"
    assert social["direction"] == "decrease"

    heritage = by_id[PREFIX + "strategy-3-quality-space-kpi-no006"]
    assert heritage["baseline"]["value"] == 250000
    assert heritage["target"]["value"] == 500000
    assert heritage["actuals"][0]["value"] == 479993

    unsupported_j = by_id[PREFIX + "strategy-4-education-kpi-no004"]
    assert unsupported_j["name"] == "学校内外で相談支援を受けていない児童生徒の割合（小中）"
    assert unsupported_j["baseline"]["value"] == 30.6
    assert unsupported_j["baseline"]["period"] == "2021年度（実績）"
    assert unsupported_j["target"]["value"] == 0
    assert unsupported_j["direction"] == "decrease"
    cs_pref = by_id[PREFIX + "strategy-4-education-kpi-no012"]
    assert cs_pref["name"] == "コミュニティ・スクールの導入率（県立学校）"
    assert cs_pref["baseline"]["value"] == 10
    assert cs_pref["actuals"][0]["value"] == 28.9

    shine = by_id[PREFIX + "strategy-5-regional-economy-profitability-kpi-no021"]
    assert shine["name"] == "データ農業による生産性向上技術の確立（シャインマスカット（施設栽培））"
    assert shine["baseline"]["value"] == 1.3
    # This indicator's printed target year is FY2024 (R6), not R8.
    assert shine["target"]["value"] == 2.6
    assert shine["target"]["period"] == "2024年度"
    assert shine["unit"] == "t／10a"

    festival = by_id[PREFIX + "strategy-5-culture-arts-kpi-no001"]
    assert festival["baseline"]["value"] == 3072
    assert festival["target"]["value"] == 6890
    assert festival["actuals"][0]["value"] == 3988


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
            assert embedded["actual"] == k["actuals"][0]["value"]
            assert embedded["assessment"] == "not_assessable"


def test_selection_catalog_covers_population() -> None:
    catalog = load_json(
        ROOT
        / "data"
        / "catalog"
        / "yamanashi_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1248
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 16
    assert catalog["population"]["fiscal_year"] == 2023
    assert "固有の成果指標は216件" in catalog["population"]["description"]
    assert len(catalog["selections"]) == 16
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["area_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 16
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
            "plan_transition_check",
            "review_basis",
        }
        assert packet["open_questions"]
        joined = " ".join(c["statement"] for c in packet["claims"])
        assert "次期計画" in joined
        review_basis = next(
            c for c in packet["claims"] if c["field"] == "review_basis"
        )
        assert "所有者本人のレビューではない" in review_basis["statement"]
        for c in packet["claims"]:
            assert c["decision"] == "accepted"
            assert c["source_ids"]
