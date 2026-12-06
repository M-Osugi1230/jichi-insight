"""Stage 2 (Issue #1285): Shiga Prefecture's plan policies/KPIs.

The second-period implementation plan's thirteen policies are
registered as projects, each with the policy targets printed
in its policy-target table (80 KPIs on a listing basis).
Baselines, targets and FY2023/FY2024 actuals come from the
prefecture's FY2024 implementation status report; every name,
baseline and final target was cross-checked against the
policy-targets snapshot as of April 2026. Assessments are a
documented conversion of the prefecture's own progress
categories (arrows against the plan-adoption baseline):
up = in_progress, down = not_achieved.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "shiga-prefecture"
MID = "jp-local-250007"
PREFIX = f"{MID}-project-2023-"
SRC_PAGE = "shiga-pref-plan-page"
SRC_BOOK = "shiga-pref-plan2-book"
SRC_TARGETS = "shiga-pref-plan2-targets-202604"
SRC_PROGRESS = "shiga-pref-progress-fy2024"
PARENT = "滋賀県基本構想実施計画（第2期）「健康しが」の13の政策の柱"

# Governor promises were registered at stage 3 (Issue #1285)
# and linked bidirectionally to 12 of the 13 policies (29
# pairs); the stage-3 test pins the promise side. Policy 10
# (agriculture) has no bulletin counterpart.
_TERM = "jp-local-250007-executive-2026-07-20"
EXPECTED_PROMISE_LINKS = {
    "policy01-health": [
        f"{_TERM}-promise-001",
        f"{_TERM}-promise-002",
        f"{_TERM}-promise-003",
        f"{_TERM}-promise-004",
        f"{_TERM}-promise-005",
        f"{_TERM}-promise-006",
        f"{_TERM}-promise-020",
        f"{_TERM}-promise-027",
    ],
    "policy02-children": [f"{_TERM}-promise-018", f"{_TERM}-promise-019"],
    "policy03-education": [f"{_TERM}-promise-019"],
    "policy04-coexistence": [
        f"{_TERM}-promise-021",
        f"{_TERM}-promise-022",
        f"{_TERM}-promise-023",
    ],
    "policy05-infrastructure": [f"{_TERM}-promise-009"],
    "policy06-transport": [f"{_TERM}-promise-007"],
    "policy07-safety": [f"{_TERM}-promise-012"],
    "policy08-industry": [
        f"{_TERM}-promise-008",
        f"{_TERM}-promise-020",
        f"{_TERM}-promise-026",
    ],
    "policy09-tourism": [
        f"{_TERM}-promise-004",
        f"{_TERM}-promise-010",
        f"{_TERM}-promise-011",
    ],
    "policy11-lake-environment": [
        f"{_TERM}-promise-013",
        f"{_TERM}-promise-014",
        f"{_TERM}-promise-015",
    ],
    "policy12-climate": [f"{_TERM}-promise-016", f"{_TERM}-promise-017"],
    "policy13-learning": [f"{_TERM}-promise-025"],
}

# (slug, official title, policy area, KPI count) in plan order.
EXPECTED = [
    ("policy01-health", "からだとこころの健康づくり", "health", 9),
    ("policy02-children", "子どもを真ん中においた社会づくり", "childcare", 5),
    ("policy03-education",
     "生きる力・確かな学力の向上と笑顔あふれる学校づくり", "education", 6),
    ("policy04-coexistence",
     "「自分らしさ」が大切にされ、誰もが活躍できる共生社会づくり",
     "welfare", 5),
    ("policy05-infrastructure", "暮らしを支え豊かにする基盤づくり",
     "infrastructure", 10),
    ("policy06-transport",
     "人々の幸せと地域の健康を支える交通まちづくり", "transport", 2),
    ("policy07-safety", "安全・安心な地域づくり", "safety", 6),
    ("policy08-industry", "経営基盤の強化と次世代の産業の創出",
     "industry", 3),
    ("policy09-tourism",
     "滋賀ならではのツーリズム「シガリズム」の推進と地域の活力づくり",
     "tourism", 4),
    ("policy10-agriculture",
     "持続可能な農林水産業の確立と農山漁村の多面的価値の発揮",
     "agriculture", 10),
    ("policy11-lake-environment",
     "琵琶湖をとりまく環境の保全再生と自然の恵みの活用",
     "environment", 10),
    ("policy12-climate", "気候変動への対応と環境負荷の低減",
     "environment", 5),
    ("policy13-learning",
     "持続可能な社会を支える学びと暮らしの定着、国際的な協調と協力",
     "education", 5),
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
        ROOT / "data" / "catalog" / "shiga_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {SRC_PAGE, SRC_BOOK, SRC_TARGETS, SRC_PROGRESS}
    for record in records.values():
        assert record["municipality_key"] == "shiga-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"].endswith("ca00/8588.html")
    assert records[SRC_BOOK]["url"].endswith("5487336_1.pdf")
    assert "001e14084e70e4a94d7a5f50a96671f3f069b30fbfc3c737b7e10975" in (
        records[SRC_BOOK]["notes"]
    )
    assert records[SRC_TARGETS]["url"].endswith("5628138.pdf")
    assert "4fd4e37c97626a721721ce5ef474360a617c50136959d0336fd9d8b4" in (
        records[SRC_TARGETS]["notes"]
    )
    assert records[SRC_PROGRESS]["url"].endswith("5573687.pdf")
    assert "f71345f6f4c17eb164ceb79e381529f2c87815ca661661238175bb7c2" in (
        records[SRC_PROGRESS]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "shiga_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1285
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "shiga-prefecture"
    assert catalog["population"]["project_count"] == 13
    assert catalog["population"]["fiscal_year"] == 2023
    assert "80件" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 13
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
    assert "Stage 2 complete" in review["next_action"]
    assert "Issue #1285" in review["next_action"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "政策目標80件（掲載ベース）をKPIとして全件登録した" in (
        structure["statement"]
    )


def test_projects_register_all_13_policies() -> None:
    items = projects()
    assert len(items) == 13
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [
        t for _, t, *_ in EXPECTED
    ]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2023
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == PARENT
        assert p["series_id"] == (
            f"{MID}-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [
            SRC_PAGE, SRC_BOOK, SRC_TARGETS, SRC_PROGRESS
        ]
        assert len(p["kpis"]) == EXPECTED[i][3]
        # Policy-level amounts are not published; the single
        # budget record documents the gap instead of inventing
        # a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2023
        assert "政策単位の予算額・決算額を公表していない" in record["note"]
        # The prefecture publishes progress categories per KPI,
        # not a per-policy rating, so the direction stays null.
        assert p["official_evaluation"] is not None
        assert p["official_evaluation"]["direction"] is None
        assert p["official_evaluation"]["rating"] is None
        assert "進捗状況（対：策定時）" in p["official_evaluation"]["note"]
        # Departments are published per measure, not per
        # policy; the measures and their departments are in
        # the purpose text.
        assert p["responsible_department"] is None
        assert "施策の展開" in p["purpose"]
        # Governor promises were registered at stage 3 (Issue
        # #1285) and linked bidirectionally (see
        # EXPECTED_PROMISE_LINKS); the stage-3 test pins the
        # promise side.
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            EXPECTED[i][0], []
        )


def test_kpis_register_all_80_listed_targets() -> None:
    items = kpis()
    assert len(items) == 80
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 80
    # The converted categories: the FY2024 report prints no
    # "unchanged" arrow, so every KPI converts to in_progress
    # (43) or not_achieved (37).
    assert Counter(k["assessment"] for k in items) == Counter({
        "in_progress": 43,
        "not_achieved": 37,
    })
    # Seven listings carry the revised (April 2026) target:
    # the wastewater rate under two policies, two tourism
    # targets, and three agriculture targets.
    revised = [
        k for k in items
        if k["target"]["source_ids"] == [SRC_PROGRESS, SRC_TARGETS]
    ]
    assert len(revised) == 7
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_TARGETS, SRC_PROGRESS]
        assert k["baseline"]["source_ids"] == [SRC_PROGRESS]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        if k not in revised:
            assert k["target"]["source_ids"] == [SRC_TARGETS]
        # The assessment is a documented conversion of the
        # prefecture's own progress categories.
        assert "本サイト独自の評価ではない" in k["definition"]
        assert "↗をin_progress、↘をnot_achievedに換算した" in (
            k["definition"]
        )
        # Baselines the plan does not print are explicit gaps.
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        # Two actuals per KPI (FY2023 and FY2024 columns, or
        # their annotated data years).
        assert len(k["actuals"]) == 2
        for actual in k["actuals"]:
            assert actual["source_ids"] == [SRC_PROGRESS]
            assert actual["status"] == "available"
            assert actual["value"] is not None
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    assert sum(
        1 for k in items if k["baseline"]["status"] == "not_published"
    ) == 3
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][3] + 1)
        )


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    # Revised target (wastewater coverage): the April 2026
    # snapshot's 99.35 percent is registered under both
    # policies that list the indicator.
    for slug in ("policy05-infrastructure", "policy11-lake-environment"):
        hits = [
            k for k in kpis()
            if k["project_id"] == PREFIX + slug
            and k["name"].startswith("汚水処理人口普及率")
        ]
        assert len(hits) == 1
        assert hits[0]["target"]["value"] == 99.35
        assert hits[0]["target"]["period"] == "2026年度"
        assert "99.81%" in hits[0]["definition"]
        assert hits[0]["assessment"] == "in_progress"

    # Tourism targets are the revised 2027 values.
    visitors = by_id[PREFIX + "policy09-tourism-kpi-no02"]
    assert visitors["baseline"]["value"] == 37007374
    assert visitors["target"]["value"] == 60000000
    assert visitors["target"]["period"] == "2027年"
    assert "59,000,000" in visitors["definition"]
    spend = by_id[PREFIX + "policy09-tourism-kpi-no03"]
    assert spend["target"]["value"] == 2514
    assert "2,227億円" in spend["definition"]

    # The Kiramizuki area: revised target, unpublished
    # baseline.
    rice = by_id[PREFIX + "policy10-agriculture-kpi-no04"]
    assert rice["baseline"]["status"] == "not_published"
    assert rice["baseline"]["value"] is None
    assert rice["target"]["value"] == 320
    assert "1,000ha" in rice["definition"]
    # Targets set by the FY2025 agriculture-plan review.
    hort = by_id[PREFIX + "policy10-agriculture-kpi-no05"]
    assert hort["target"]["value"] == 167
    assert hort["target"]["period"] == "2025年"
    beef = by_id[PREFIX + "policy10-agriculture-kpi-no06"]
    assert beef["target"]["value"] == 17250

    # Waiting-list children: target zero, actuals rising.
    waiting = by_id[PREFIX + "policy02-children-kpi-no04"]
    assert waiting["baseline"]["value"] == 118
    assert waiting["target"]["value"] == 0
    assert waiting["actuals"][-1]["value"] == 353
    assert waiting["assessment"] == "not_achieved"

    # Composite indicators adopt the slowest component.
    health = by_id[PREFIX + "policy01-health-kpi-no04"]
    assert health["assessment"] == "not_achieved"
    assert "最も進捗が遅れている構成要素" in health["definition"]
    gap = by_id[PREFIX + "policy03-education-kpi-no04"]
    assert gap["assessment"] == "not_achieved"
    assert "最も進捗が遅れている構成要素" in gap["definition"]
    overtime = by_id[PREFIX + "policy03-education-kpi-no05"]
    assert overtime["assessment"] == "in_progress"

    # The greenhouse-gas target is the 2030 goal beyond the
    # plan period.
    ghg = by_id[PREFIX + "policy12-climate-kpi-no03"]
    assert ghg["baseline"]["value"] == 1106
    assert ghg["target"]["value"] == 711
    assert ghg["target"]["period"] == "2030年度"

    # Indicators listed under several policies are registered
    # per listing.
    nature = [
        k for k in kpis()
        if k["name"].startswith("琵琶湖や山といった身近な自然や環境")
    ]
    assert len(nature) == 4
    inclusive = [
        k for k in kpis() if k["name"] == "共生社会になっていると感じる人の割合"
    ]
    assert len(inclusive) == 3
    assert {k["project_id"] for k in inclusive} == {
        PREFIX + "policy02-children",
        PREFIX + "policy03-education",
        PREFIX + "policy04-coexistence",
    }


def test_evidence_packets_cover_all_policies() -> None:
    items = packets()
    assert len(items) == 13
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
