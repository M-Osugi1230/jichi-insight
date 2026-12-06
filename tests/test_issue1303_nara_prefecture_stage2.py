"""Stage 2 (Issue #1303): Nara Prefecture's plan fields/KPIs.

The prefecture's top-level framework is the Nara Prefecture
Policy Collection (FY2026 edition), not a conventional
comprehensive plan. Its eighteen fields are registered as
projects, each with its headline target indicator plus every
row of its "main measures and indicators" table (107 KPIs on
a listing basis). The prefecture publishes no per-indicator
progress category for the collection, so every assessment is
not_assessable. Values were read from the current
whole-volume PDF linked from the official collection pages;
the file recorded at stage 1 (March 2026) has been replaced
on the prefecture's site.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "nara-prefecture"
MID = "jp-local-290009"
PREFIX = f"{MID}-project-2026-"
SRC_PAGE = "nara-pref-seisakushu-page"
SRC_R8 = "nara-pref-seisakushu-r8"
SRC_R7 = "nara-pref-seisakushu-r7"
G1 = "奈良県政策集＜令和8年度版＞「I 県民や事業者の安心と暮らしへの責任（3つの責任）」"
G2 = "奈良県政策集＜令和8年度版＞「II 奈良県の子ども、若者の未来への責任（3つの責任）」"
G3 = "奈良県政策集＜令和8年度版＞「III 豊かで活力ある奈良県を創る責任（3つの責任）」"
G4 = "奈良県政策集＜令和8年度版＞「IV 3つの責任をしっかり果たすために」"

# (slug, official title, policy area, parent, KPI count) in
# the collection's printed order.
EXPECTED = [
    ("field01-safety", "安全・安心の確保", "safety", G1, 7),
    ("field02-welfare", "福祉の充実", "welfare", G1, 6),
    ("field03-medical-care", "医療の充実", "health", G1, 5),
    ("field04-children-women", "こども・子育て支援の充実、女性活躍の推進",
     "childcare", G2, 10),
    ("field05-education", "教育の充実", "education", G2, 5),
    ("field06-decarbonization", "脱炭素社会の実現", "environment", G3, 6),
    ("field07-industry-commerce", "工業・商業の振興", "industry", G3, 9),
    ("field08-tourism", "観光の振興", "tourism", G3, 5),
    ("field09-food-agriculture", "食と農の振興", "agriculture", G3, 7),
    ("field10-forestry", "林業の振興", "agriculture", G3, 5),
    ("field11-culture", "文化の振興", "culture", G3, 6),
    ("field12-sports", "スポーツの振興", "sports", G3, 5),
    ("field13-southern-eastern", "南部東部地域の振興", "other", G3, 5),
    ("field14-infrastructure", "県発展のための基盤整備",
     "infrastructure", G4, 7),
    ("field15-machizukuri", "まちづくりの推進", "other", G4, 8),
    ("field16-wide-area-cooperation", "広域での連携", "governance", G4, 3),
    ("field17-work-style", "県庁の働き方・職場環境改革の推進",
     "governance", G4, 4),
    ("field18-administrative-reform", "徹底した行財政改革",
     "finance", G4, 4),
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
        ROOT / "data" / "catalog" / "nara_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {SRC_PAGE, SRC_R8, SRC_R7}
    for record in records.values():
        assert record["municipality_key"] == "nara-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"].endswith(
        "seisaku/sekinin/index.html"
    )
    assert records[SRC_R8]["url"].endswith("20260925181102.pdf")
    assert "667bc242f1501f0917d87a44a256edadbc112d" in (
        records[SRC_R8]["notes"]
    )
    # The stage-1 file was replaced on the prefecture's site;
    # the replacement is documented in the catalog.
    assert "20260310092157.pdf" in records[SRC_R8]["notes"]
    assert records[SRC_R7]["url"].endswith("r7_seisaku.pdf")
    assert "b9245ec44566e90b4514430b12455754e3d7cc3" in (
        records[SRC_R7]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "nara_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1303
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "nara-prefecture"
    assert catalog["population"]["project_count"] == 18
    assert catalog["population"]["fiscal_year"] == 2026
    assert "107件" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 18
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(selections):
        assert sel["field_number"] == i + 1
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
    assert "Issue #1303" in review["next_action"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "指標107件（掲載ベース）をKPIとして全件登録した" in (
        structure["statement"]
    )


def test_projects_register_all_18_fields() -> None:
    items = projects()
    assert len(items) == 18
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
        assert p["parent_policy"] == EXPECTED[i][3]
        assert p["series_id"] == (
            f"{MID}-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [SRC_PAGE, SRC_R8, SRC_R7]
        assert len(p["kpis"]) == EXPECTED[i][4]
        # Field-level amounts are not published; the single
        # budget record documents the gap instead of inventing
        # a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2026
        assert "分野単位の予算額・決算額を公表していない" in record["note"]
        # The prefecture publishes no field-level rating and
        # no per-indicator progress category.
        assert p["official_evaluation"] is not None
        assert p["official_evaluation"]["direction"] is None
        assert p["official_evaluation"]["rating"] is None
        assert "not_assessable" in p["official_evaluation"]["note"]
        # Departments are not printed per field in the
        # collection; the measures are in the purpose text.
        assert p["responsible_department"] is None
        assert "主な施策" in p["purpose"]
        # No promises are registered for Nara (the bulletin
        # was not found at stage 1), so no links exist yet.
        assert p["related_promise_ids"] == []


def test_kpis_register_all_107_listed_indicators() -> None:
    items = kpis()
    assert len(items) == 107
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 107
    # The prefecture publishes no progress category for the
    # collection's indicators, so nothing is converted.
    assert Counter(k["assessment"] for k in items) == Counter({
        "not_assessable": 107,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert "本サイト独自の達成判定は行わない" in k["definition"]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        if k["id"] == PREFIX + "field07-industry-commerce-kpi-no01":
            # The one KPI whose definition documents the
            # previous edition's target cites both editions.
            assert k["sources"] == [SRC_R8, SRC_R7]
            assert k["target"]["source_ids"] == [SRC_R8, SRC_R7]
        else:
            assert k["sources"] == [SRC_R8]
            assert k["target"]["source_ids"] == [SRC_R8]
        assert k["baseline"]["source_ids"] == [SRC_R8]
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        assert len(k["actuals"]) == 1
        actual = k["actuals"][0]
        assert actual["source_ids"] == [SRC_R8]
        assert actual["status"] == "available"
        assert actual["value"] is not None
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    # Only the greenhouse-gas rate prints no baseline value.
    assert sum(
        1 for k in items if k["baseline"]["status"] == "not_published"
    ) == 1
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][4] + 1)
        )


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    # Field 1 headline: disaster casualties kept at zero.
    f1 = by_id[PREFIX + "field01-safety-kpi-no01"]
    assert f1["baseline"]["value"] == 0
    assert f1["actuals"][0]["value"] == 0
    assert f1["target"]["value"] == "低水準を維持"
    assert f1["direction"] == "maintain"

    # Field 6 headline: the reduction rate prints no baseline
    # (measured against FY2013); the 2030 interim target is
    # registered.
    f6 = by_id[PREFIX + "field06-decarbonization-kpi-no01"]
    assert f6["baseline"]["status"] == "not_published"
    assert f6["baseline"]["value"] is None
    assert f6["actuals"][0]["value"] == 26.8
    assert f6["target"]["value"] == 45.9
    assert f6["target"]["period"] == "令和12年度"

    # Field 7 headline: the revised target (real basis,
    # FY2029, 4.1 trillion yen). The chart's FY2019 baseline
    # is 3.81, not the FY2020 dip of 3.64.
    f7 = by_id[PREFIX + "field07-industry-commerce-kpi-no01"]
    assert f7["baseline"]["value"] == 3.81
    assert f7["baseline"]["period"] == "令和元年度"
    assert f7["actuals"][0]["value"] == 3.83
    assert f7["target"]["value"] == 4.1
    assert f7["target"]["period"] == "令和11年度"
    assert "4兆4,000億円" in f7["definition"]
    # The in-file correction note (R8.9.28) is documented.
    visits = by_id[PREFIX + "field07-industry-commerce-kpi-no08"]
    assert visits["baseline"]["value"] == "年間204回"
    assert "R8.9.28修正" in visits["definition"]

    # Field 2: the medical-expense ceiling is registered at
    # its printed upper bound.
    med = by_id[PREFIX + "field02-welfare-kpi-no06"]
    assert med["target"]["value"] == 5616
    assert "5,616億円以下" in med["definition"]

    # Field 17 headline: staff satisfaction.
    f17 = by_id[PREFIX + "field17-work-style-kpi-no01"]
    assert f17["baseline"]["value"] == 58.4
    assert f17["actuals"][0]["value"] == 67.7
    assert f17["target"]["value"] == 80.0

    # Field 18 headline: the bond-balance ratio is a
    # maintain-type indicator whose baseline the chart marks
    # at FY2024.
    f18 = by_id[PREFIX + "field18-administrative-reform-kpi-no01"]
    assert f18["direction"] == "maintain"
    assert f18["baseline"]["value"] == 2.3
    assert f18["baseline"]["period"] == "令和6年度"

    # Indicators listed under two fields are registered per
    # listing.
    def count_named(fragment: str) -> int:
        return sum(1 for k in kpis() if fragment in k["name"])

    assert count_named("混交林への誘導整備面積") == 2
    assert count_named("バリアフリー化率") == 2
    assert count_named("既存盛土等分布調査の実施率") == 2
    assert count_named("コミュニティバス・デマンド交通等導入市町村数") == 2
    assert count_named("公共交通空白地域における人口") == 2
    # The education headline indicator appears once although
    # the table repeats it (marked as a re-listing).
    assert count_named("県内在住中学生の県内高校への進学率") == 1


def test_evidence_packets_cover_all_fields() -> None:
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
