"""Issue #1228: Ishikawa Prefecture stage 2 (growth strategy / KPIs).

The registration unit is the eight strategies of the Ishikawa
Prefecture Growth Strategy (adopted September 2023, FY2023-FY2032):
six strategies plus two cross-cutting strategies. The measures under
each strategy carry no KPIs or official evaluation of their own,
while the KPIs are set per strategy in the plan's "Major Goals and
KPIs" list (booklet pp.176-190) and the prefecture's annual
implementation-status report evaluates the same indicator groups per
strategy, so the strategies are the unit that matches the plan's own
progress-management structure. Before registering, the stage checked
on official pages whether the Growth Strategy had been revised after
the March 2026 change of governor (Governor Yamano): as of
2026-12-02 no revision has been published -- the plan page (updated
2026-10-02) still presents the 2023 strategy, the FY2025
implementation status uses the same framework, and Governor Yamano's
first assembly address (2026-05-28) states the strategy-based work
will be firmly carried on -- so the 2023 strategy is canonical.
The plan book prints 211 KPI rows; dropping the re-listings leaves
174 unique indicators, and the nursing-university pass rate is split
into its three license types because the implementation report grades
them separately, giving 176 registered KPIs. Baselines and targets
come from the plan book's KPI list; actuals and the prefecture's
achievement grades (A/B/C/D/-) come from the FY2025
implementation-status report (detailed edition) and are converted by
a stated rule. Where the two publications differ (e.g. the
Hyakumangoku-no-Kiwami sales target, restated GHG baselines), the
plan book is registered and the difference is documented per KPI.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "ishikawa-prefecture"
MID = "jp-local-170003"
PREFIX = "jp-local-170003-project-2026-"
SRC_PORTAL = "ishikawa-growth-strategy-portal"
SRC_BOOKLET = "ishikawa-growth-strategy-booklet"
SRC_KPILIST = "ishikawa-growth-strategy-kpi-list"
SRC_STATUS = "ishikawa-growth-strategy-fy2025-status"
SRC_ADDRESS = "ishikawa-governor-assembly-address-20260528"

EXPECTED = [
    ("strategy-1-industry-growth", "新たな時代を捉えて飛躍・成長する産業づくり", "industry", 25),
    ("strategy-2-agriculture-forestry-fisheries",
     "収益力の高い農林水産業と次世代につなぐ農山漁村づくり", "agriculture", 19),
    ("strategy-3-exchange-region", "個性と魅力にあふれる交流盛んな地域づくり", "tourism", 51),
    ("strategy-4-human-development", "石川の未来を切り拓く人づくり", "education", 15),
    ("strategy-5-warm-society", "温もりのある社会づくり", "welfare", 30),
    ("strategy-6-safety-sustainability",
     "安全・安心かつ持続可能な地域づくり", "disaster_prevention", 29),
    ("cross-strategy-1-digital", "デジタル活用の推進", "digital", 7),
    ("cross-strategy-2-carbon-neutral", "カーボンニュートラルの推進", "environment", 0),
]
KPI_RANGES = [(1, 25), (26, 44), (45, 95), (96, 110), (111, 140), (141, 169), (170, 176), None]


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
        ROOT / "data" / "catalog" / "ishikawa_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {SRC_PORTAL, SRC_BOOKLET, SRC_KPILIST, SRC_STATUS, SRC_ADDRESS}
    for record in records.values():
        assert record["municipality_key"] == "ishikawa-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PORTAL]["url"] == (
        "https://www.pref.ishikawa.lg.jp/kikaku/keikaku/seichosenryaku.html"
    )
    assert records[SRC_KPILIST]["url"].endswith("10_syuyoumokuhyou_kpi_1.pdf")
    assert records[SRC_STATUS]["url"].endswith("r7_syousai.pdf")
    assert records[SRC_ADDRESS]["url"].endswith("giannsetumeiyoushi.html")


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
    assert "石川県成長戦略" in joined
    assert "幸福度日本一に向けた石川の未来の創造" in joined
    assert "8つの戦略" in joined
    # The post-handover revision check is recorded: no revision of the
    # Growth Strategy has been published as of 2026-12-02.
    assert "改定・見直しは公表されていない" in joined
    assert "しっかりと引き継ぐ" in joined
    assert "Stage 2 complete" in review["next_action"]
    assert "Issue #1228" in review["quality_boundary"]


def test_projects_register_all_8_strategies() -> None:
    items = projects()
    assert len(items) == 8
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
            f"jp-local-170003-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [SRC_PORTAL, SRC_BOOKLET, SRC_KPILIST, SRC_STATUS]
        assert len(p["kpis"]) == EXPECTED[i][3]
        # Strategy-level amounts are not published; the single budget
        # record documents the gap instead of inventing a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2026
        assert "戦略単位の予算額" in record["note"]
        evaluation = p["official_evaluation"]
        assert evaluation is not None
        assert "令和7年度実施状況" in evaluation["note"]
        assert p["responsible_department"] is None
        assert p["target_population"] is None
        # Stage 3 (governor promises, Issue #1228) linked six
        # strategies to bulletin items bidirectionally; strategy 2
        # and cross-strategy 2 have no bulletin counterpart and
        # stay unlinked.
        term = "jp-local-170003-executive-2026-03-27"
        expected_links = {
            "strategy-1-industry-growth": [
                f"{term}-promise-002",
                f"{term}-promise-005",
            ],
            "strategy-3-exchange-region": [
                f"{term}-promise-001",
                f"{term}-promise-002",
                f"{term}-promise-004",
            ],
            "strategy-4-human-development": [f"{term}-promise-003"],
            "strategy-5-warm-society": [
                f"{term}-promise-001",
                f"{term}-promise-003",
                f"{term}-promise-005",
            ],
            "strategy-6-safety-sustainability": [
                f"{term}-promise-001",
                f"{term}-promise-004",
            ],
            "cross-strategy-1-digital": [f"{term}-promise-002"],
        }
        assert p["related_promise_ids"] == expected_links.get(EXPECTED[i][0], [])
    # The cross-cutting carbon-neutral strategy has only re-listed
    # indicators, so it carries no KPIs of its own.
    cross2 = items[7]
    assert cross2["kpis"] == []
    assert "再掲" in cross2["official_evaluation"]["rating"]


def test_kpis_register_all_176_with_status_actuals() -> None:
    items = kpis()
    assert len(items) == 176
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 176
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["assessment"] in {
            "achieved",
            "mostly_achieved",
            "partially_achieved",
            "not_achieved",
            "not_assessable",
        }
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_KPILIST, SRC_STATUS]
        # Baselines and targets follow the plan book for every KPI.
        assert k["baseline"]["status"] == "available"
        assert k["baseline"]["value"] is not None
        assert k["baseline"]["source_ids"] == [SRC_KPILIST]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        assert k["target"]["source_ids"] == [SRC_KPILIST]
        # Exactly one actual observation; unpublished actuals are
        # explicit (value None / not_published) and not assessable.
        assert len(k["actuals"]) == 1
        actual = k["actuals"][0]
        assert actual["source_ids"] == [SRC_STATUS]
        if actual["status"] == "available":
            assert actual["value"] is not None
        else:
            assert actual["status"] == "not_published"
            assert actual["value"] is None
            assert k["assessment"] == "not_assessable"
        assert "換算したものであり" in k["definition"]
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    for i, p in enumerate(projects()):
        rng = KPI_RANGES[i]
        if rng is None:
            assert p["id"] not in by_project
        else:
            lo, hi = rng
            assert sorted(by_project[p["id"]]) == list(range(lo, hi + 1))
    counts = {}
    for k in items:
        counts[k["assessment"]] = counts.get(k["assessment"], 0) + 1
    # A27 + B84 + C16 + D39 + -10 (the prefecture's FY2025 grades,
    # with the nursing pass rate split into A/D/A by license type).
    assert counts == {
        "achieved": 27,
        "mostly_achieved": 84,
        "partially_achieved": 16,
        "not_achieved": 39,
        "not_assessable": 10,
    }


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}
    p1 = PREFIX + "strategy-1-industry-growth"

    gdp = by_id[p1 + "-kpi-no001"]
    assert gdp["name"] == "県民1人当たりの県内総生産（実質）"
    assert gdp["baseline"]["value"] == "年平均0.9%成長"
    assert gdp["target"]["value"] == "年平均2.2%成長"
    assert gdp["actuals"][0]["value"] == "年平均0.9%成長"
    assert gdp["assessment"] == "partially_achieved"

    value_added = by_id[p1 + "-kpi-no002"]
    assert value_added["name"] == "県内産業の付加価値率"
    assert value_added["baseline"]["value"] == 21.6
    assert value_added["target"]["value"] == 22.3
    # Published only every five years (economic census): no actual.
    assert value_added["actuals"][0]["status"] == "not_published"
    assert value_added["assessment"] == "not_assessable"

    startups = by_id[p1 + "-kpi-no014"]
    assert startups["name"] == "大学発スタートアップの創出数"
    assert startups["baseline"]["value"] == 22
    assert startups["target"]["value"] == 40
    assert startups["actuals"][0]["value"] == 48
    assert startups["assessment"] == "achieved"

    # The plan book's target (85) is registered; the FY2025 report
    # evaluates against a raised target (120), documented in the
    # definition.
    kiwami = next(k for k in kpis() if k["name"] == "百万石の極み品目の販売額")
    assert kiwami["baseline"]["value"] == 71
    assert kiwami["target"]["value"] == 85
    assert kiwami["actuals"][0]["value"] == 118
    assert kiwami["assessment"] == "mostly_achieved"
    assert "120億円" in kiwami["definition"]

    bousai = next(k for k in kpis() if k["name"] == "防災士数")
    assert bousai["baseline"]["value"] == 9125
    assert bousai["target"]["value"] == 12000
    assert bousai["actuals"][0]["value"] == 12127
    assert bousai["assessment"] == "achieved"

    # The plan book prints the total GHG reduction rate as a positive
    # value; the report publishes it with the ▲ convention and a
    # restated baseline.
    ghg = next(k for k in kpis() if k["name"] == "温室効果ガス排出量の削減率")
    assert ghg["baseline"]["value"] == 23.1
    assert ghg["target"]["value"] == 50
    assert ghg["actuals"][0]["value"] == -30.2
    assert ghg["assessment"] == "partially_achieved"
    assert "▲29.4%" in ghg["definition"]

    # The major goal of the digital cross-cutting strategy: the
    # report publishes the series under a different label with a
    # different adoption-time value (31.9%).
    online = next(k for k in kpis() if k["name"] == "オンライン化された手続の利用率")
    assert online["baseline"]["value"] == 15.8
    assert online["target"]["value"] == 90
    assert online["actuals"][0]["value"] == 51
    assert online["assessment"] == "mostly_achieved"
    assert "31.9%" in online["definition"]

    # The individual evacuation-plan rate: the report's adoption-time
    # value (10.1%) differs from the plan book's baseline (17.5%).
    evacuation = next(k for k in kpis() if k["name"] == "個別避難計画の作成割合")
    assert evacuation["baseline"]["value"] == 17.5
    assert "10.1%" in evacuation["definition"]

    # The nursing-university pass rate is split by license type,
    # following the report's per-license grades (A/D/A).
    nurses = {
        k["name"]: k
        for k in kpis()
        if k["name"].startswith("県立看護大学における国家試験の合格率（")
    }
    assert set(nurses) == {
        "県立看護大学における国家試験の合格率（看護師）",
        "県立看護大学における国家試験の合格率（保健師）",
        "県立看護大学における国家試験の合格率（助産師）",
    }
    assert nurses["県立看護大学における国家試験の合格率（看護師）"]["assessment"] == "achieved"
    assert nurses["県立看護大学における国家試験の合格率（保健師）"]["assessment"] == "not_achieved"
    assert nurses["県立看護大学における国家試験の合格率（保健師）"]["actuals"][0]["value"] == 88.1
    assert nurses["県立看護大学における国家試験の合格率（助産師）"]["assessment"] == "achieved"

    # Cancer screening rates: no actual published under the reset
    # survey in the FY2025 report.
    screening = next(k for k in kpis() if k["name"].startswith("がん検診受診率"))
    assert screening["actuals"][0]["status"] == "not_published"
    assert screening["assessment"] == "not_assessable"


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
        / "ishikawa_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1228
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 8
    assert catalog["population"]["fiscal_year"] == 2026
    assert len(catalog["selections"]) == 8
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["area_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 8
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
            "plan_revision_check",
            "review_basis",
        }
        assert packet["open_questions"]
        revision = next(
            c for c in packet["claims"] if c["field"] == "plan_revision_check"
        )
        assert "改定・見直し" in revision["statement"]
        assert "しっかりと引き継ぐ" in revision["statement"]
        assert SRC_ADDRESS in revision["source_ids"]
        review_basis = next(
            c for c in packet["claims"] if c["field"] == "review_basis"
        )
        assert "所有者本人のレビューではない" in review_basis["statement"]
