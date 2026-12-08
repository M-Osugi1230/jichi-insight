"""Issue #1376 stage 2: Okinawa Prefecture plan registration checks.

The 36 basic measures of the New Okinawa 21st Century Vision Basic
Plan (Okinawa Promotion Plan, decided 15 May 2022, FY2022-FY2031)
are registered as projects, with all 375 indicators of the current
Mid-Term Implementation Plan appendix (36 major indicators, one per
basic measure, and 339 outcome indicators, one per measure) as KPIs.

The edition was fixed first: the Basic Plan is under its FY2026
mid-term review, but only the prefecture's draft revision has been
published (the Promotion Council's report is expected in April
2027), so the current edition is registered and the draft is not.
The appendix prints no actuals or achievement grades and the
prefecture publishes no per-measure overall evaluation, so all KPIs
are not_assessable. The Phase 9/11 indicator series are a separate
layer and are untouched.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data/catalog/okinawa_prefecture_project_sources.json"
SELECTION = ROOT / "data/catalog/okinawa_prefecture_priority_project_selection.json"
PACKAGE = ROOT / "data/reviewed/okinawa-prefecture"
REGISTRY = ROOT / "apps/web/lib/projectRegistry.ts"

MID = "jp-local-470007"

# (slug, plain title, KPI count) in plan order; counts are the major
# indicator (1) plus the outcome indicators under each basic measure.
EXPECTED = [
    (
        "basic-measure-1-1",
        "世界に誇れる島しょ型環境モデル地域の形成（基本施策1-1）",
        13,
    ),
    (
        "basic-measure-1-2",
        "自然環境の保全・再生・継承及び持続可能な利用（基本施策1-2）",
        11,
    ),
    (
        "basic-measure-1-3",
        "持続可能な海洋共生社会の構築（基本施策1-3）",
        8,
    ),
    (
        "basic-measure-1-4",
        "沖縄文化の保存・継承・創造と更なる発展（基本施策1-4）",
        16,
    ),
    (
        "basic-measure-1-5",
        "悠久の歴史や伝統文化に育まれた魅力ある空間と風土の形成（基本施策1-5）",
        9,
    ),
    (
        "basic-measure-2-1",
        "子どもの貧困の解消に向けた総合的な支援の推進（基本施策2-1）",
        6,
    ),
    (
        "basic-measure-2-2",
        "誰もが安心して子育てができる環境づくり（基本施策2-2）",
        7,
    ),
    (
        "basic-measure-2-3",
        "健やかな暮らしと安心を支える充実した医療提供体制の確保（基本施策2-3）",
        18,
    ),
    (
        "basic-measure-2-4",
        "あらゆるリスクに対応する安全・安心な島づくり（基本施策2-4）",
        13,
    ),
    (
        "basic-measure-2-5",
        "高齢者・障害者等を支える福祉サービスとセーフティネットの充実（基本施策2-5）",
        12,
    ),
    (
        "basic-measure-2-6",
        "多様性を尊重する共助・共創社会の実現（基本施策2-6）",
        6,
    ),
    (
        "basic-measure-2-7",
        "安全・安心・快適に暮らせる生活基盤の充実・強化（基本施策2-7）",
        7,
    ),
    (
        "basic-measure-2-8",
        "離島・過疎地域における安全・安心の確保と魅力ある生活環境の創出（基本施策2-8）",
        12,
    ),
    (
        "basic-measure-2-9",
        "米軍基地から派生する諸問題及び戦後処理問題の解決（基本施策2-9）",
        8,
    ),
    (
        "basic-measure-3-1",
        "県民所得の着実な向上につながる企業の「稼ぐ力」の強化（基本施策3-1）",
        11,
    ),
    (
        "basic-measure-3-2",
        "世界から選ばれる持続可能な観光地の形成と沖縄観光の変革（基本施策3-2）",
        17,
    ),
    (
        "basic-measure-3-3",
        "デジタル社会を支える情報通信関連産業の高度化・高付加価値化（基本施策3-3）",
        6,
    ),
    (
        "basic-measure-3-4",
        "アジアのダイナミズムを取り込む国際物流拠点の形成と臨空・臨港型産業の集積（基本施策3-4）",
        10,
    ),
    (
        "basic-measure-3-5",
        "科学技術イノベーションの創出と次世代を担う持続可能な産業の振興（基本施策3-5）",
        8,
    ),
    (
        "basic-measure-3-6",
        "沖縄の優位性や潜在力を生かした新たな産業の創出（基本施策3-6）",
        9,
    ),
    (
        "basic-measure-3-7",
        "亜熱帯海洋性気候を生かした持続可能な農林水産業の振興（基本施策3-7）",
        30,
    ),
    (
        "basic-measure-3-8",
        "地域を支える第2次産業と県産品の振興（基本施策3-8）",
        9,
    ),
    (
        "basic-measure-3-9",
        "世界にはばたき躍動する「スポーツアイランド沖縄」の形成（基本施策3-9）",
        7,
    ),
    (
        "basic-measure-3-10",
        "島々の資源・魅力を生かし、潜在力を引き出す産業振興（基本施策3-10）",
        10,
    ),
    (
        "basic-measure-3-11",
        "誰もが安心して働ける環境づくりと多様な人材の活躍促進（基本施策3-11）",
        16,
    ),
    (
        "basic-measure-3-12",
        "持続可能な発展と県民生活を支える社会基盤の高度化及びネットワークの形成（基本施策3-12）",
        16,
    ),
    (
        "basic-measure-3-13",
        "駐留軍用地跡地の有効利用の推進（基本施策3-13）",
        5,
    ),
    (
        "basic-measure-4-1",
        "アジア・太平洋地域の平和構築に貢献する地域協力外交の展開（基本施策4-1）",
        5,
    ),
    (
        "basic-measure-4-2",
        "沖縄を結び目とするグローバルな交流ネットワークの形成（基本施策4-2）",
        7,
    ),
    (
        "basic-measure-4-3",
        "世界の島しょ地域等との国際協力活動と国際的課題への貢献（基本施策4-3）",
        6,
    ),
    (
        "basic-measure-4-4",
        "離島を核とする交流の活性化と関係人口の創出（基本施策4-4）",
        5,
    ),
    (
        "basic-measure-5-1",
        "多様な学びの享受に向けた環境づくり（基本施策5-1）",
        9,
    ),
    (
        "basic-measure-5-2",
        "「生きる力」を育む学校教育の充実（基本施策5-2）",
        17,
    ),
    (
        "basic-measure-5-3",
        "多様な能力を育て、力強く未来を拓く人づくり（基本施策5-3）",
        8,
    ),
    (
        "basic-measure-5-4",
        "人口減少に対応し、地域社会を支える人づくりと人材の確保（基本施策5-4）",
        11,
    ),
    (
        "basic-measure-5-5",
        "新たな価値を創造し、産業を牽引する人づくりと人材の確保（基本施策5-5）",
        7,
    ),
]

PROJECT_IDS = [f"{MID}-project-2022-{slug}" for slug, _, _ in EXPECTED]

SOURCE_IDS = {
    "src-okinawa-prefecture-basic-plan-page",
    "src-okinawa-prefecture-basic-plan-2022",
    "src-okinawa-prefecture-basic-plan-reference-2022",
    "src-okinawa-prefecture-midterm-appendix-2025",
    "src-okinawa-prefecture-vision-revision-portal",
}

APPENDIX = "src-okinawa-prefecture-midterm-appendix-2025"


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_source_catalog_registers_the_plan_documents() -> None:
    catalog = _load(CATALOG)
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    assert catalog["review_status"] == "reviewed"
    records = {record["id"]: record for record in catalog["records"]}
    assert set(records) == SOURCE_IDS
    for record in records.values():
        assert record["municipality_key"] == "okinawa-prefecture"
        assert record["category"] == "comprehensive_plan"
        assert record["availability"] == "published"
        assert record["review_status"] == "reviewed"
    for rid in (
        "src-okinawa-prefecture-basic-plan-2022",
        "src-okinawa-prefecture-basic-plan-reference-2022",
        "src-okinawa-prefecture-midterm-appendix-2025",
    ):
        assert records[rid]["source_kind"] == "document"
        assert "SHA-256: " in records[rid]["notes"]


def test_selection_catalog_covers_all_36_basic_measures() -> None:
    selection = _load(SELECTION)
    assert selection["issue"] == 1376
    assert selection["municipality_id"] == MID
    assert selection["municipality_key"] == "okinawa-prefecture"
    assert selection["population"]["project_count"] == 36
    assert selection["population"]["fiscal_year"] == 2022
    # The selection rule records the edition determination.
    assert "改定の確定版は未公表" in selection["selection_rule"]["description"]
    selections = selection["selections"]
    assert [s["project_id"] for s in selections] == PROJECT_IDS
    for entry, (slug, title, _) in zip(selections, EXPECTED, strict=True):
        assert entry["series_id"] == f"{MID}-project-series-{slug}"
        assert title.split("（")[0] in entry["official_title"]


def test_plan_review_records_stage2_completion() -> None:
    review = _load(PACKAGE / "plan_review.json")
    assert review["id"] == "phase36-okinawa-plan-review"
    assert review["review_status"] == "reviewed"
    assert review["next_action"].startswith("段階2で県計画を登録した")
    assert "375" in review["next_action"]
    assert "改定版は未公表" in review["next_action"]


def test_projects_register_the_36_basic_measures() -> None:
    projects = _load(PACKAGE / "projects.json")
    assert [p["id"] for p in projects] == PROJECT_IDS
    for project, (slug, title, kpi_count) in zip(projects, EXPECTED, strict=True):
        assert project["municipality_id"] == MID
        assert project["fiscal_year"] == 2022
        assert project["series_id"] == f"{MID}-project-series-{slug}"
        assert project["plain_title"] == title
        assert len(project["kpis"]) == kpi_count
        # No basic-measure-level budget is published; nothing is synthesised.
        assert project["budget_records"][0]["amount_yen"] is None
        # No per-measure overall evaluation is published.
        evaluation = project["official_evaluation"]
        assert evaluation["rating"] is None
        assert evaluation["direction"] is None
        assert "公表していない" in evaluation["note"]
        assert project["sources"] == [
            "src-okinawa-prefecture-basic-plan-page",
            "src-okinawa-prefecture-basic-plan-2022",
            "src-okinawa-prefecture-basic-plan-reference-2022",
            APPENDIX,
        ]
    # The purposes enumerate every expansion (107) and measure (339).
    purposes = "".join(p["purpose"] for p in projects)
    assert purposes.count("施策展開") == 107 + 36  # plus the header phrase
    assert len(re.findall(r"\d+-\(\d+\)-[ァ-ヶ]-", purposes)) == 339


def test_kpis_register_all_375_indicators() -> None:
    kpis = _load(PACKAGE / "project_kpis.json")
    assert len(kpis) == 375
    schema = _load(ROOT / "schemas/kpi.schema.json")
    validator = jsonschema.Draft202012Validator(schema)
    expected_ids = []
    serial = 0
    for project_id, (_, _, count) in zip(PROJECT_IDS, EXPECTED, strict=True):
        for _ in range(count):
            serial += 1
            expected_ids.append(f"{project_id}-kpi-no{serial:03d}")
    assert [k["id"] for k in kpis] == expected_ids
    counts = Counter(k["project_id"] for k in kpis)
    for project_id, (_, _, count) in zip(PROJECT_IDS, EXPECTED, strict=True):
        assert counts[project_id] == count
    for kpi in kpis:
        assert list(validator.iter_errors(kpi)) == [], kpi["id"]
        assert kpi["review_status"] == "reviewed"
        assert kpi["confidence"] == "high"
        # The appendix prints no actuals or grades.
        assert kpi["actuals"] == []
        assert kpi["assessment"] == "not_assessable"
        assert kpi["target"]["status"] == "available"
        assert kpi["target"]["period"] == "R9年度"
        assert kpi["sources"] == [APPENDIX]
        # Each definition cites its Phase 9/11 record (separate layer).
        assert "okinawa-midterm-" in kpi["definition"]
    # Exactly one baseline is printed as "-" and stays unpublished.
    statuses = Counter(k["baseline"]["status"] for k in kpis)
    assert statuses == {"available": 374, "not_published": 1}


def test_kpi_spot_values_match_the_appendix() -> None:
    kpis = {k["id"]: k for k in _load(PACKAGE / "project_kpis.json")}
    p11 = f"{MID}-project-2022-basic-measure-1-1"
    co2 = kpis[f"{p11}-kpi-no001"]
    assert co2["name"] == "二酸化炭素排出量"
    assert co2["baseline"]["value"] == "1,032万t-CO₂"
    assert co2["baseline"]["period"] == "R3年度"
    assert co2["target"]["value"] == "876万t-CO₂"
    assert co2["direction"] == "decrease"
    # The renewable-energy outcome indicator's target cell is the
    # appendix's own misprint and is kept exactly as printed.
    renewable = kpis[f"{p11}-kpi-no002"]
    assert renewable["name"] == "再生可能エネルギー電源比率"
    assert renewable["baseline"]["value"] == "11.1%"
    assert renewable["target"]["value"] == "876万t-CO₂"
    assert "訂正せず保持する" in renewable["definition"]
    # The one unpublished baseline stays null.
    reemployment = kpis[f"{MID}-project-2022-basic-measure-3-11-kpi-no269"]
    assert reemployment["baseline"]["value"] is None
    assert reemployment["baseline"]["status"] == "not_published"
    # A qualitative target (one of the nine) keeps its printed text.
    incidents = [
        k for k in kpis.values() if k["name"] == "米軍基地関係事件・事故数（刑法犯等含む）"
    ][0]
    assert incidents["target"]["value"] == "可能な限り減少させる"
    assert incidents["direction"] == "decrease"
    assert incidents["unit"] == "件"


def test_project_kpi_summaries_match_kpi_records() -> None:
    projects = _load(PACKAGE / "projects.json")
    kpis = {k["id"]: k for k in _load(PACKAGE / "project_kpis.json")}
    serial = 0
    for project in projects:
        for summary in project["kpis"]:
            serial += 1
            record = kpis[f"{project['id']}-kpi-no{serial:03d}"]
            assert summary["name"] == record["name"]
            assert summary["baseline"] == record["baseline"]["value"]
            assert summary["target"] == record["target"]["value"]
            assert summary["assessment"] == record["assessment"]
            assert summary["unit"] == record["unit"]
            assert summary["actual"] is None


def test_evidence_packets_document_the_registration_unit() -> None:
    packets = _load(PACKAGE / "project_evidence_packets.json")
    assert [p["subject_id"] for p in packets] == PROJECT_IDS
    for packet in packets:
        assert packet["id"] == f"evidence-{packet['subject_id']}"
        fields = {claim["field"] for claim in packet["claims"]}
        assert {
            "plan_version", "registration_unit", "official_title",
            "selection", "purpose", "responsible_department",
            "budget_records", "kpis", "official_evaluation",
            "phase_layer_relation",
        } <= fields
        version = next(c for c in packet["claims"] if c["field"] == "plan_version")
        assert "改定の確定版は未公表" in version["statement"]
        assert any("改定版" in q for q in packet["open_questions"])
        assert any("那覇市" in q for q in packet["open_questions"])


def test_phase_layer_is_untouched() -> None:
    manifest = _load(ROOT / "data/catalog/okinawa_midterm_indicator_review_manifest.json")
    assert manifest["reviewed_indicator_count"] == 375
    assert manifest["policy_achievement_assessed_indicator_count"] == 0


def test_registry_wiring() -> None:
    registry = REGISTRY.read_text(encoding="utf-8")
    import_line = (
        'import okinawaPrefProjects from '
        '"../../../data/reviewed/okinawa-prefecture/projects.json";'
    )
    assert import_line in registry
    assert '"okinawa-prefecture": { name: "沖縄県"' in registry
    assert '"okinawa-prefecture"' in registry
