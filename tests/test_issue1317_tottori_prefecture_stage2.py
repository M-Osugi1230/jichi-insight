"""Stage 2 (Issue #1317): Tottori Prefecture's strategy chapters/KPIs.

The "Kagayaku Tottori Sozo Comprehensive Strategy"
(FY2024-FY2027), Tottori's local comprehensive strategy, is
registered by its four chapters, each with the KPIs printed
in the table at the end of the chapter - 44 KPIs in total.
The prefecture publishes no per-indicator progress
evaluation for the current strategy, so every KPI is
not_assessable with no actuals.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "tottori-prefecture"
MID = "jp-local-310000"
PREFIX = f"{MID}-project-2024-"
SRC_PAGE = "tottori-pref-strategy-page"
SRC_P1 = "tottori-pref-strategy-part1"
SRC_P2 = "tottori-pref-strategy-part2"
ALL_SOURCES = [SRC_PAGE, SRC_P1, SRC_P2]
PARENT = "輝く鳥取創造総合戦略（2024〜2027年度）の4つの章"

# (slug, official title, policy area, KPI count) in plan order.
EXPECTED = [
    ("chapter01-nature-ism", "豊かな自然でのびのび鳥取らしく生きる",
     "other", 15),
    ("chapter02-community", "人々の絆が結ばれた鳥取のまちに住む",
     "other", 17),
    ("chapter03-rhythm", "幸せを感じながら鳥取の時を楽しむ",
     "other", 9),
    ("chapter04-digital-reform", "デジタル技術を活用した行財政改革",
     "digital", 3),
]

GOV_TERM = "jp-local-310000-executive-2023-04-13"
# Governor promises were registered at stage 3 (Issue #1317)
# and linked to the chapters bidirectionally.
EXPECTED_PROMISE_LINKS = {
    "chapter01-nature-ism": [
        f"{GOV_TERM}-promise-{n:03d}"
        for n in (5, 6, 9, 10, 11, 12, 19, 20, 21, 33)
    ],
    "chapter02-community": [
        f"{GOV_TERM}-promise-{n:03d}"
        for n in (
            2, 4, 8, 13, 14, 15, 16, 17, 18, 24,
            26, 27, 28, 29, 30, 31, 32, 33, 34, 36,
        )
    ],
    "chapter03-rhythm": [
        f"{GOV_TERM}-promise-{n:03d}" for n in (2, 3, 4, 5, 8, 22)
    ],
    "chapter04-digital-reform": [
        f"{GOV_TERM}-promise-{n:03d}" for n in (7, 35)
    ],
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
        ROOT / "data" / "catalog" / "tottori_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == set(ALL_SOURCES)
    for record in records.values():
        assert record["municipality_key"] == "tottori-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"] == (
        "https://www.pref.tottori.lg.jp/316798.htm"
    )
    assert records[SRC_P1]["url"].endswith("senryaku1.pdf")
    assert records[SRC_P2]["url"].endswith("senryaku2.pdf")
    assert "c83c99ff6ac046118b50ace679b5a7c799bae21c437899d3825511c87a4a8224" in (
        records[SRC_P1]["notes"]
    )
    assert "449b95a8241bd5413caade4fc7d040cd2753b3e650323a13549e11f6c875614d" in (
        records[SRC_P2]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "tottori_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1317
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "tottori-prefecture"
    assert catalog["population"]["project_count"] == 4
    assert catalog["population"]["fiscal_year"] == 2024
    assert "44件" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 4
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
    assert "Issue #1317" in review["next_action"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "KPI全44件" in structure["statement"]
    assert "36個のKPI" in structure["statement"]
    governance = next(
        r for r in review["records"]
        if r["evidence_role"] == "progress_governance"
    )
    assert "not_assessable" in governance["statement"]


def test_projects_register_all_4_chapters() -> None:
    items = projects()
    assert len(items) == 4
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [
        t for _, t, *_ in EXPECTED
    ]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2024
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == PARENT
        assert p["series_id"] == (
            f"{MID}-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == ALL_SOURCES
        assert len(p["kpis"]) == EXPECTED[i][3]
        # Chapter-level amounts are not published; the single
        # budget record documents the gap instead of inventing
        # a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2024
        assert "章単位の予算額・決算額を公表していない" in record["note"]
        # No prefectural rating exists at chapter level.
        assert p["official_evaluation"] is not None
        assert p["official_evaluation"]["direction"] is None
        assert p["official_evaluation"]["rating"] is None
        assert "not_assessable" in p["official_evaluation"]["note"]
        # Departments are not printed per chapter.
        assert p["responsible_department"] is None
        assert "KPIは章単位で登録した" in p["purpose"]
        # Governor promises were registered at stage 3 (Issue
        # #1317) and linked bidirectionally (see
        # EXPECTED_PROMISE_LINKS); the stage-3 test pins the
        # promise side.
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            EXPECTED[i][0], []
        )


def test_purposes_record_all_items_subsections_directions() -> None:
    items = projects()
    # Item, subsection and direction counts per chapter,
    # counted from the strategy booklet itself.
    assert "項目は3件" in items[0]["purpose"]
    assert "区分は11件" in items[0]["purpose"]
    assert "取組の方向性は29件" in items[0]["purpose"]
    assert "具体的施策は129件" in items[0]["purpose"]
    assert "項目は3件" in items[1]["purpose"]
    assert "区分は18件" in items[1]["purpose"]
    assert "取組の方向性は48件" in items[1]["purpose"]
    assert "具体的施策は183件" in items[1]["purpose"]
    assert "項目は3件" in items[2]["purpose"]
    assert "区分は6件" in items[2]["purpose"]
    assert "取組の方向性は23件" in items[2]["purpose"]
    assert "具体的施策は83件" in items[2]["purpose"]
    assert "区分は2件" in items[3]["purpose"]
    assert "取組の方向性は7件" in items[3]["purpose"]
    assert "具体的施策は24件" in items[3]["purpose"]
    # The duplicated printed direction number in chapter III
    # is disclosed, not silently renumbered.
    assert "重複して印字されている" in items[2]["purpose"]


def test_kpis_register_all_44_indicators() -> None:
    items = kpis()
    assert len(items) == 44
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 44
    # No per-indicator progress evaluation is published:
    # every KPI is not_assessable and carries no actuals.
    assert Counter(k["assessment"] for k in items) == Counter({
        "not_assessable": 44,
    })
    assert Counter(k["direction"] for k in items) == Counter({
        "increase": 42,
        "decrease": 2,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_P2]
        assert k["actuals"] == []
        assert k["baseline"]["source_ids"] == [SRC_P2]
        assert k["target"]["source_ids"] == [SRC_P2]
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
    # Six indicators print no baseline value (a dash).
    assert sum(
        1 for k in items if k["baseline"]["status"] == "not_published"
    ) == 6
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

    tourism = by_id[PREFIX + "chapter01-nature-ism-kpi-no01"]
    assert tourism["baseline"]["value"] == 795
    assert tourism["baseline"]["period"] == "令和4年度"
    assert tourism["target"]["value"] == 1100
    assert tourism["target"]["period"] == "2027年度"
    inbound = by_id[PREFIX + "chapter01-nature-ism-kpi-no02"]
    assert inbound["baseline"]["value"] == 12400
    assert inbound["target"]["value"] == 300000
    museum = by_id[PREFIX + "chapter01-nature-ism-kpi-no04"]
    assert museum["baseline"]["status"] == "not_published"
    assert museum["baseline"]["value"] is None
    assert museum["target"]["value"] == 20
    timber = by_id[PREFIX + "chapter01-nature-ism-kpi-no10"]
    assert timber["baseline"]["value"] == 28.8
    assert timber["baseline"]["period"] == "令和3年度"
    assert timber["target"]["value"] == 40

    # The waiting-children target is the printed word "ゼロ",
    # not a zero filled in by the site.
    waiting = by_id[PREFIX + "chapter02-community-kpi-no01"]
    assert waiting["baseline"]["value"] == 7
    assert waiting["target"]["value"] == "ゼロ"
    assert waiting["direction"] == "decrease"
    # The academic-achievement indicator is composite: the
    # five printed subject values and the verbal target are
    # registered as printed.
    grades = by_id[PREFIX + "chapter02-community-kpi-no04"]
    assert "中学校英語42〔全国：45.6〕" in grades["baseline"]["value"]
    assert grades["target"]["value"] == "全学年全教科で全国平均を上回る"
    # The app-participants target is a plan-period cumulative.
    app = by_id[PREFIX + "chapter02-community-kpi-no07"]
    assert app["baseline"]["status"] == "not_published"
    assert app["target"]["value"] == 10000
    assert app["target"]["period"] == "2024〜2027年度"
    cancer = by_id[PREFIX + "chapter02-community-kpi-no13"]
    assert cancer["baseline"]["value"] == 73.7
    assert cancer["target"]["value"] == 64.0
    assert cancer["direction"] == "decrease"
    supporters = by_id[PREFIX + "chapter02-community-kpi-no14"]
    assert supporters["baseline"]["value"] == 624848
    assert supporters["target"]["value"] == 750000

    migrants = by_id[PREFIX + "chapter03-rhythm-kpi-no01"]
    assert migrants["baseline"]["value"] == 2103
    assert migrants["target"]["value"] == 3000
    investment = by_id[PREFIX + "chapter03-rhythm-kpi-no02"]
    assert investment["target"]["value"] == 100
    assert investment["target"]["period"] == "2024〜2027年度"
    wifi = by_id[PREFIX + "chapter03-rhythm-kpi-no08"]
    assert wifi["baseline"]["value"] == 69
    assert wifi["target"]["value"] == 100

    online = by_id[PREFIX + "chapter04-digital-reform-kpi-no01"]
    assert online["baseline"]["status"] == "not_published"
    assert online["baseline"]["value"] is None
    assert online["target"]["value"] == 100
    rpa = by_id[PREFIX + "chapter04-digital-reform-kpi-no02"]
    assert rpa["baseline"]["value"] == 10000
    assert rpa["target"]["value"] == 14000


def test_evidence_packets_cover_all_projects() -> None:
    items = packets()
    assert len(items) == 4
    project_ids = {p["id"] for p in projects()}
    for packet in items:
        assert packet["subject_id"] in project_ids
        assert packet["subject_type"] == "project"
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
        basis = next(
            c for c in packet["claims"] if c["field"] == "review_basis"
        )
        assert "44件" in basis["statement"]
