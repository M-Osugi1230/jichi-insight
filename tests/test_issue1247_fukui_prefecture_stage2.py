"""Issue #1247: Fukui Prefecture stage 2 (execution-plan policies / KPIs).

The registration unit is the eighteen policies of the execution
plan (Part 2) of the Fukui Prefecture Long-Term Vision (revised
March 2025, FY2025-FY2029). Each policy prints a KPI table, and
the prefecture itself counts the framework as "18 policies,
87 KPIs"; the prefecture also publishes progress for exactly
these 87 KPIs in its FY2025 annual-results volumes (May 2026),
so the policies are the unit that matches both the plan's
official structure and the official evaluation's publication
unit. The four priority projects and the population-decline
programme are cross-policy rearrangements with no KPI tables
of their own (the adaptation strategy's "main KPIs" are
re-listings of policy KPIs), and the chapter-IV overall goals
are plan-wide goals rather than policy KPIs, so neither is a
registration unit. Composite indicators printed as one
indicator are registered as printed, not split into components.

FY2025 actual values and the prefecture's own progress
categories (◎ ahead of pace / ○ roughly on pace / △ needs
strengthening / ― judgement timing not yet arrived) are
registered from the results supplement's per-policy
execution-plan KPI tables; the field aggregates in the main
volume (◎18, ○35, △9, ―25; achievement rate 85.5 percent)
reconcile exactly with the registered per-KPI categories. The
categories are pace judgements toward the final-year targets,
converted as ◎=mostly_achieved, ○=in_progress,
△=partially_achieved, ―=not_assessable, and the conversion is
documented in every KPI definition; the Challenge practice-goal
KPIs (340) in the same volumes are a separate annual layer and
are not registered. One discrepancy is recorded unresolved: the
results supplement prints the crime-prevention indicator's
baseline as 28 districts against the plan book's 143; the plan
book value is registered.

The stage-1 requirement to check post-governor-change plan
movements in official sources is closed: the official summary
of the 19 June 2026 press conference records Governor Ishida
stating that policies will be strengthened "while inheriting
the long-term vision", and the FY2026 practice-goal volume
(October 2026) keeps the same 18-policy / 87-KPI framework.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "fukui-prefecture"
MID = "jp-local-180009"
PREFIX = "jp-local-180009-project-2025-"
SRC_PORTAL = "fukui-pref-vision-portal"
SRC_BOOK = "fukui-pref-plan-booklet"
SRC_MAIN = "fukui-pref-fy2025-results-main"
SRC_BES = "fukui-pref-fy2025-results-bessatsu"
SRC_CH26 = "fukui-pref-challenge2026-booklet"
SRC_PRESS = "fukui-gov-press-conference-20260619"
F1 = "第1分野「個性を伸ばす（人材力）」"
F2 = "第2分野「成長を創る（産業力）」"
F3 = "第3分野「楽しみを広げる（創造力）」"
F4 = "第4分野「住みやすさを高める（地域力）」"
F5 = "第5分野「ともに進める（総合力）」"

EXPECTED = [
    (
        "education-dreams",
        "子どもが主役の「夢と希望」、「ふくい愛」を育む教育の推進",
        "education", F1, 5,
    ),
    ("human-resources", "ふくいの産業・社会を支える人づくり", "education", F1, 4),
    ("inclusive-society", "多様な個性や能力を育み、活かす共生社会の実現", "welfare", F1, 8),
    (
        "fukuiku-child-rearing",
        "こども・子育ての“よろこび”を次世代につなぐ「ふく育県」の推進",
        "childcare", F1, 5,
    ),
    ("agriculture-forestry-fisheries", "稼げる農林水産業で農山漁村の活性化", "agriculture", F2, 5),
    ("startups-new-business", "創業・新事業展開の推進", "industry", F2, 3),
    ("industrial-innovation", "未来志向型の産業革新", "industry", F2, 6),
    ("global-fukui-fans", "世界のふくいファンを拡大", "industry", F2, 4),
    ("shinkansen-tourism", "北陸新幹線効果を最大化・持続化", "tourism", F3, 5),
    ("exchange-infrastructure", "交流を広げる基盤整備", "transport", F3, 4),
    ("migration-settlement", "ふくい型移住・定住の促進", "other", F3, 5),
    ("culture-arts-sports", "文化芸術・スポーツ力の強化", "culture", F3, 6),
    ("healthy-fulfilling-life", "人生100年時代の充実生活応援", "health", F4, 6),
    ("medical-care-welfare", "誰も取り残されない安心の医療・介護・福祉の充実", "health", F4, 6),
    ("environment-heritage", "豊かで美しいふくいの環境の継承", "environment", F4, 5),
    ("disaster-prevention-safety", "防災・治安先進県ふくいの実現", "disaster_prevention", F4, 5),
    ("team-fukui-administration", "「チームふくい」の行政運営", "governance", F5, 4),
    ("wide-area-cooperation", "広域連携の強化", "governance", F5, 1),
]

# Governor promises were registered at stage 3 (Issue #1247) and
# linked bidirectionally to eleven of the eighteen policies
# (eleven pairs); the stage-3 test pins the promise side.
_TERM = "jp-local-180009-executive-2026-01-25"
EXPECTED_PROMISE_LINKS = {
    "education-dreams": [f"{_TERM}-promise-004"],
    "human-resources": [f"{_TERM}-promise-007"],
    "inclusive-society": [f"{_TERM}-promise-007"],
    "fukuiku-child-rearing": [f"{_TERM}-promise-004"],
    "agriculture-forestry-fisheries": [f"{_TERM}-promise-006"],
    "startups-new-business": [f"{_TERM}-promise-005"],
    "industrial-innovation": [f"{_TERM}-promise-005"],
    "shinkansen-tourism": [f"{_TERM}-promise-001"],
    "exchange-infrastructure": [f"{_TERM}-promise-001"],
    "culture-arts-sports": [f"{_TERM}-promise-003"],
    "medical-care-welfare": [f"{_TERM}-promise-004"],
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
        ROOT / "data" / "catalog" / "fukui_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == {
        SRC_PORTAL, SRC_BOOK, SRC_MAIN, SRC_BES, SRC_CH26, SRC_PRESS,
    }
    for record in records.values():
        assert record["municipality_key"] == "fukui-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PORTAL]["url"].endswith("vision2019/top.html")
    assert records[SRC_BOOK]["url"].endswith("2025vision260331.pdf")
    # The plan book is the same file stage 1 recorded in the finance
    # source catalog (fukui-pref-plan-document).
    assert "2a17ebff3f7358cb9a98f7e9c020e82028ac596a96c4e0eb24dd117325bf1dbe" in (
        records[SRC_BOOK]["notes"]
    )
    assert records[SRC_MAIN]["url"].endswith("R7_2025_2_1.pdf")
    assert "87ab8ca8ea400abe0d955274a49a0f24b7ae2b39604bcb57039634cd08efb5f3" in (
        records[SRC_MAIN]["notes"]
    )
    assert records[SRC_BES]["url"].endswith("R7_2025_2_2.pdf")
    assert "3c1b54decb488b5e3531efc6d0090f64118d9eef84200d6c1e47dd3abd61e3f3" in (
        records[SRC_BES]["notes"]
    )
    assert records[SRC_CH26]["url"].endswith("R8_2025_1.pdf")
    assert records[SRC_PRESS]["url"].endswith("kaiken20260619.html")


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
    assert "政策18" in joined
    assert "Stage 2 complete" in review["next_action"]
    assert "Issue #1247" in review["quality_boundary"]
    structure = next(
        r for r in review["records"] if r["evidence_role"] == "policy_structure"
    )
    assert "段階2では、この18の政策を登録単位として全件登録し" in (
        structure["statement"]
    )
    assert "政策KPIとしては登録していない" in structure["statement"]
    assert "政策指標87件" in structure["review_note"]
    # The post-governor-change check is recorded in the governance
    # record from official sources: inheritance, not revision.
    governance = next(
        r for r in review["records"]
        if r["evidence_role"] == "progress_governance"
    )
    assert "長期ビジョンを継承しながら" in governance["statement"]
    assert "未来をつくる実践目標2026" in governance["statement"]
    assert "改定・廃止は行われていない" in governance["statement"]


def test_projects_register_all_18_policies() -> None:
    items = projects()
    assert len(items) == 18
    assert [p["id"] for p in items] == [PREFIX + slug for slug, *_ in EXPECTED]
    assert [p["official_title"] for p in items] == [t for _, t, *_ in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2025
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == EXPECTED[i][3]
        assert p["series_id"] == (
            f"jp-local-180009-project-series-{EXPECTED[i][0]}"
        )
        assert p["sources"] == [SRC_PORTAL, SRC_BOOK, SRC_MAIN, SRC_BES]
        assert len(p["kpis"]) == EXPECTED[i][4]
        # Policy-level amounts are not published; the single budget
        # record documents the gap instead of inventing a figure.
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2025
        assert "政策単位の予算額・決算額を公表していない" in record["note"]
        # FY2025 official evaluation is published and connected.
        assert p["official_evaluation"] is not None
        assert "85.5%" in p["official_evaluation"]["rating"]
        assert "本サイトの評価ではない" in p["official_evaluation"]["note"]
        assert p["responsible_department"] is None
        # Governor promises were registered at stage 3 and linked
        # bidirectionally (see EXPECTED_PROMISE_LINKS).
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS.get(
            EXPECTED[i][0], []
        )


def test_kpis_register_all_87_plan_kpis() -> None:
    items = kpis()
    assert len(items) == 87
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 87
    # The converted categories reconcile with the prefecture's own
    # published aggregates (main volume, appendix table).
    assert Counter(k["assessment"] for k in items) == Counter({
        "mostly_achieved": 18,
        "in_progress": 35,
        "partially_achieved": 9,
        "not_assessable": 25,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_BOOK, SRC_BES]
        assert k["baseline"]["status"] == "available"
        assert k["baseline"]["value"] is not None
        assert k["baseline"]["source_ids"] == [SRC_BOOK]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        assert k["target"]["source_ids"] == [SRC_BOOK]
        # The assessment is a documented conversion of the
        # prefecture's own pace categories, not our own judgement.
        assert "本サイト独自の評価ではない" in k["definition"]
        assert "◎=mostly_achieved" in k["definition"]
        # Exactly one FY2025 actual observation per KPI; unpublished
        # values are explicit gaps, never zero-filled.
        assert len(k["actuals"]) == 1
        actual = k["actuals"][0]
        assert actual["source_ids"] == [SRC_BES]
        if actual["status"] == "not_published":
            assert actual["value"] is None
            assert actual["period"] == "2025年度"
            assert k["assessment"] == "not_assessable"
        else:
            assert actual["status"] == "available"
            assert actual["value"] is not None
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
    for i, p in enumerate(projects()):
        assert sorted(by_project[p["id"]]) == list(
            range(1, EXPECTED[i][4] + 1)
        )


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in kpis()}

    study = by_id[PREFIX + "education-dreams-kpi-no01"]
    assert study["baseline"]["value"] == "小学校86.0%・中学校84.2%"
    assert study["baseline"]["period"] == "2024年度"
    assert study["actuals"][0]["value"] == "小学校83.2%・中学校82.1%"
    assert study["assessment"] == "in_progress"
    dreams = by_id[PREFIX + "education-dreams-kpi-no02"]
    assert dreams["target"]["value"] == "小学校90%・中学校80%・高校80%"

    enrol = by_id[PREFIX + "human-resources-kpi-no01"]
    assert enrol["baseline"]["value"] == 47.1
    assert enrol["actuals"][0]["status"] == "not_published"
    assert enrol["assessment"] == "not_assessable"
    joint = by_id[PREFIX + "human-resources-kpi-no04"]
    assert joint["baseline"]["value"] == 48
    assert joint["actuals"][0]["value"] == 59
    assert joint["assessment"] == "mostly_achieved"

    leisure = by_id[PREFIX + "inclusive-society-kpi-no03"]
    assert leisure["name"].startswith("女性のゆとり時間")
    assert leisure["baseline"]["value"] == "4時間19分"
    assert leisure["target"]["value"] == "4時間45分"
    # This indicator's target year is 2026 (quinquennial survey),
    # not the plan's final year.
    assert leisure["target"]["period"] == "2026年"
    gender = by_id[PREFIX + "inclusive-society-kpi-no02"]
    assert gender["direction"] == "decrease"
    assert gender["actuals"][0]["value"] == 19.5
    assert gender["assessment"] == "partially_achieved"

    fertility = by_id[PREFIX + "fukuiku-child-rearing-kpi-no01"]
    assert fertility["baseline"]["value"] == "全国8位"
    assert fertility["target"]["value"] == "全国上位を維持"
    waiting = by_id[PREFIX + "fukuiku-child-rearing-kpi-no03"]
    assert waiting["baseline"]["value"] == "待機児童ゼロ"
    assert waiting["actuals"][0]["value"] == "待機児童ゼロ"

    rice = by_id[PREFIX + "agriculture-forestry-fisheries-kpi-no01"]
    assert rice["baseline"]["value"] == 481
    assert rice["target"]["value"] == 540
    # The FY2025 actual already exceeds the FY2029 target.
    assert rice["actuals"][0]["value"] == 855
    assert rice["assessment"] == "mostly_achieved"
    newcomers = by_id[PREFIX + "agriculture-forestry-fisheries-kpi-no05"]
    assert newcomers["target"]["period"] == "2025〜2029年度"
    assert newcomers["actuals"][0]["value"] == "農業131人・林業24人・水産業20人"

    hq = by_id[PREFIX + "startups-new-business-kpi-no02"]
    assert hq["baseline"]["value"] == 2
    assert hq["actuals"][0]["value"] == 16
    assert hq["target"]["value"] == 50
    assert hq["assessment"] == "mostly_achieved"

    space = by_id[PREFIX + "industrial-innovation-kpi-no03"]
    assert space["assessment"] == "partially_achieved"
    assert space["actuals"][0]["value"] == 2

    workers = by_id[PREFIX + "global-fukui-fans-kpi-no03"]
    assert workers["baseline"]["value"] == "1.1万人"
    assert workers["actuals"][0]["value"] == "15,169人"
    assert workers["target"]["value"] == "2.1万人"

    foreign_guests = by_id[PREFIX + "shinkansen-tourism-kpi-no05"]
    assert foreign_guests["actuals"][0]["value"] == "110,240人"
    assert foreign_guests["actuals"][0]["period"] == "2025年（速報値）"
    assert foreign_guests["assessment"] == "partially_achieved"

    port = by_id[PREFIX + "exchange-infrastructure-kpi-no04"]
    assert port["baseline"]["value"] == 16767
    assert port["baseline"]["period"] == "2019〜2023年平均"
    assert port["actuals"][0]["value"] == 17971

    balance = by_id[PREFIX + "migration-settlement-kpi-no01"]
    assert balance["baseline"]["value"] == -2018
    assert balance["actuals"][0]["value"] == -2721
    assert balance["target"]["value"] == "△2,000人以内"
    assert balance["assessment"] == "partially_achieved"

    ghg = by_id[PREFIX + "environment-heritage-kpi-no01"]
    assert ghg["target"]["value"] == 49
    assert ghg["target"]["period"] == "2030年度"
    # The latest published value (FY2023 flash) is registered, but
    # the prefecture's category is ―, so the assessment follows it.
    assert ghg["actuals"][0]["value"] == 31.5
    assert ghg["actuals"][0]["period"] == "2023年度（速報値）"
    assert ghg["assessment"] == "not_assessable"
    vpp = by_id[PREFIX + "environment-heritage-kpi-no04"]
    assert vpp["actuals"][0]["value"] == 2443
    assert vpp["target"]["value"] == 1000

    # The unresolved baseline discrepancy is documented, and the
    # plan book value is the registered baseline.
    crime = by_id[PREFIX + "disaster-prevention-safety-kpi-no05"]
    assert crime["baseline"]["value"] == 143
    assert crime["actuals"][0]["value"] == 114
    assert "一致しない" in crime["definition"]
    assert "28地区" in crime["definition"]

    bonds = by_id[PREFIX + "team-fukui-administration-kpi-no03"]
    assert bonds["target"]["value"] == (
        "これまでの県債残高の最大（6,684億円）を超えない水準を維持"
    )
    assert bonds["target"]["period"] == "2028年度"
    assert bonds["direction"] == "maintain"
    funds = by_id[PREFIX + "team-fukui-administration-kpi-no02"]
    assert funds["target"]["value"] == "130億円以上"

    coop = by_id[PREFIX + "wide-area-cooperation-kpi-no01"]
    assert coop["baseline"]["value"] == 27
    assert coop["baseline"]["period"] == "2020〜2024年度"
    assert coop["actuals"][0]["value"] == 7
    assert coop["target"]["value"] == 30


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
            assert embedded["assessment"] == k["assessment"]
            actual = k["actuals"][0]
            if actual["status"] == "available":
                assert embedded["actual"] == actual["value"]
            else:
                assert embedded["actual"] is None


def test_selection_catalog_covers_population() -> None:
    catalog = load_json(
        ROOT
        / "data"
        / "catalog"
        / "fukui_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1247
    assert catalog["municipality_id"] == MID
    assert catalog["population"]["project_count"] == 18
    assert catalog["population"]["fiscal_year"] == 2025
    assert "87KPI" in catalog["population"]["description"]
    assert len(catalog["selections"]) == 18
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(catalog["selections"]):
        assert sel["policy_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]


def test_evidence_packets_document_gaps() -> None:
    items = packets()
    assert len(items) == 18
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
        assert "政策" in joined
        assert "87KPI" in joined
        # Every packet records the post-governor-change finding:
        # the vision is inherited, not revised.
        review_basis = next(
            c for c in packet["claims"] if c["field"] == "review_basis"
        )
        assert "所有者本人のレビューではない" in review_basis["statement"]
        assert "長期ビジョンを継承" in review_basis["statement"]
        assert "改定・廃止の公表はない" in review_basis["statement"]
    # The crime-prevention baseline discrepancy is an open question
    # on the policy 16 packet.
    p16 = next(
        p for p in items
        if p["subject_id"] == PREFIX + "disaster-prevention-safety"
    )
    assert any("143地区" in q and "28地区" in q for q in p16["open_questions"])
