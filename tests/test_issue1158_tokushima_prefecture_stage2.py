"""Issue #1158: Tokushima Prefecture stage 2 (priority projects / KPIs).

The registration unit is the 17 strategies of the prefecture's top-level
plan, the Tokushima New Future Creation Comprehensive Plan (FY2024-FY2028,
revised every fiscal year; the registered edition is the FY2026 edition
published on 2026-06-26). All 93 KPIs set per strategy are registered with
their published baselines and FY2028 targets. The prefecture manages the
plan through PDCA policy evaluation and annual revisions, but does not
publish a per-KPI list of current values, so no actuals are registered
and every assessment is not_assessable. Strategy-level budget amounts and
an FY2026-edition department list are not published either, so those
fields stay explicitly unconnected.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tokushima-prefecture"
MID = "jp-local-360007"
PREFIX = "jp-local-360007-project-2026-"
SRC_PAGE = "tokushima-pref-plan-page"
SRC_FULL = "tokushima-pref-plan-full-2026"
SRC_OVERVIEW = "tokushima-pref-plan-overview-2026"

EXPECTED = [
    ("education-renewal", "徳島新未来創生に向けた教育再生"),
    ("inclusive-society", "一人ひとりが自分らしく輝ける社会づくり"),
    ("child-centered-society", "切れ目のない子育て支援をはじめとした「こどもまんなか社会」の実現"),
    ("green-society", "グリーン社会の構築"),
    ("health-medical-welfare", "健康づくりの推進と医療・介護・福祉の充実"),
    ("crisis-management-resilience", "危機管理体制の充実と県土強靱化（レジリエンス）の推進"),
    ("safety-security", "県民生活の安全・安心確保"),
    ("tourism-prefecture", "観光立県の推進～徳島観光復活ビッグバン～"),
    ("culture-arts", "文化芸術の振興"),
    ("sports-prefecture", "スポーツ立県の推進"),
    ("agriculture-forestry-fisheries", "攻めの農林水産業"),
    ("industry-growth", "地域経済を牽引する企業の成長と新産業の創生"),
    ("workforce-successors", "労働力・後継者不足対策の推進"),
    ("attractive-region", "国内外から選ばれる魅力的な地域づくり"),
    ("open-government", "開かれた県政運営の推進"),
    ("administration-system", "時代のニーズに対応する県政運営体制"),
    ("sustainable-finance", "持続可能な財政運営の推進"),
]
KPI_COUNTS = [5, 8, 4, 8, 8, 9, 7, 7, 2, 3, 7, 7, 4, 5, 2, 4, 3]
MISSIONS = (
    ["安心度UP"] * 7 + ["魅力度UP"] * 7 + ["透明度UP"] * 3
)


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
        ROOT / "data" / "catalog" / "tokushima_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {SRC_PAGE, SRC_FULL, SRC_OVERVIEW}
    for record in records.values():
        assert record["municipality_key"] == "tokushima-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
        assert record["url"].startswith("https://www.pref.tokushima.lg.jp/")
    assert records[SRC_FULL]["url"].endswith("1062875.pdf")
    assert records[SRC_OVERVIEW]["url"].endswith("1062874.pdf")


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
    assert "戦術75" in joined
    assert "not_assessable" in joined
    assert "Stage 2 complete" in review["next_action"]
    assert "Issue #1158" in review["quality_boundary"]


def test_projects_register_all_17_strategies() -> None:
    items = projects()
    assert len(items) == 17
    assert [p["id"] for p in items] == [PREFIX + slug for slug, _ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2026
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["parent_policy"] == f"ミッション「{MISSIONS[i]}」"
        assert p["series_id"] == (
            f"jp-local-360007-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [SRC_PAGE, SRC_FULL, SRC_OVERVIEW]
        assert len(p["kpis"]) == KPI_COUNTS[i]
        # Strategy-level amounts are not published; the single budget
        # record documents the gap instead of inventing a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2026
        assert "戦略単位の予算額" in record["note"]
        assert p["official_evaluation"] is None
        assert p["responsible_department"] is None
        assert p["target_population"] is None
        assert p["related_promise_ids"] == []
        assert "目指すべき将来の姿" in p["purpose"]
        assert "戦術は" in p["purpose"]


def test_kpis_register_all_93_with_published_values() -> None:
    items = kpis()
    assert len(items) == 93
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 93
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["assessment"] == "not_assessable"
        # No per-KPI current-value list is published.
        assert k["actuals"] == []
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_FULL, SRC_PAGE]
        assert k["baseline"]["source_ids"] == [SRC_FULL]
        assert k["target"]["period"] == "2028年度"
        assert k["target"]["status"] == "available"
        assert k["baseline"]["status"] in {"available", "not_published"}
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        assert "not_assessable" in k["definition"]
        assert "徳島新未来創生総合計画" in k["definition"]


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    rules = by_id[PREFIX + "education-renewal-kpi-school-rules-review"]
    assert rules["baseline"]["status"] == "not_published"
    assert rules["baseline"]["value"] is None
    assert rules["target"]["value"] == "公立学校100%"

    agri = by_id[
        PREFIX + "agriculture-forestry-fisheries-kpi-agricultural-output"
    ]
    assert agri["baseline"]["value"] == 930
    assert agri["target"]["value"] == 930
    assert agri["unit"] == "億円"
    assert agri["direction"] == "maintain"

    children = by_id[PREFIX + "child-centered-society-kpi-children-places"]
    assert children["baseline"]["value"] == 98
    assert children["target"]["value"] == 240

    ghg = by_id[PREFIX + "green-society-kpi-ghg-reduction-rate"]
    assert ghg["baseline"]["value"] == "▲28.7%"
    assert ghg["target"]["value"] == "▲46.0%"
    assert ghg["direction"] == "increase"

    migration = by_id[PREFIX + "attractive-region-kpi-net-in-migration"]
    assert migration["baseline"]["value"] == -1550
    assert migration["target"]["value"] == -500

    income = by_id[PREFIX + "industry-growth-kpi-per-capita-prefectural-income"]
    assert income["baseline"]["value"] == 301.3
    assert income["target"]["value"] == 333

    disclosure = by_id[PREFIX + "open-government-kpi-disclosure-rate"]
    assert disclosure["baseline"]["value"] == 97.96
    assert disclosure["target"]["value"] == 100

    balance = by_id[PREFIX + "sustainable-finance-kpi-primary-balance"]
    assert balance["baseline"]["value"] == "黒字"
    assert balance["target"]["value"] == "黒字"
    assert balance["direction"] == "maintain"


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
        / "tokushima_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1158
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 17
    assert catalog["population"]["fiscal_year"] == 2026
    assert len(catalog["selections"]) == 17
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["area_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 17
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
        assert "not_assessable" in joined
        review_basis = next(
            c for c in packet["claims"] if c["field"] == "review_basis"
        )
        assert "所有者本人のレビューではない" in review_basis["statement"]
