"""Stage 2 (Issue #1304): Wakayama Prefecture's plan policies/KPIs.

The first-period implementation plan (FY2026-FY2030) of the
Wakayama Prefecture Comprehensive Plan (adopted December
2025) is registered by its six policy pillars, each with the
"main indicators" printed at the head of its chapter-2
section - 29 KPIs in total. The plan starts in FY2026 and no
progress or evaluation material has been published yet, so
every KPI is not_assessable with no actuals.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "wakayama-prefecture"
MID = "jp-local-300004"
PREFIX = f"{MID}-project-2026-"
SRC_PAGE = "wakayama-pref-plan-page"
SRC_OVERVIEW = "wakayama-pref-plan-overview"
SRC_CH2 = "wakayama-pref-plan-ch2-action-plan"
SRC_CH3 = "wakayama-pref-plan-ch3-promotion"
ALL_SOURCES = [SRC_PAGE, SRC_OVERVIEW, SRC_CH2, SRC_CH3]
PARENT = (
    "和歌山県総合計画 実施計画【アクションプラン】"
    "（前期：2026〜2030年度）の政策の6つの柱"
)

# (slug, official title, policy area, KPI count) in plan order.
EXPECTED = [
    ("pillar01-global-engagement", "海外の活力を取り込む", "other", 3),
    ("pillar02-human-investment", "人への投資を強化する", "education", 6),
    ("pillar03-industry-productivity", "産業の創造力と生産性を高める",
     "industry", 6),
    ("pillar04-community-life", "つながりを拡げて、暮らしを守る", "other", 3),
    ("pillar05-inclusive-places", "誰にでも居場所がある社会をつくる",
     "welfare", 4),
    ("pillar06-safety-foundation",
     "安全な社会基盤を築き、さまざまな脅威から命を守る", "safety", 7),
]

# Governor promises registered at stage 3 (Issue #1304) and
# linked bidirectionally, keyed by pillar slug. Pillar 1 has
# no bulletin counterpart and stays unlinked.
GOV_TERM = "jp-local-300004-executive-2025-06-01"
EXPECTED_PROMISE_LINKS = {
    "pillar02-human-investment": [f"{GOV_TERM}-promise-003"],
    "pillar03-industry-productivity": [
        f"{GOV_TERM}-promise-002",
        f"{GOV_TERM}-promise-004",
    ],
    "pillar04-community-life": [
        f"{GOV_TERM}-promise-005",
        f"{GOV_TERM}-promise-006",
    ],
    "pillar05-inclusive-places": [f"{GOV_TERM}-promise-003"],
    "pillar06-safety-foundation": [f"{GOV_TERM}-promise-005"],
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
        ROOT / "data" / "catalog" / "wakayama_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == set(ALL_SOURCES)
    for record in records.values():
        assert record["municipality_key"] == "wakayama-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"].endswith("d00217904.html")
    assert records[SRC_OVERVIEW]["url"].endswith("02sougoukeikaku.pdf")
    assert records[SRC_CH2]["url"].endswith("06sougoukeikaku.pdf")
    assert records[SRC_CH3]["url"].endswith("07sougoukeikaku.pdf")
    assert "e6e5ea77354a33c60c1c4b6a8aa117fe947c23c0aed56b890429213e1c958e99" in (
        records[SRC_OVERVIEW]["notes"]
    )
    assert "23b26e38921c5dbe8869d2af099efcd5947e984d53740b0d6386c912e7097bea" in (
        records[SRC_CH2]["notes"]
    )
    assert "3b5f4106591c9a4cfde1f0f0a41c8316b213bfdfe343d3a9a3fa653f4576e9be" in (
        records[SRC_CH3]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "wakayama_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1304
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "wakayama-prefecture"
    assert catalog["population"]["project_count"] == 6
    assert catalog["population"]["fiscal_year"] == 2026
    assert "29件" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 6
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
    assert "Issue #1304" in review["next_action"]
    identity = next(
        r for r in review["records"]
        if r["evidence_role"] == "current_plan_identity"
    )
    # The formal name rests on the official page, the booklet
    # title and the governor's foreword; the Phase 9 name is a
    # separate layer.
    assert "知事巻頭言" in identity["review_note"]
    assert "和歌山県新総合計画" in identity["review_note"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "主な指標29件" in structure["statement"]
    assert "施策46件" in structure["statement"]
    governance = next(
        r for r in review["records"]
        if r["evidence_role"] == "progress_governance"
    )
    assert "not_assessable" in governance["statement"]


def test_projects_register_all_6_pillars() -> None:
    items = projects()
    assert len(items) == 6
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [
        t for _, t, *_ in EXPECTED
    ]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2026
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == PARENT
        assert p["series_id"] == (
            f"{MID}-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == ALL_SOURCES
        assert len(p["kpis"]) == EXPECTED[i][3]
        # Pillar-level amounts are not published; the single
        # budget record documents the gap instead of inventing
        # a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2026
        assert "政策の柱単位の予算額・決算額を公表していない" in record["note"]
        # No prefectural rating exists at pillar level.
        assert p["official_evaluation"] is not None
        assert p["official_evaluation"]["direction"] is None
        assert p["official_evaluation"]["rating"] is None
        assert "not_assessable" in p["official_evaluation"]["note"]
        # Departments are not printed per pillar in chapter 2.
        assert p["responsible_department"] is None
        assert "KPIは柱単位で登録した" in p["purpose"]
        # Governor promises were registered at stage 3 (Issue
        # #1304) and linked bidirectionally (see
        # EXPECTED_PROMISE_LINKS); the stage-3 test pins the
        # promise side.
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            EXPECTED[i][0], []
        )


def test_kpis_register_all_29_main_indicators() -> None:
    items = kpis()
    assert len(items) == 29
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 29
    # No progress material exists yet: every KPI is
    # not_assessable and carries no actuals.
    assert Counter(k["assessment"] for k in items) == Counter({
        "not_assessable": 29,
    })
    assert Counter(k["direction"] for k in items) == Counter({
        "increase": 26,
        "decrease": 3,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_CH2]
        assert k["actuals"] == []
        assert k["baseline"]["source_ids"] == [SRC_CH2]
        assert k["target"]["source_ids"] == [SRC_CH2]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        assert "評価区分はnot_assessableとし" in k["definition"]
        # Baselines the plan does not print are explicit gaps.
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    # Only the Sphere-standard stockpiling indicator prints no
    # current value.
    assert sum(
        1 for k in items if k["baseline"]["status"] == "not_published"
    ) == 1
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
            assert summary["assessment"] == "not_assessable"
            assert summary["actual"] is None


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    english = by_id[PREFIX + "pillar01-global-engagement-kpi-no01"]
    assert english["baseline"]["value"] == 48.2
    assert english["baseline"]["period"] == "2024年"
    assert english["target"]["value"] == 60
    assert english["target"]["period"] == "2030年度"
    workers = by_id[PREFIX + "pillar01-global-engagement-kpi-no03"]
    assert workers["baseline"]["value"] == 5711
    assert workers["target"]["value"] == 10000

    # The waiting-children target is the printed word "解消",
    # not a zero filled in by the site.
    waiting = by_id[PREFIX + "pillar02-human-investment-kpi-no02"]
    assert waiting["baseline"]["value"] == 148
    assert waiting["target"]["value"] == "解消"
    assert waiting["direction"] == "decrease"
    # Composite indicators keep their paired printed values.
    licence = by_id[PREFIX + "pillar02-human-investment-kpi-no05"]
    assert licence["baseline"]["value"] == "小学校26.3%・中学校17.2%"
    assert licence["target"]["value"] == "小学校43.8%・中学校32.4%"

    # Value added prints the metropolitan figure alongside.
    added = by_id[PREFIX + "pillar03-industry-productivity-kpi-no01"]
    assert added["baseline"]["value"] == 940.8
    assert added["target"]["value"] == 1035.4
    assert "1,012.9万円" in added["definition"]
    # The greenhouse-gas reduction figures are signed values.
    ghg = by_id[PREFIX + "pillar03-industry-productivity-kpi-no02"]
    assert ghg["baseline"]["value"] == -27.6
    assert ghg["target"]["value"] == -46
    assert ghg["direction"] == "decrease"
    assert "▲73%" in ghg["definition"]
    fishery = by_id[PREFIX + "pillar03-industry-productivity-kpi-no05"]
    assert "※1" in fishery["name"]
    assert fishery["baseline"]["value"] == 1114
    assert fishery["target"]["value"] == 1176

    # Healthy life expectancy targets 2035, as printed.
    health = by_id[PREFIX + "pillar04-community-life-kpi-no03"]
    assert health["baseline"]["value"] == "男性71.95歳・女性75.30歳"
    assert health["target"]["value"] == "男性75歳・女性78歳"
    assert health["target"]["period"] == "2035年"

    # The stockpiling indicator: unpublished baseline, verbal
    # target.
    sphere = by_id[PREFIX + "pillar06-safety-foundation-kpi-no02"]
    assert sphere["baseline"]["status"] == "not_published"
    assert sphere["baseline"]["value"] is None
    assert sphere["target"]["value"] == "全市町村"
    assert "算定方法が未整理" in sphere["definition"]
    # Verbal targets are registered as printed.
    crime = by_id[PREFIX + "pillar06-safety-foundation-kpi-no06"]
    assert crime["baseline"]["value"] == 64.7
    assert crime["target"]["value"] == "現在位置（2024年）より高い水準"
    accidents = by_id[PREFIX + "pillar06-safety-foundation-kpi-no07"]
    assert accidents["baseline"]["value"] == 27648
    assert accidents["target"]["value"] == "現在位置（2024年）より減少"
    assert accidents["direction"] == "decrease"


def test_evidence_packets_cover_all_pillars() -> None:
    items = packets()
    assert len(items) == 6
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
