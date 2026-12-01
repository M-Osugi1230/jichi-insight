"""Issue #1186: Tochigi Prefecture stage 2 (priority projects / KPIs).

The registration unit is the 15 projects of the prefecture's top-level
plan, the Shin Tochigi Mirai Souzou Plan (adopted on 2026-02-02,
FY2026-FY2030). All 155 published outcome/activity indicators
(成果指標・取組指標) set per project are registered with their
published current values and targets from the plan book's appendix
table (成果指標・取組指標一覧, booklet pp.108-112). The plan
positions the indicators as the subject of progress management through
its evaluation council, but the plan is in its first year and no
progress values are published yet, so no actuals are registered and
every assessment is not_assessable. Project-level budget amounts and a
project-level department list are not published either (the indicator
list's source column names statistical sources, not responsible
departments), so those fields stay explicitly unconnected. Priority
strategy 3 is 健康・共生戦略 as printed in the plan; the stage-1
plan_review's 健康長寿・共生戦略 was corrected in this stage.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tochigi-prefecture"
MID = "jp-local-090000"
PREFIX = "jp-local-090000-project-2026-"
SRC_PAGE = "tochigi-pref-plan-page"
SRC_P2A = "tochigi-pref-plan-part2-a"
SRC_P2B = "tochigi-pref-plan-part2-b"
SRC_IND = "tochigi-pref-plan-indicators"

EXPECTED = [
    ("kodomo-gyutto-tochigi", "こどもぎゅーっとちぎ実現プロジェクト"),
    ("women-youth-activity", "女性・若者活躍応援プロジェクト"),
    ("future-talent-education", "未来を拓く人材育成プロジェクト"),
    ("industry-creation-growth", "未来を築く産業創出・成長プロジェクト"),
    ("agriculture-forestry-vitality", "元気に輝く農林業実現プロジェクト"),
    ("tourism-international-strategy", "とちぎの魅力を生かした観光立県・国際戦略プロジェクト"),
    ("healthy-longevity", "健康長寿いきいきプロジェクト"),
    ("medical-care-community", "地域を支える医療・介護推進プロジェクト"),
    ("inclusive-community", "共に支え、共に生きる社会実現プロジェクト"),
    ("crisis-disaster-management", "危機管理・災害対応力強化プロジェクト"),
    ("safe-land-infrastructure", "いのちと暮らしを守る県土づくりプロジェクト"),
    ("community-safety", "みんなで創る安全・安心プロジェクト"),
    ("hometown-charm-creation", "ふるさとの魅力創造プロジェクト"),
    ("smart-livable-town", "スマートで暮らしやすい「まち」づくりプロジェクト"),
    ("environment-next-generation", "次世代につなぐ環境立県プロジェクト"),
]

# Stage-3 follow-up: each project is linked from exactly one
# governor promise (inferred links; see the stage-3 test).
_TERM = "jp-local-090000-executive-2024-12-09"
EXPECTED_PROMISE_LINKS = [
    f"{_TERM}-promise-001",
    f"{_TERM}-promise-002",
    f"{_TERM}-promise-001",
    f"{_TERM}-promise-004",
    f"{_TERM}-promise-004",
    f"{_TERM}-promise-004",
    f"{_TERM}-promise-003",
    f"{_TERM}-promise-003",
    f"{_TERM}-promise-003",
    f"{_TERM}-promise-003",
    f"{_TERM}-promise-003",
    f"{_TERM}-promise-003",
    f"{_TERM}-promise-005",
    f"{_TERM}-promise-005",
    f"{_TERM}-promise-005",
]
KPI_COUNTS = [9, 11, 12, 11, 13, 12, 10, 14, 9, 6, 9, 11, 10, 9, 9]
STRATEGIES = (
    ["重点戦略1「人づくり戦略」"] * 3
    + ["重点戦略2「産業成長戦略」"] * 3
    + ["重点戦略3「健康・共生戦略」"] * 3
    + ["重点戦略4「安全・安心戦略」"] * 3
    + ["重点戦略5「地域・環境戦略」"] * 3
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
        ROOT / "data" / "catalog" / "tochigi_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {
        SRC_PAGE,
        SRC_P2A,
        SRC_P2B,
        "tochigi-pref-plan-overview",
        SRC_IND,
    }
    for record in records.values():
        assert record["municipality_key"] == "tochigi-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
        assert record["url"].startswith("https://www.pref.tochigi.lg.jp/")
    assert records[SRC_PAGE]["url"].endswith("shinmiraisouzouplan.html")
    assert records[SRC_IND]["url"].endswith("09_shihyouitirann2.pdf")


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
    assert "全155" in joined
    assert "健康・共生戦略" in joined
    assert "not_assessable" in joined
    assert "Stage 2 complete" in review["next_action"]
    assert "Issue #1186" in review["quality_boundary"]


def test_projects_register_all_15_projects() -> None:
    items = projects()
    assert len(items) == 15
    assert [p["id"] for p in items] == [PREFIX + slug for slug, _ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2026
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["parent_policy"] == STRATEGIES[i]
        assert p["series_id"] == (
            f"jp-local-090000-project-series-{EXPECTED[i][0]}"
        )
        part2 = SRC_P2A if i < 6 else SRC_P2B
        assert p["sources"] == [SRC_PAGE, part2]
        assert len(p["kpis"]) == KPI_COUNTS[i]
        # Project-level amounts are not published; the single budget
        # record documents the gap instead of inventing a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2026
        assert "プロジェクト単位の予算額" in record["note"]
        assert p["official_evaluation"] is None
        assert p["responsible_department"] is None
        assert p["target_population"] is None
        # The stage-3 follow-up linked every project to exactly
        # one governor promise (inferred from the pillar and
        # strategy wording); see EXPECTED_PROMISE_LINKS below.
        assert p["related_promise_ids"] == [EXPECTED_PROMISE_LINKS[i]]
        assert "プロジェクトの目標は" in p["purpose"]
        assert "成果指標" in p["purpose"]


def test_kpis_register_all_155_with_published_values() -> None:
    items = kpis()
    assert len(items) == 155
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 155
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["assessment"] == "not_assessable"
        # No progress (actual) values are published yet.
        assert k["actuals"] == []
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_IND, SRC_PAGE]
        assert k["baseline"]["source_ids"] == [SRC_IND]
        assert k["target"]["source_ids"] == [SRC_IND]
        assert k["target"]["status"] == "available"
        assert k["baseline"]["status"] in {"available", "not_published"}
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        assert "not_assessable" in k["definition"]
        assert "新とちぎ未来創造プラン" in k["definition"]


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    marriage = by_id[PREFIX + "kodomo-gyutto-tochigi-kpi-no01"]
    assert marriage["name"] == "婚姻率（人口千人対）"
    assert marriage["baseline"]["value"] == 3.6
    assert marriage["baseline"]["period"] == "2024年"
    assert marriage["target"]["value"] == "現状値より増加"
    assert marriage["target"]["period"] == "2030年"

    waiting = by_id[PREFIX + "kodomo-gyutto-tochigi-kpi-no06"]
    assert waiting["baseline"]["value"] == "（保育所）3人 （放課後）76人（全国14位）"
    assert waiting["baseline"]["period"] == "2025年（保育所）／2024年（放課後）"
    assert waiting["target"]["value"] == "（保育所）0人 （放課後）0人"
    assert waiting["direction"] == "decrease"

    abuse = by_id[PREFIX + "kodomo-gyutto-tochigi-kpi-no07"]
    assert abuse["baseline"]["value"] == 0
    assert abuse["target"]["value"] == 0
    assert abuse["direction"] == "maintain"

    shipments = by_id[PREFIX + "industry-creation-growth-kpi-no01"]
    assert shipments["baseline"]["value"] == 98895
    assert shipments["baseline"]["period"] == "2023年"
    assert shipments["target"]["value"] == 118085
    assert shipments["target"]["period"] == "2029年"
    assert shipments["unit"] == "億円"

    longevity = by_id[PREFIX + "healthy-longevity-kpi-no01"]
    assert longevity["name"] == "健康寿命"
    assert longevity["baseline"]["value"] == "男性73.06年（全国10位） 女性75.36年（全国30位）"
    assert longevity["baseline"]["period"] == "2022年"
    assert longevity["target"]["period"] == "2028年"

    supporters = by_id[PREFIX + "inclusive-community-kpi-no03"]
    assert supporters["name"] == "つながりサポーター養成数"
    assert supporters["baseline"]["status"] == "not_published"
    assert supporters["baseline"]["value"] is None
    assert supporters["target"]["value"] == 4000

    nonattendance = by_id[PREFIX + "future-talent-education-kpi-no07"]
    assert nonattendance["baseline"]["value"] == "小42.3% 中46.2% 高35.2%"
    assert nonattendance["target"]["value"] == "小20.0% 中20.0% 高20.0%"
    assert nonattendance["direction"] == "decrease"

    waste = by_id[PREFIX + "environment-next-generation-kpi-no04"]
    assert waste["baseline"]["value"] == "133千t 一廃56千t 産廃77千t"
    assert waste["target"]["value"] == "120千t 一廃45千t 産廃75千t"
    assert waste["direction"] == "decrease"
    assert waste["unit"] == "千t"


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
        / "tochigi_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1186
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 15
    assert catalog["population"]["fiscal_year"] == 2026
    assert len(catalog["selections"]) == 15
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["area_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 15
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
