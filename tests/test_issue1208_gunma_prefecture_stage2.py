"""Issue #1208: Gunma Prefecture stage 2 (policy pillars / KPIs).

The registration unit is the seven policy pillars of the Basic Plan of
the Shin Gunma Comprehensive Plan (Vision 2021-2040 / Basic Plan
FY2021-FY2030, adopted 2020). The individual measures under each
pillar are roadmap items with no KPIs or official evaluation of their
own, while the KPIs are set per pillar and the prefecture's five-year
review evaluates per pillar, so the pillars are the unit that matches
the plan's own progress-management structure. The plan book's KPI list
(appendix, booklet pp.126-129) prints 55 rows; the prefecture's
five-year review (総括検証結果（詳細）, published 2026) numbers the
KPIs 1-59, splitting four rows into their components (ICT lessons in
elementary/junior-high schools, healthy life expectancy by sex,
recycling rates for general/industrial waste, and the self-directed
learning rate for grade 6 / grade 9), so 59 KPIs are registered under
the prefecture's own numbering. Baselines and targets come from the
plan book's KPI list; actual values and the prefecture's achievement
ratings （達成/8割以上達成/7割以上達成/7割未満/後退） come from the
five-year review and are converted to assessments by a stated rule
(achieved / mostly_achieved / partially_achieved / not_achieved).
Baselines the plan book left as （集計中）, － or a planned first survey
were taken from the review's published baseline values and are
documented per KPI; nothing was zero-filled from the plan book alone.
The Vision's "2026 update" remained a draft （原案） with no formal
adoption confirmed on official pages as of 2026-12-02, so the current
plan is registered as canonical. The stage-1 plan_review's placement
of the pillars in Chapter 4 was corrected to Chapter 3 in this stage.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "gunma-prefecture"
MID = "jp-local-100005"
PREFIX = "jp-local-100005-project-2026-"
SRC_PORTAL = "gunma-pref-plan-portal"
SRC_BOOK = "gunma-pref-plan-booklet"
SRC_REVIEW = "gunma-pref-five-year-review"
SRC_DRAFT = "gunma-pref-vision-update-draft"

EXPECTED = [
    ("digital-transformation", "行政と教育のデジタルトランスフォーメーションの推進", "digital", 6),
    ("disaster-resilience", "災害レジリエンスNo.1の実現", "disaster_prevention", 4),
    ("medical-care-system", "医療提供体制の強化", "health", 4),
    ("citizen-activity-society", "県民総活躍社会の実現", "welfare", 12),
    ("regional-economic-circulation", "地域経済循環の形成", "industry", 18),
    ("co-creation-community", "官民共創コミュニティの育成", "governance", 11),
    ("education-innovation", "教育イノベーションの推進と「始動人」の活躍", "education", 4),
]
KPI_RANGES = [(1, 6), (7, 10), (11, 14), (15, 26), (27, 44), (45, 55), (56, 59)]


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
        ROOT / "data" / "catalog" / "gunma_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {SRC_PORTAL, SRC_BOOK, SRC_REVIEW, SRC_DRAFT}
    for record in records.values():
        assert record["municipality_key"] == "gunma-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PORTAL]["url"] == "https://gunma-v.jp/"
    assert records[SRC_BOOK]["url"].endswith("gvision2040_kihonkeikaku.pdf")
    assert records[SRC_DRAFT]["url"].endswith("716717.pdf")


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
    assert "KPI59件" in joined
    assert "第3章" in joined
    assert "2026年アップデート" in joined
    assert "Stage 2 complete" in review["next_action"]
    assert "Issue #1208" in review["quality_boundary"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    # Stage 1 placed the pillars in Chapter 4; the plan book's table of
    # contents puts them in Chapter 3 (Chapter 4 is sectoral/SDG
    # priority measures), corrected in stage 2.
    assert "第4章は分野別・SDGs別重点施策" in structure["statement"]
    assert "段階2で訂正した" in structure["review_note"]


def test_projects_register_all_7_pillars() -> None:
    items = projects()
    assert len(items) == 7
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t, *_ in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2026
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] is None
        assert p["series_id"] == (
            f"jp-local-100005-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [SRC_PORTAL, SRC_BOOK, SRC_REVIEW]
        assert len(p["kpis"]) == EXPECTED[i][3]
        # Pillar-level amounts are not published; the single budget
        # record documents the gap instead of inventing a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2026
        assert "政策の柱単位の予算額" in record["note"]
        # The prefecture's own five-year summary per pillar is
        # registered as the official evaluation.
        evaluation = p["official_evaluation"]
        assert evaluation is not None
        assert "総括検証結果（詳細）" in evaluation["note"]
        assert "KPI" in evaluation["rating"]
        assert p["responsible_department"] is None
        assert p["target_population"] is None
        # Stage 3 (governor promises, Issue #1208) linked four
        # pillars to bulletin items bidirectionally; the other
        # pillars have no bulletin counterpart and stay unlinked.
        term = "jp-local-100005-executive-2023-07-28"
        expected_links = {
            "co-creation-community": [
                f"{term}-promise-002",
                f"{term}-promise-005",
            ],
            "citizen-activity-society": [f"{term}-promise-004"],
            "disaster-resilience": [f"{term}-promise-005"],
            "regional-economic-circulation": [f"{term}-promise-006"],
        }
        assert p["related_promise_ids"] == expected_links.get(EXPECTED[i][0], [])
        assert "総括評価（詳細）のKPI番号" in p["purpose"]


def test_kpis_register_all_59_with_review_actuals() -> None:
    items = kpis()
    assert len(items) == 59
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 59
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["assessment"] in {
            "achieved",
            "mostly_achieved",
            "partially_achieved",
            "not_achieved",
        }
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_BOOK, SRC_REVIEW]
        # Baselines/targets are published for every KPI; where the
        # plan book printed no baseline value, the baseline comes from
        # the five-year review's published baseline.
        assert k["baseline"]["status"] == "available"
        assert k["baseline"]["value"] is not None
        assert k["baseline"]["source_ids"] in ([SRC_BOOK], [SRC_REVIEW])
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        assert k["target"]["source_ids"] == [SRC_BOOK]
        # Every KPI has exactly one actual from the five-year review.
        assert len(k["actuals"]) == 1
        actual = k["actuals"][0]
        assert actual["status"] == "available"
        assert actual["value"] is not None
        assert actual["source_ids"] == [SRC_REVIEW]
        assert "換算した" in k["definition"]
        assert "担当所属は" in k["definition"]
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    for i, p in enumerate(projects()):
        lo, hi = KPI_RANGES[i]
        assert sorted(by_project[p["id"]]) == list(range(lo, hi + 1))
    counts = {}
    for k in items:
        counts[k["assessment"]] = counts.get(k["assessment"], 0) + 1
    # 達成23 + 8割以上達成19 + 7割以上達成3 + 7割未満3 + 後退11.
    assert counts == {
        "achieved": 23,
        "mostly_achieved": 19,
        "partially_achieved": 3,
        "not_achieved": 14,
    }


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}
    p1 = PREFIX + "digital-transformation"

    digital = by_id[p1 + "-kpi-no01"]
    assert digital["name"] == "行政手続電子化率"
    # The plan book printed （集計中）; the baseline is the five-year
    # review's published 基準値（策定時）.
    assert digital["baseline"]["value"] == 8.3
    assert digital["baseline"]["period"] == "2020年度"
    assert digital["baseline"]["source_ids"] == [SRC_REVIEW]
    assert digital["target"]["value"] == 100
    assert digital["actuals"][0]["value"] == 100
    assert digital["assessment"] == "achieved"

    telework = by_id[p1 + "-kpi-no02"]
    assert telework["baseline"]["value"] == 0.09
    assert telework["target"]["value"] == 2
    assert telework["actuals"][0]["value"] == 0.15
    assert telework["assessment"] == "not_achieved"

    houses = by_id[PREFIX + "disaster-resilience-kpi-no07"]
    assert houses["baseline"]["value"] == 8819
    assert houses["target"]["value"] == 32818
    assert houses["actuals"][0]["value"] == 29393
    assert houses["assessment"] == "mostly_achieved"

    ambulance = by_id[PREFIX + "medical-care-system-kpi-no13"]
    assert ambulance["baseline"]["value"] == "関東最速（36.7分）"
    assert ambulance["target"]["value"] == "関東最速"
    assert ambulance["actuals"][0]["value"] == "関東最速（41.8分）"
    assert ambulance["direction"] == "maintain"
    assert ambulance["assessment"] == "achieved"

    health_m = by_id[PREFIX + "citizen-activity-society-kpi-no19"]
    assert health_m["name"] == "健康寿命（男性）"
    assert health_m["baseline"]["value"] == 72.07
    assert health_m["target"]["value"] == 73.2
    assert health_m["actuals"][0]["value"] == 73.37
    assert health_m["actuals"][0]["period"] == "2022年度"

    transit = by_id[PREFIX + "citizen-activity-society-kpi-no26"]
    assert transit["name"] == "公共交通（鉄道・乗合バス）の利用者数"
    assert transit["baseline"]["value"] == 6308
    assert transit["target"]["value"] == 6308
    assert transit["direction"] == "maintain"
    assert transit["assessment"] == "not_achieved"

    gdp = by_id[PREFIX + "regional-economic-circulation-kpi-no39"]
    assert gdp["name"] == "県内総生産（名目）"
    assert gdp["baseline"]["value"] == 897040
    assert gdp["target"]["value"] == 950000
    assert gdp["actuals"][0]["value"] == 989880
    assert gdp["unit"] == "億円"
    assert "9兆3,000億円" in gdp["definition"]

    exports = by_id[PREFIX + "regional-economic-circulation-kpi-no37"]
    assert exports["baseline"]["value"] == 116
    assert exports["target"]["value"] == 200
    assert exports["actuals"][0]["value"] == 14.7
    assert exports["assessment"] == "not_achieved"

    tourism = by_id[PREFIX + "co-creation-community-kpi-no51"]
    assert tourism["target"]["value"] == "2023年よりも増加"
    assert tourism["actuals"][0]["value"] == 2809
    assert tourism["actuals"][0]["period"] == "2024年"

    sewage = by_id[PREFIX + "co-creation-community-kpi-no55"]
    assert sewage["name"] == "汚水処理人口普及率"
    assert sewage["baseline"]["value"] == 81.8
    assert sewage["target"]["value"] == 88.7

    self_directed = by_id[PREFIX + "education-innovation-kpi-no59"]
    assert self_directed["baseline"]["value"] == 76.2
    assert self_directed["target"]["value"] == 95
    assert self_directed["actuals"][0]["value"] == 78.3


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
            assert embedded["actual"] == k["actuals"][0]["value"]
            assert embedded["assessment"] == k["assessment"]


def test_selection_catalog_covers_population() -> None:
    catalog = load_json(
        ROOT
        / "data"
        / "catalog"
        / "gunma_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1208
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 7
    assert catalog["population"]["fiscal_year"] == 2026
    assert len(catalog["selections"]) == 7
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["area_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 7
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
        assert "2026年アップデート" in joined
        review_basis = next(
            c for c in packet["claims"] if c["field"] == "review_basis"
        )
        assert "所有者本人のレビューではない" in review_basis["statement"]
