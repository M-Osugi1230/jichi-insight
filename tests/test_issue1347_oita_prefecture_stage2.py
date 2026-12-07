"""Stage 2 (Issue #1347): Oita Prefecture's plan policies/KPIs.

The Oita Prefecture Long-Term Comprehensive Plan "Anshin /
Genki / Mirai Sozo Vision 2024" (adopted September 2024,
FY2024-FY2033) is registered in the document's own structure:
its 19 policies (Anshin 7, Genki 7, Mirai Sozo 5) become 19
projects, with all 57 measures, their main departments and
their printed main initiatives recorded in each policy's
purpose. The plan book's indicator tables use embedded fonts
and cannot be text-extracted, so the 133 printed target
indicators are registered from the prefecture's implementation
report (FY2025 results, published September 2026), whose
per-measure evaluation sheets restate the plan book's tables
(baseline, final target) and add the FY2025 target, actual,
achievement rate and the prefecture's own evaluation. The
registered evaluation distribution (achieved 84, mostly
achieved 36, partially achieved 5, not achieved 8) matches the
report's own aggregate, as do the pillar subtotals. Seven
indicators are printed under two measures each and are
registered under both, exactly as printed; that duplication is
how the prefecture's own count of 133 is composed. Policy
evaluations (A for 16 policies, B for 3) are the prefecture's
own, recorded with attribution.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "oita-prefecture"
MID = "jp-local-440001"
PREFIX = f"{MID}-project-2024-"
SRC_PAGE = "oita-pref-plan-page"
SRC_BOOK = "oita-pref-plan-book"
SRC_R7 = "oita-pref-plan-report-r7"
ALL_SOURCES = [SRC_PAGE, SRC_BOOK, SRC_R7]
PARENT = ("大分県長期総合計画「安心・元気・未来創造ビジョン2024 "
          "～新しいおおいたの共創～」（2024年度〜2033年度）")

# (slug, official title, policy area, policy grade, KPI count)
# in plan order.
EXPECTED = [
    ("anshin01-disaster-resilience",
     "災害に強い県土づくりと危機管理の強化", "disaster_prevention", "A", 12),
    ("anshin02-environment",
     "持続可能な環境づくりの推進", "environment", "A", 9),
    ("anshin03-childcare",
     "すべてのこどもが健やかに生まれ育つ温かい社会づくり"
     "～子育て満足度日本一の実現～", "childcare", "A", 8),
    ("anshin04-health-longevity",
     "健康長寿社会の構築と安心できる医療・介護の提供"
     "～健康寿命日本一の実現～", "health", "B", 5),
    ("anshin05-disability",
     "障がい者が心豊かに暮らし働ける社会づくり"
     "～障がい者活躍日本一の実現～", "welfare", "A", 4),
    ("anshin06-diversity",
     "多様性を認め、互いに支え合う社会の構築", "welfare", "A", 5),
    ("anshin07-safety",
     "誰もが安全・安心に暮らせる社会づくりの推進", "safety", "B", 6),
    ("genki01-agri-forestry-fisheries",
     "自ら考え・動き・みんなで実現する元気な農林水産業",
     "agriculture", "A", 9),
    ("genki02-industry",
     "力強く元気な経済を創出する産業の振興", "industry", "A", 5),
    ("genki03-tourism",
     "地域の特色を活かしたツーリズムの推進と観光産業の振興"
     "～世界に選ばれるおんせん県おおいた～", "tourism", "A", 3),
    ("genki04-global",
     "海外の成長を取り込み共に発展する大分県の実現", "industry", "A", 6),
    ("genki05-active-people",
     "誰もが自分らしく、いきいきと活躍できる社会づくり",
     "employment", "A", 10),
    ("genki06-culture",
     "芸術文化による創造県おおいたの発展", "culture", "A", 5),
    ("genki07-sports",
     "「する」「みる」「ささえる」スポーツの推進", "sports", "A", 4),
    ("mirai01-transport",
     "未来へつながる交通ネットワークの充実と企業立地・産業集積の促進",
     "transport", "A", 10),
    ("mirai02-community-talent",
     "地域の未来を担う人材の確保と魅力ある地域社会の形成", "other", "B", 5),
    ("mirai03-carbon-neutral",
     "大分県版カーボンニュートラルの推進", "environment", "A", 5),
    ("mirai04-digital",
     "デジタル社会の実現と先端技術への挑戦", "digital", "A", 5),
    ("mirai05-education",
     "変化の激しい社会を生き抜く力と意欲を育む「教育県大分」の創造",
     "education", "A", 17),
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
        ROOT / "data" / "catalog" / "oita_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == set(ALL_SOURCES)
    for record in records.values():
        assert record["municipality_key"] == "oita-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"] == (
        "https://www.pref.oita.jp/site/vision/vision2024.html"
    )
    assert records[SRC_BOOK]["url"].endswith("2230548.pdf")
    assert records[SRC_R7]["url"].endswith("2276224.pdf")
    assert "6b3fc187a5e9b237d2e60c1c3b4a3e3f65a988875f897206114454be31a39ce6" in (
        records[SRC_BOOK]["notes"]
    )
    assert "17142c8e1a1d12a4b3c60f5bffcb7bc128d4b73fc097e5af9a0933a6c667796f" in (
        records[SRC_R7]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "oita_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1347
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "oita-prefecture"
    assert catalog["population"]["project_count"] == 19
    assert catalog["population"]["fiscal_year"] == 2024
    assert "19政策 57施策 133指標" in catalog["population"]["description"]
    assert "7組" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 19
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(selections):
        assert sel["policy_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]
        assert sel["source_ids"] == ALL_SOURCES


def test_plan_review_covers_stage2() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase34-oita-plan-review"
    assert review["official_code"] == "440001"
    roles = {r["evidence_role"] for r in review["records"]}
    assert roles == {
        "current_plan_identity",
        "policy_structure",
        "implementation_layer",
        "progress_governance",
    }
    assert "Stage 2 registered" in review["next_action"]
    impl = next(
        r for r in review["records"]
        if r["evidence_role"] == "implementation_layer"
    )
    assert "133件" in impl["statement"]
    assert "57件" in impl["statement"]
    governance = next(
        r for r in review["records"]
        if r["evidence_role"] == "progress_governance"
    )
    assert "概ね順調に進捗している" in governance["statement"]
    identity = next(
        r for r in review["records"]
        if r["evidence_role"] == "current_plan_identity"
    )
    assert identity["value"].startswith("大分県長期総合計画")


def test_projects_register_all_19_policies() -> None:
    items = projects()
    assert len(items) == 19
    assert [p["id"] for p in items] == [PREFIX + e[0] for e in EXPECTED]
    assert [p["official_title"] for p in items] == [e[1] for e in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2024
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == PARENT
        assert p["series_id"] == f"{MID}-project-series-{EXPECTED[i][0]}"
        assert p["sources"] == ALL_SOURCES
        assert len(p["kpis"]) == EXPECTED[i][4]
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2024
        assert "公表していない" in record["note"]
        evaluation = p["official_evaluation"]
        assert evaluation["rating"] == EXPECTED[i][3]
        assert evaluation["direction"] is None
        assert "大分県の公式評価" in evaluation["note"]
        assert "概ね順調に進捗している" in evaluation["note"]
        # Departments are printed per measure, not per policy.
        assert p["responsible_department"] is None
        # Promise links are registered at stage 3 (Issue #1347);
        # their exact contents are pinned by the stage-3 test.
        assert isinstance(p["related_promise_ids"], list)
        assert "10年後の目指す姿" in p["purpose"]
        assert "主な取組" in p["purpose"]
        assert "主な担当部局" in p["purpose"]


def test_kpis_register_all_133_indicators() -> None:
    items = kpis()
    assert len(items) == 133
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 133
    # The distribution matches the prefecture report's own
    # aggregate (別冊2 evaluation summary).
    assert Counter(k["assessment"] for k in items) == Counter({
        "achieved": 84,
        "mostly_achieved": 36,
        "partially_achieved": 5,
        "not_achieved": 8,
    })
    assert Counter(k["direction"] for k in items) == Counter({
        "increase": 115,
        "decrease": 16,
        "maintain": 2,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_BOOK, SRC_R7]
        assert k["unit"] is not None
        assert k["baseline"]["source_ids"] == [SRC_R7]
        assert k["target"]["source_ids"] == [SRC_R7]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        assert len(k["actuals"]) == 1
        actual = k["actuals"][0]
        assert actual["period"] == "2025年度"
        assert actual["status"] == "available"
        assert actual["source_ids"] == [SRC_R7]
        assert actual["value"] is not None
        assert "本サイト独自の評価ではない" in k["definition"]
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    # Nine indicators print no baseline (a dash in the sheets).
    assert sum(
        1 for k in items if k["baseline"]["status"] == "not_published"
    ) == 9
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][4] + 1)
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
            assert summary["actual"] == record["actuals"][-1]["value"]


def test_kpi_spot_values() -> None:
    items = kpis()
    by_id = {k["id"]: k for k in items}

    # First indicator of the plan: no printed baseline, and the
    # values carry the printed bracketed percentages.
    first = by_id[PREFIX + "anshin01-disaster-resilience-kpi-no01"]
    assert first["name"].startswith("治水対策により浸水被害が軽減する地区数")
    assert first["baseline"]["status"] == "not_published"
    assert first["target"]["value"] == "81［63.3％］"
    assert first["actuals"][0]["value"] == "17［13.3％］"

    # Marriage-support KPI, cross-checked visually against the
    # plan book's indicator table (printed p.44).
    marriage = next(
        k for k in items if "出会いサポートセンター成婚数" in k["name"]
    )
    assert marriage["baseline"]["value"] == 197
    assert marriage["target"]["value"] == 750
    assert marriage["actuals"][0]["value"] == 266

    # Postpartum care: the printed FY2025 achievement rate is
    # 384.5% (actual 42.3% against a target of 11%).
    postpartum = next(
        k for k in items if "産後ケア事業を利用した人の割合" in k["name"]
    )
    assert postpartum["baseline"]["value"] == 8.4
    assert postpartum["target"]["value"] == 20
    assert postpartum["actuals"][0]["value"] == 42.3
    assert "384.5%" in postpartum["definition"]

    # Greenhouse-gas emissions are printed identically under two
    # measures; both registrations carry the same values and a
    # note about the duplicated printing.
    ghg = [
        k for k in items
        if k["name"] == "温室効果ガス排出量（吸収量考慮）（千t-CO2以下）"
    ]
    assert len(ghg) == 2
    assert {k["project_id"] for k in ghg} == {
        PREFIX + "anshin02-environment",
        PREFIX + "mirai03-carbon-neutral",
    }
    for k in ghg:
        assert k["baseline"]["value"] == 26211
        assert k["target"]["value"] == 24183
        assert k["actuals"][0]["value"] == "29,395（R5）"
        assert "同一指標が施策「" in k["definition"]

    # The crime-count target is the printed text "past minimum".
    crime = next(k for k in items if k["name"].startswith("刑法犯認知件数"))
    assert crime["target"]["value"] == "過去最少値"
    assert crime["direction"] == "decrease"

    # The three output-value baselines are printed as the
    # FY2018-FY2022 span (H30-R4).
    output = next(k for k in items if k["name"] == "農業産出額（億円）")
    assert output["baseline"]["period"] == "2018〜2022年度"
    assert output["baseline"]["value"] == 1200

    # The non-attendance support indicator is printed with
    # elementary/junior-high sub-rows (report sheet p.330).
    support = next(
        k for k in items if k["name"].startswith("学校内外の機関等による")
    )
    assert support["baseline"]["value"] == "小：81.6／中：67.2"
    assert support["actuals"][0]["value"] == "小：81.4／中：71.6"
    assert support["assessment"] == "mostly_achieved"

    # The ICT indicator's printed name (report sheet p.330).
    ict = next(k for k in items if "ICT機器をほぼ毎日使用している" in k["name"])
    assert ict["name"] == (
        "授業でICT機器をほぼ毎日使用している小・中学校の児童生徒の割合（％）"
    )
    assert ict["baseline"]["value"] == 26.4
    assert ict["actuals"][0]["value"] == 52.5

    # Healthy-life-expectancy rank: lower is better, and the
    # prefecture's evaluation is the lowest band.
    health = next(k for k in items if k["name"].startswith("健康寿命"))
    assert health["direction"] == "decrease"
    assert health["assessment"] == "not_achieved"


def test_evidence_packets_cover_all_projects() -> None:
    items = packets()
    assert len(items) == 19
    assert [p["subject_id"] for p in items] == [
        PREFIX + e[0] for e in EXPECTED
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
