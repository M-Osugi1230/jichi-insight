"""Stage 2 (Issue #1333): Saga Prefecture's plan visions/KPIs.

The Saga Prefecture Policy Direction 2023 (adopted August
2023, FY2023-FY2026) is registered in the document's own
structure: its eight future visions and ten priority projects
become 18 projects, with the 26 policy fields and 77 measures
recorded in full in each vision's purpose. The plan book
prints no numeric indicators; the indicators live in the
annual implementation reports as one "direction to aim for"
per measure. The FY2025 report (published September 2026)
yields 86 KPIs after merging wording variants, dropping the
Genkai nuclear-safety measure (the report prints a dash: no
indicator) and de-duplicating the healthy-life-expectancy
indicator printed identically under two measures. The
prefecture sets no numeric targets and publishes no
per-indicator progress grade, so every target is unpublished
and every assessment is not_assessable, while the published
FY2023-FY2025 actuals are registered.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "saga-prefecture"
MID = "jp-local-410000"
PREFIX = f"{MID}-project-2023-"
SRC_PAGE = "saga-pref-plan-page"
SRC_BOOK = "saga-pref-plan-book"
SRC_R7 = "saga-pref-plan-report-r7"
SRC_R6 = "saga-pref-plan-report-r6"
ALL_SOURCES = [SRC_PAGE, SRC_BOOK, SRC_R7, SRC_R6]

# (slug, official title, policy area, KPI count) in plan order.
EXPECTED = [
    ("vision01-protect", "「守ろう！」先どる危機管理 安全・安心のまち",
     "safety", 25),
    ("vision02-support", "「支えよう！」支え合い、寄り添う やさしい地域",
     "welfare", 9),
    ("vision03-nurture", "「育もう！」かかわりあう子育て 笑顔あふれる未来",
     "childcare", 3),
    ("vision04-connect", "「交わろう！」動き出す 人とモノをつなぐネットワーク",
     "transport", 8),
    ("vision05-challenge", "「挑もう！」新たな価値を生み 挑戦を続ける産業",
     "industry", 17),
    ("vision06-create", "「創ろう！」スポーツ新時代の創出 佐賀らしい文化の創造",
     "culture", 4),
    ("vision07-shine", "「輝こう！」いきいきと自発の地域づくり 唯一無二の地",
     "other", 10),
    ("vision08-aspiration", "「志そう！」志を胸に 骨太な人材の育成",
     "education", 10),
    ("priority01-rescue-life", "救える命を救う取組", "safety", 0),
    ("priority02-childcare-saga", "子育てし大県“さが”プロジェクト",
     "childcare", 0),
    ("priority03-mori-kawa-umi", "森川海人っプロジェクト", "environment", 0),
    ("priority04-mountain", "個性あふれる山の輝きの創造", "other", 0),
    ("priority05-walking", "歩くライフスタイル", "health", 0),
    ("priority06-people-industry", "佐賀で輝く人材×産業の創出",
     "industry", 0),
    ("priority07-horticulture888", "さが園芸888運動", "agriculture", 0),
    ("priority08-sports-pyramid", "SAGAスポーツピラミッド構想", "sports", 0),
    ("priority09-exchange-hub", "交流拠点“さが”", "tourism", 0),
    ("priority10-digital-field", "デジタル実証フィールド“さが”",
     "digital", 0),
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
        ROOT / "data" / "catalog" / "saga_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == set(ALL_SOURCES)
    for record in records.values():
        assert record["municipality_key"] == "saga-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"].endswith("kiji00398133/index.html")
    assert records[SRC_BOOK]["url"].endswith("nev3kyjd.pdf")
    assert records[SRC_R7]["url"].endswith("ot0ieclu.pdf")
    assert records[SRC_R6]["url"].endswith("aqe4xr00.pdf")
    assert "b1a96013b5837f73ba99c6535749a4ef76728a14830012f67798d72448831435" in (
        records[SRC_BOOK]["notes"]
    )
    assert "85bb3709446587888e1f70e3583c1b9fcbbcdc263692bee97d20efaa66cda44c" in (
        records[SRC_R7]["notes"]
    )
    assert "e4799c5e182698fbb9e2ffa834d3d234576559e8384a7dc45897a95a6715d05a" in (
        records[SRC_R6]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "saga_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1333
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "saga-prefecture"
    assert catalog["population"]["project_count"] == 18
    assert catalog["population"]["fiscal_year"] == 2023
    assert "77施策" in catalog["population"]["description"]
    assert "86件" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 18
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
    assert "Issue #1333" in review["next_action"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "26施策分野・77施策" in structure["statement"]
    assert "18プロジェクト" in structure["statement"]
    identity = next(
        r for r in review["records"]
        if r["evidence_role"] == "current_plan_identity"
    )
    # The successor document for FY2027 onward was checked and
    # is not yet published.
    assert "未公表" in identity["statement"]
    governance = next(
        r for r in review["records"]
        if r["evidence_role"] == "progress_governance"
    )
    assert "not_assessable" in governance["statement"]


def test_projects_register_all_18_units() -> None:
    items = projects()
    assert len(items) == 18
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
        assert p["parent_policy"] == "佐賀県施策方針2023（2023年度〜2026年度）"
        assert p["series_id"] == f"{MID}-project-series-{EXPECTED[i][0]}"
        assert p["sources"] == ALL_SOURCES
        assert len(p["kpis"]) == EXPECTED[i][3]
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2023
        assert "公表していない" in record["note"]
        assert p["official_evaluation"] is not None
        assert p["official_evaluation"]["direction"] is None
        assert p["official_evaluation"]["rating"] is None
        assert "not_assessable" in p["official_evaluation"]["note"]
        assert p["responsible_department"] is None
        # Promises are not registered for Saga (stage 3 is
        # conditional on a manifesto source; see plan review).
        assert p["related_promise_ids"] == []
        if i < 8:
            assert "登録単位は未来の姿とし" in p["purpose"]
        else:
            assert "KPIは登録していない" in p["purpose"]


def test_kpis_register_all_86_indicators() -> None:
    items = kpis()
    assert len(items) == 86
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 86
    # The prefecture publishes no numeric target and no
    # per-indicator progress grade.
    assert Counter(k["assessment"] for k in items) == Counter({
        "not_assessable": 86,
    })
    assert Counter(k["direction"] for k in items) == Counter({
        "increase": 58,
        "decrease": 14,
        "maintain": 14,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["baseline"]["period"] == "2022年"
        assert k["baseline"]["source_ids"] == [SRC_R7]
        assert k["target"]["period"] == "2026年"
        assert k["target"]["status"] == "not_published"
        assert k["target"]["value"] is None
        assert "not_assessableとし" in k["definition"]
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        for actual in k["actuals"]:
            assert actual["status"] == "available"
            assert actual["source_ids"] == [SRC_R7]
            assert actual["value"] is not None
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    # Six KPIs were cross-checked against the FY2024 report
    # (revisions and in-document inconsistencies).
    assert sum(1 for k in items if k["sources"] == [SRC_R7, SRC_R6]) == 6
    # Six indicators print no baseline (a dash).
    assert sum(
        1 for k in items if k["baseline"]["status"] == "not_published"
    ) == 6
    for i, p in enumerate(projects()):
        if EXPECTED[i][3] == 0:
            assert p["id"] not in by_project
        else:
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
            assert summary["target"] is None
            assert summary["assessment"] == "not_assessable"
            latest = record["actuals"][-1]["value"] if record["actuals"] else None
            assert summary["actual"] == latest


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    first = by_id[PREFIX + "vision01-protect-kpi-no01"]
    assert first["name"].startswith("災害への備えをしている県民の割合")
    assert first["baseline"]["value"] == 64.1
    assert [a["value"] for a in first["actuals"]] == [66.8, 55.8, 45.8]
    assert first["unit"] == "%"

    # The water-supply indicator: the measure page prints cases
    # (件), the vision summary prints households (戸); the cases
    # form is registered and the inconsistency is recorded.
    water = by_id[PREFIX + "vision01-protect-kpi-no14"]
    assert water["unit"] == "件"
    assert water["baseline"]["value"] == 1
    assert [a["value"] for a in water["actuals"]] == [0, 1, 1]
    assert "詳細頁の「件」を採用" in water["definition"]

    # Healthy life expectancy is printed identically under two
    # measures; it is registered once, with FY2024 as the only
    # published actual (publication is once every three years).
    health = by_id[PREFIX + "vision02-support-kpi-no02"]
    assert [a["period"] for a in health["actuals"]] == ["2024年"]
    assert "生涯を通じた健康づくりの推進" in health["definition"]

    # The trunk-road indicator is a milestone list: no baseline
    # value, textual actuals.
    road = by_id[PREFIX + "vision04-connect-kpi-no01"]
    assert road["baseline"]["status"] == "not_published"
    assert len(road["actuals"]) == 3
    assert "鳥栖朝倉線の供用" in road["actuals"][0]["value"]

    # Per-capita income was revised retroactively between the
    # FY2024 and FY2025 reports; the FY2025 values govern.
    income = by_id[PREFIX + "vision05-challenge-kpi-no08"]
    assert income["baseline"]["value"] == "261.1 万円 （20 年）"
    assert "257.8" in income["definition"]

    # The Ariake production figure was an estimate in the
    # FY2024 report and is final in the FY2025 report.
    ariake = by_id[PREFIX + "vision05-challenge-kpi-no06"]
    assert [a["value"] for a in ariake["actuals"]][:2] == [37085, 45139]
    assert "44,765" in ariake["definition"]

    # MICE prints no baseline (the arena opened in 2023).
    mice = by_id[PREFIX + "vision07-shine-kpi-no07"]
    assert mice["baseline"]["status"] == "not_published"
    assert [a["value"] for a in mice["actuals"]] == [10, 9, 9]

    # The lifelong-learning headcount is inconsistent inside
    # the report: 111,425 on the measure page (registered)
    # against 115,832 in the vision summary table.
    manabi = by_id[PREFIX + "vision08-aspiration-kpi-no10"]
    assert [a["value"] for a in manabi["actuals"]] == [105234, 111425, 110545]
    assert "115,832" in manabi["definition"]


def test_evidence_packets_cover_all_projects() -> None:
    items = packets()
    assert len(items) == 18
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
