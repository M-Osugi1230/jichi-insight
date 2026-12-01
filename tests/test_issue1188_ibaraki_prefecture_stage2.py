"""Issue #1188: Ibaraki Prefecture stage 2 (priority projects / KPIs).

The registration unit is the 20 policies of the prefecture's top-level
plan, the 3rd Ibaraki Prefecture Comprehensive Plan (decided on
2026-03-27, FY2026-FY2029). All 77 major indicators (主要指標) set per
policy are registered with their published current values and targets
from the plan book's appendix table (主要指標一覧). The plan positions
the major indicators as the basis for annual analysis and evaluation
of policies and measures, but the plan is in its first year and no
progress values are published yet, so no actuals are registered and
every assessment is not_assessable. Policy-level budget amounts and a
policy-level department list are not published either, so those fields
stay explicitly unconnected. Indicator No. 41 is the same indicator as
No. 22, listed under two policies in the plan book; it is registered
under both, exactly as printed.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "ibaraki-prefecture"
MID = "jp-local-080004"
PREFIX = "jp-local-080004-project-2026-"
SRC_PAGE = "ibaraki-pref-plan-page"
SRC_BOOK = "ibaraki-pref-plan-booklet"

EXPECTED = [
    ("quality-employment", "質の高い雇用の創出"),
    ("new-industry-sme-growth", "新産業育成と中小企業等の成長"),
    ("strong-agriculture-forestry-fisheries", "強い農林水産業"),
    ("ibaraki-to-the-world", "世界に飛躍する茨城"),
    ("nature-conservation", "自然環境の保全・再生"),
    ("community-health-medical-welfare", "県民の命を守る地域保健・医療・福祉"),
    ("healthy-longevity", "健康長寿日本一"),
    ("disability-inclusive-society", "障害のある人も暮らしやすい社会"),
    ("safe-daily-life", "安心して暮らせる社会"),
    ("disaster-resilient", "災害・危機に強い県づくり"),
    ("next-generation-talent", "次世代を担う「人財」"),
    ("attractive-education", "魅力ある教育環境"),
    ("childrearing", "日本一、子どもを産み育てやすい県"),
    ("diversity", "多様性を認め合い、誰もが活躍できる社会"),
    ("foreign-talent-coexistence", "外国「人財」に選ばれ、共に成長する秩序ある共生社会"),
    ("charm-dissemination", "魅力発信No.1プロジェクト"),
    ("visit-ibaraki-tourism", "ビジット茨城 ～新観光創生～"),
    ("youth-lively-ibaraki", "若者が集い、「楽しさ」あふれる茨城"),
    ("dx-promotion", "デジタルトランスフォーメーション（DX）の推進"),
    ("infrastructure-livable-towns", "活力を生むインフラと住み続けたくなるまち"),
]
KPI_COUNTS = [6, 2, 4, 3, 2, 5, 3, 3, 9, 4, 4, 2, 5, 3, 3, 3, 4, 5, 4, 3]
CHALLENGES = (
    ["Ⅰ「新しい豊かさ」"] * 5
    + ["Ⅱ「新しい安心安全」"] * 5
    + ["Ⅲ「新しい人財育成」"] * 5
    + ["Ⅳ「新しい夢・希望」"] * 5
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
        ROOT / "data" / "catalog" / "ibaraki_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {SRC_PAGE, SRC_BOOK}
    for record in records.values():
        assert record["municipality_key"] == "ibaraki-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
        assert record["url"].startswith("https://www.pref.ibaraki.jp/")
    assert records[SRC_PAGE]["url"].endswith("r8sogokeikaku.html")
    assert records[SRC_BOOK]["url"].endswith("3nd_sogokeikaku_sassi.pdf")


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
    assert "主要指標77" in joined
    assert "not_assessable" in joined
    assert "Stage 2 complete" in review["next_action"]
    assert "Issue #1188" in review["quality_boundary"]


def test_projects_register_all_20_policies() -> None:
    items = projects()
    assert len(items) == 20
    assert [p["id"] for p in items] == [PREFIX + slug for slug, _ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2026
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["parent_policy"] == f"チャレンジ{CHALLENGES[i]}"
        assert p["series_id"] == (
            f"jp-local-080004-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [SRC_PAGE, SRC_BOOK]
        assert len(p["kpis"]) == KPI_COUNTS[i]
        # Policy-level amounts are not published; the single budget
        # record documents the gap instead of inventing a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2026
        assert "政策単位の予算額" in record["note"]
        assert p["official_evaluation"] is None
        assert p["responsible_department"] is None
        assert p["target_population"] is None
        # Stage 3 (Issue #1188) linked each policy to the
        # promise registered from the gazette box of its
        # challenge (five policies per challenge, in order).
        assert p["related_promise_ids"] == [
            f"jp-local-080004-executive-2025-09-26-promise-{i // 5 + 1:03d}"
        ]
        assert "施策は" in p["purpose"]
        assert "主要指標は" in p["purpose"]


def test_kpis_register_all_77_with_published_values() -> None:
    items = kpis()
    assert len(items) == 77
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 77
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["assessment"] == "not_assessable"
        # No progress (actual) values are published yet.
        assert k["actuals"] == []
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_BOOK, SRC_PAGE]
        assert k["baseline"]["source_ids"] == [SRC_BOOK]
        assert k["target"]["source_ids"] == [SRC_BOOK]
        assert k["target"]["status"] == "available"
        assert k["baseline"]["status"] in {"available", "not_published"}
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        assert "not_assessable" in k["definition"]
        assert "第3次茨城県総合計画" in k["definition"]


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    hq = by_id[PREFIX + "quality-employment-kpi-no01"]
    assert hq["baseline"]["value"] == 128
    assert hq["baseline"]["period"] == "2022～2024年度累計"
    assert hq["target"]["value"] == 172
    assert hq["target"]["period"] == "2026～2029年度累計"
    assert hq["unit"] == "件"

    area = by_id[PREFIX + "quality-employment-kpi-no05"]
    assert area["baseline"]["value"] == 192
    assert area["target"]["value"] == "200以上"

    cod = by_id[PREFIX + "nature-conservation-kpi-no17"]
    assert cod["baseline"]["value"] == "（霞ヶ浦）8,765 （涸沼）1,656 （牛久沼）412"
    assert cod["target"]["value"] == "（霞ヶ浦）8,410 （涸沼）1,575 （牛久沼）384"
    assert cod["direction"] == "decrease"

    ambulance = by_id[PREFIX + "community-health-medical-welfare-kpi-no18"]
    assert ambulance["baseline"]["value"] == 47.7
    assert ambulance["target"]["value"] == "全国平均以下"
    assert ambulance["direction"] == "decrease"

    # No. 41 duplicates No. 22 (same indicator under two policies).
    dheat6 = by_id[PREFIX + "community-health-medical-welfare-kpi-no22"]
    dheat10 = by_id[PREFIX + "disaster-resilient-kpi-no41"]
    assert dheat6["name"] == dheat10["name"] == "県内保健所職員のDHEAT隊員登録率"
    assert dheat6["baseline"]["value"] == dheat10["baseline"]["value"] == 45.8
    assert dheat6["target"]["value"] == dheat10["target"]["value"] == 100
    assert "No.22" in dheat10["definition"]

    support = by_id[PREFIX + "disability-inclusive-society-kpi-no26"]
    assert support["baseline"]["status"] == "not_published"
    assert support["baseline"]["value"] is None
    assert support["target"]["value"] == 44

    rank = by_id[PREFIX + "next-generation-talent-kpi-no42"]
    assert rank["baseline"]["value"] == 23
    assert rank["target"]["value"] == 1
    assert rank["direction"] == "decrease"

    waiting = by_id[PREFIX + "childrearing-kpi-no51"]
    assert waiting["baseline"]["value"] == 214
    assert waiting["target"]["value"] == 0
    assert waiting["direction"] == "decrease"

    titles = by_id[PREFIX + "youth-lively-ibaraki-kpi-no69"]
    assert titles["baseline"]["value"] == 11
    assert titles["target"]["value"] == 11
    assert titles["direction"] == "maintain"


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
        / "ibaraki_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1188
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 20
    assert catalog["population"]["fiscal_year"] == 2026
    assert len(catalog["selections"]) == 20
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["area_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 20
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
