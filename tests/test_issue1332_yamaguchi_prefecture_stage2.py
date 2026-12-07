"""Stage 2 (Issue #1332): Yamaguchi Prefecture's plan projects/KPIs.

The Yamaguchi Mirai Ishin Plan (FY2022-FY2026) is registered
by its twenty Ishin projects under the three reform pillars
of Chapter 5, with all 72 priority measures recorded in full
in each project's purpose and the appendix outcome-indicator
list registered as KPIs in full: 115 numbered indicators
(35 Sangyo Ishin, 18 Daikoryu Ishin, 62 Seikatsu Ishin) plus
18 re-listings, 133 listings in total; printed No.37 covers
two lines (Yamaguchi-Ube Airport domestic and international
services), so the registration is 134 KPI records. Yamaguchi
publishes a per-indicator progress grade in its FY2025
progress management, so actuals are registered and the
assessments are conversions of the prefecture's own star
grades (5 = achieved, 4 = mostly_achieved, 3 = in_progress,
2 = partially_achieved, 1 = not_achieved); the single
unpublished indicator stays not_assessable.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "yamaguchi-prefecture"
MID = "jp-local-350001"
PREFIX = f"{MID}-project-2022-"
SRC_PAGE = "yamaguchi-pref-plan"
SRC_INTRO = "yamaguchi-pref-plan-book-ch5-intro"
SRC_SANGYO = "yamaguchi-pref-plan-book-ch5-sangyo"
SRC_DAIKORYU = "yamaguchi-pref-plan-book-ch5-daikoryu"
SRC_SEIKATSU = "yamaguchi-pref-plan-book-ch5-seikatsu"
SRC_APPENDIX = "yamaguchi-pref-plan-appendix"
SRC_PROGRESS = "yamaguchi-pref-plan-progress-r7"
SRC_PROGRESS_PAGE = "yamaguchi-pref-plan-progress-page"
BODY_SOURCES = (
    [SRC_SANGYO] * 5 + [SRC_DAIKORYU] * 4 + [SRC_SEIKATSU] * 11
)

# (slug, official title, policy area, KPI count) in plan order.
EXPECTED = [
    ("proj01-industry-dx", "新たな価値を創造する産業DXプロジェクト",
     "digital", 8),
    ("proj02-green-growth", "未来へ挑戦するグリーン成長プロジェクト",
     "environment", 4),
    ("proj03-industrial-strength", "時代を勝ち抜く産業力強化プロジェクト",
     "industry", 5),
    ("proj04-sme-power", "中堅・中小企業の「底力」発揮プロジェクト",
     "industry", 11),
    ("proj05-agri-forestry-fisheries", "強い農林水産業育成プロジェクト",
     "agriculture", 14),
    ("proj06-exchange-vitality", "交流拡大による活力創出プロジェクト",
     "transport", 5),
    ("proj07-tourism-creation", "新たな観光県やまぐち創造プロジェクト",
     "tourism", 7),
    ("proj08-market-expansion", "国内外での市場拡大プロジェクト",
     "industry", 4),
    ("proj09-new-people-flow", "新たな人の流れ創出・拡大プロジェクト",
     "other", 4),
    ("proj10-marriage-childcare", "結婚、妊娠・出産、子育て応援プロジェクト",
     "childcare", 6),
    ("proj11-work-style-reform", "「やまぐち働き方改革」推進プロジェクト",
     "employment", 5),
    ("proj12-sustainable-society",
     "次代につなげる持続可能な社会づくり推進プロジェクト", "environment", 3),
    ("proj13-rich-living", "豊かで利便性に優れた暮らしづくり推進プロジェクト",
     "digital", 9),
    ("proj14-people-development", "新たな時代の人づくり推進プロジェクト",
     "education", 9),
    ("proj15-inclusive-society", "誰もがいきいきと輝く地域社会実現プロジェクト",
     "welfare", 12),
    ("proj16-medical-care", "安心を支える医療と介護の充実・強化プロジェクト",
     "health", 5),
    ("proj17-health-promotion", "生涯を通じた健康づくり推進プロジェクト",
     "health", 5),
    ("proj18-disaster-resilient", "災害に強い県づくり推進プロジェクト",
     "disaster_prevention", 9),
    ("proj19-safety-security", "暮らしの安心・安全確保プロジェクト",
     "safety", 5),
    ("proj20-regional-revitalization",
     "人口減少を克服する地域づくり推進プロジェクト", "other", 4),
]
PARENTS = [
    f"やまぐち未来維新プラン（2022年度〜2026年度）第5章「重点的な施策の推進」{pillar}"
    for pillar in (["産業維新"] * 5 + ["大交流維新"] * 4 + ["生活維新"] * 11)
]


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
        ROOT / "data" / "catalog" / "yamaguchi_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {
        SRC_PAGE, SRC_INTRO, SRC_SANGYO, SRC_DAIKORYU, SRC_SEIKATSU,
        SRC_APPENDIX, SRC_PROGRESS, SRC_PROGRESS_PAGE,
    }
    for record in records.values():
        assert record["municipality_key"] == "yamaguchi-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"].endswith("185791.html")
    assert records[SRC_INTRO]["url"].endswith("137362.pdf")
    assert records[SRC_SANGYO]["url"].endswith("139396.pdf")
    assert records[SRC_DAIKORYU]["url"].endswith("139397.pdf")
    assert records[SRC_SEIKATSU]["url"].endswith("139399.pdf")
    assert records[SRC_APPENDIX]["url"].endswith("139400.pdf")
    assert records[SRC_PROGRESS]["url"].endswith("220321.pdf")
    assert records[SRC_PROGRESS_PAGE]["url"].endswith("318600.html")
    assert "f9b264c00dcf2be6cec72041a1259e408340157954f105207a291c8fe5662647" in (
        records[SRC_INTRO]["notes"]
    )
    assert "0a1fd3a3e3ec4439f924ed86c7cf08e42d43ca5443da4b3273875ea3eaf81925" in (
        records[SRC_APPENDIX]["notes"]
    )
    assert "739b65cd62a9f5403c0908f040d8487d5071b0634ea986634866af211a847e9f" in (
        records[SRC_PROGRESS]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "yamaguchi_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1332
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "yamaguchi-prefecture"
    assert catalog["population"]["project_count"] == 20
    assert catalog["population"]["fiscal_year"] == 2022
    assert "成果指標115" in catalog["population"]["description"] \
        or "115指標" in catalog["population"]["description"]
    assert "延べ134件" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 20
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(selections):
        assert sel["policy_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_plan_review_covers_stage2() -> None:
    review = load_json(PKG / "plan_review.json")
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    assert "Stage 2 is complete" in review["next_action"]
    assert "Issue #1332" in review["next_action"]
    identity = next(
        r for r in review["records"]
        if r["evidence_role"] == "current_plan_identity"
    )
    # The successor plan's draft publication date was
    # corrected from 2025 to 2026 at stage 2.
    assert "2026年11月25日" in identity["statement"]
    assert "2025年11月25日" not in identity["statement"]
    assert "訂正した" in identity["review_note"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "重点施策は全72件" in structure["statement"]
    assert "番号付き115件" in structure["statement"]
    assert "延べ134件" in structure["statement"]
    governance = next(
        r for r in review["records"]
        if r["evidence_role"] == "progress_governance"
    )
    assert "★5＝achieved" in governance["statement"]
    assert "not_assessable" in governance["statement"]


def test_projects_register_all_20_projects() -> None:
    items = projects()
    assert len(items) == 20
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [
        t for _, t, *_ in EXPECTED
    ]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2022
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == PARENTS[i]
        assert p["series_id"] == (
            f"{MID}-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [
            SRC_PAGE, SRC_INTRO, BODY_SOURCES[i], SRC_APPENDIX, SRC_PROGRESS,
        ]
        assert len(p["kpis"]) == EXPECTED[i][3]
        # Project-level amounts are not published; the single
        # budget record documents the gap instead of inventing
        # a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2022
        assert "維新プロジェクト単位の予算額・決算額を公表していない" in (
            record["note"]
        )
        # No prefectural rating exists at project level.
        assert p["official_evaluation"] is not None
        assert p["official_evaluation"]["direction"] is None
        assert p["official_evaluation"]["rating"] is None
        assert "指標ごとに進捗状況" in p["official_evaluation"]["note"]
        # Departments are not printed per project.
        assert p["responsible_department"] is None
        assert "登録単位は維新プロジェクトとし" in p["purpose"]
        assert "重点施策（全" in p["purpose"]
        # Gazette promises are registered at stage 3: the
        # links were filled in by the stage-3 PR (16 pairs;
        # see test_issue1332_yamaguchi_prefecture_stage3.py).
        assert isinstance(p["related_promise_ids"], list)


def test_kpis_register_all_134_listings() -> None:
    items = kpis()
    assert len(items) == 134
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 134
    # The prefecture's own star grades, converted: 8 achieved,
    # 36 mostly achieved, 46 in progress, 18 partially
    # achieved, 25 not achieved, and the one unpublished
    # indicator not assessable.
    assert Counter(k["assessment"] for k in items) == Counter({
        "achieved": 8,
        "mostly_achieved": 36,
        "in_progress": 46,
        "partially_achieved": 18,
        "not_achieved": 25,
        "not_assessable": 1,
    })
    assert Counter(k["direction"] for k in items) == Counter({
        "increase": 128,
        "decrease": 6,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_APPENDIX, SRC_PROGRESS]
        assert k["baseline"]["source_ids"] == [SRC_APPENDIX]
        assert k["target"]["source_ids"] == [SRC_APPENDIX]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        if k["assessment"] == "not_assessable":
            assert k["actuals"] == []
            assert "未公表" in k["definition"]
        else:
            assert k["actuals"]
            for actual in k["actuals"]:
                assert actual["source_ids"] == [SRC_PROGRESS]
                assert actual["status"] == "available"
            assert "換算した値" in k["definition"]
            assert "本サイト独自の評価ではない" in k["definition"]
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][3] + 1)
        )


def test_project_kpi_summaries_match_kpi_records() -> None:
    by_id = {k["id"]: k for k in kpis()}
    for p in projects():
        for j, summary in enumerate(p["kpis"], start=1):
            record = by_id[f"{p['id']}-kpi-no{j:02d}"]
            assert summary["name"] == record["name"]
            assert summary["unit"] == record["unit"]
            assert summary["baseline"] == record["baseline"]["value"]
            assert summary["target"] == record["target"]["value"]
            assert summary["assessment"] == record["assessment"]
            if len(record["actuals"]) == 1:
                assert summary["actual"] == record["actuals"][0]["value"]
            else:
                assert summary["actual"] is None


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    first = by_id[PREFIX + "proj01-industry-dx-kpi-no01"]
    assert first["name"] == "先導的プロジェクトによる未来技術導入件数"
    assert first["baseline"]["value"] == 5.0
    assert first["target"]["value"] == 25.0
    assert first["actuals"][0]["value"] == 21.0
    assert first["assessment"] == "mostly_achieved"

    # Printed No.37 is split into its two printed lines.
    domestic = by_id[PREFIX + "proj06-exchange-vitality-kpi-no02"]
    assert "国内定期便" in domestic["name"]
    assert domestic["baseline"]["value"] == 36.0
    assert domestic["target"]["value"] == 100.0
    assert domestic["actuals"][0]["value"] == 87.1
    international = by_id[PREFIX + "proj06-exchange-vitality-kpi-no03"]
    assert "国際便" in international["name"]
    assert international["baseline"]["value"] == 0.0
    assert international["target"]["value"] == 2.0

    # The one unpublished indicator: no actuals, not
    # assessable.
    housing = by_id[PREFIX + "proj18-disaster-resilient-kpi-no07"]
    assert housing["name"] == "住宅の耐震化率"
    assert housing["baseline"]["value"] == 81.2
    assert housing["target"]["value"] == "90%以上"
    assert housing["actuals"] == []
    assert housing["assessment"] == "not_assessable"

    # The plan book's 266 governs over the progress
    # document's 267; the discrepancy is in the definition.
    nurses = [
        k for k in kpis() if "専門研修プログラム新規登録者数" in k["name"]
    ]
    assert len(nurses) == 1
    assert nurses[0]["baseline"]["value"] == 266.0
    assert "267人" in nurses[0]["definition"]
    assert "計画書の印字どおり266人" in nurses[0]["definition"]

    # A cumulative approvals indicator from the appendix.
    approvals = by_id[PREFIX + "proj04-sme-power-kpi-no01"]
    assert approvals["name"] == "地域経済牽引事業計画承認件数"
    assert approvals["baseline"]["value"] == 12.0
    assert approvals["target"]["value"] == 75.0

    # A target the plan prints in ten-thousands is registered
    # in the indicator's unit (people).
    supporters = [
        k for k in kpis() if "YY!ターン" in k["name"]
    ]
    assert len(supporters) == 1
    assert supporters[0]["baseline"]["value"] == 3588.0
    assert supporters[0]["target"]["value"] == 25000.0

    # Composite baselines are registered as printed strings.
    health = by_id[PREFIX + "proj17-health-promotion-kpi-no01"]
    assert health["name"] == "健康寿命"
    assert isinstance(health["baseline"]["value"], str)
    assert "73.31年" in health["baseline"]["value"]
    assert health["target"]["value"] == "延伸させる"
    assert len(health["actuals"]) == 2


def test_evidence_packets_cover_all_projects() -> None:
    items = packets()
    assert len(items) == 20
    assert [p["subject_id"] for p in items] == [
        PREFIX + slug for slug, *_ in EXPECTED
    ]
    for packet in items:
        assert packet["subject_type"] == "project"
        assert packet["id"] == "evidence-" + packet["subject_id"]
        assert packet["review_status"] == "reviewed"
        assert packet["open_questions"]
        claim_types = {c["field"] for c in packet["claims"]}
        assert claim_types == {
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
