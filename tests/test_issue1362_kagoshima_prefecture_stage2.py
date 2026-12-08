"""Stage 2 (Issue #1362): Kagoshima Prefecture's plan pillars/KPIs.

The Kagoshima Future Creation Vision (revised edition, March
2022) is registered in the document's own structure: its fifteen
pillars (Chapter 4, "basic directions of policy development")
become 15 projects, with each pillar's printed policy framework
(intermediate items and sub-items) recorded in its purpose. The
vision itself carries no pillar-level numerical targets; the
targets are delegated to the individual plans, and the
prefecture's official compilation "Kagoshima Future Creation
Vision (revised edition) and the individual plans: their relation
and numerical targets" (July 2026 edition) lists them pillar by
pillar. All 321 printed rows are registered as KPIs exactly as
printed, including rows the compilation re-lists under several
pillars/measures. The compilation has no actuals or progress
evaluation columns and the prefecture publishes no pillar-level
overall evaluation, so every KPI is not_assessable and the
projects' official_evaluation rating is null. The Phase 9 target
statements (304 records, from the October 2025 edition of the
compilation) are a separate layer and are untouched; the October
2025 edition URL no longer exists on the prefecture's site, so
stage 2 registers from the current July 2026 edition and records
the edition difference.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "data" / "reviewed" / "kagoshima-prefecture"
MID = "jp-local-460001"
PREFIX = f"{MID}-project-2022-"
SRC_PAGE = "kagoshima-pref-vision-page"
SRC_TARGETS = "kagoshima-pref-vision-targets-r8"
BOOK_SOURCES = {
    1: "kagoshima-pref-vision-book-ch4a",
    2: "kagoshima-pref-vision-book-ch4a",
    3: "kagoshima-pref-vision-book-ch4a",
    4: "kagoshima-pref-vision-book-ch4b",
    5: "kagoshima-pref-vision-book-ch4b",
    6: "kagoshima-pref-vision-book-ch4c",
    7: "kagoshima-pref-vision-book-ch4c",
    8: "kagoshima-pref-vision-book-ch4c",
    9: "kagoshima-pref-vision-book-ch4d",
    10: "kagoshima-pref-vision-book-ch4d",
    11: "kagoshima-pref-vision-book-ch4d",
    12: "kagoshima-pref-vision-book-ch4e",
    13: "kagoshima-pref-vision-book-ch4e",
    14: "kagoshima-pref-vision-book-ch4e",
    15: "kagoshima-pref-vision-book-ch4f",
}
ALL_SOURCES = [
    SRC_PAGE,
    SRC_TARGETS,
    "kagoshima-pref-vision-book-front",
    "kagoshima-pref-vision-book-ch4a",
    "kagoshima-pref-vision-book-ch4b",
    "kagoshima-pref-vision-book-ch4c",
    "kagoshima-pref-vision-book-ch4d",
    "kagoshima-pref-vision-book-ch4e",
    "kagoshima-pref-vision-book-ch4f",
]
PARENT = (
    "かごしま未来創造ビジョン〈改訂版〉"
    "（2018年3月策定、2022年3月改訂、おおむね10年）"
)

# (slug, official title, policy area, KPI count) in plan order.
EXPECTED = [
    ("pillar01-individuality",
     "誰もが個性と能力を発揮し活躍できる社会の実現", "welfare", 9),
    ("pillar02-childrearing",
     "結婚，妊娠・出産，子育ての希望がかなう社会の実現", "childcare", 7),
    ("pillar03-health-longevity",
     "健康で長生きできる社会の実現と良質な医療・介護の確保", "health", 17),
    ("pillar04-education-culture-sports",
     "地域を愛し世界に通用する人材の育成，文化・スポーツの振興",
     "education", 63),
    ("pillar05-decarbonization-nature",
     "脱炭素社会の実現と豊かな自然との共生", "environment", 39),
    ("pillar06-safety-security",
     "安心・安全な県民生活の実現", "safety", 16),
    ("pillar07-living-environment-land",
     "快適な生活環境の向上と世界につながる県土の創造",
     "infrastructure", 5),
    ("pillar08-regional-migration",
     "個性を生かした地域づくりと移住・交流の促進", "other", 12),
    ("pillar09-amami-islands",
     "多様で魅力ある奄美・離島の振興", "other", 11),
    ("pillar10-agri-forestry-fisheries",
     "農林水産業の「稼ぐ力」の向上", "agriculture", 26),
    ("pillar11-tourism",
     "観光の「稼ぐ力」の向上", "tourism", 6),
    ("pillar12-industry",
     "企業の「稼ぐ力」の向上", "industry", 45),
    ("pillar13-careers",
     "多彩なキャリアをデザインできる働き方の創出", "employment", 20),
    ("pillar14-digital",
     "デジタルテクノロジーを活用した県民の暮らしの質の向上",
     "digital", 41),
    ("pillar15-public-finance",
     "持続可能な行財政運営", "finance", 4),
]

# Governor promise ids linked to each pillar at stage 3
# (Issue #1362), in the same plan order as EXPECTED. The
# price-rise support promise (promise-001) has no
# corresponding pillar and stays unlinked.
_GOV = "jp-local-460001-executive-2024-07-28-promise-"
EXPECTED_PROMISE_LINKS = [
    [],
    [_GOV + "007"],
    [],
    [],
    [_GOV + "009", _GOV + "011"],
    [],
    [],
    [_GOV + "006"],
    [_GOV + "010", _GOV + "011"],
    [_GOV + "002"],
    [_GOV + "003"],
    [_GOV + "004"],
    [_GOV + "005"],
    [_GOV + "008"],
    [],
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
        ROOT / "data" / "catalog" / "kagoshima_prefecture_project_sources.json"
    )
    assert catalog["scope"] == "pilot"
    assert catalog["version"] == "1.0.0"
    records = {r["id"]: r for r in catalog["records"]}
    assert set(records) == set(ALL_SOURCES)
    for record in records.values():
        assert record["municipality_key"] == "kagoshima-prefecture"
        assert record["review_status"] == "reviewed"
        assert record["availability"] == "published"
    assert records[SRC_PAGE]["url"] == (
        "http://www.pref.kagoshima.jp/ac01/kensei/keikaku/vision/"
        "documents/new_vision.html"
    )
    assert records[SRC_TARGETS]["url"].endswith(
        "64629_20261020145255-1.pdf"
    )
    assert (
        "52f2062b4cfdcf6f3e53c451cb8a57e5e7c2df90dcaa59ee81f02d04e652bd42"
        in records[SRC_TARGETS]["notes"]
    )


def test_selection_catalog() -> None:
    catalog = load_json(
        ROOT / "data" / "catalog"
        / "kagoshima_prefecture_priority_project_selection.json"
    )
    assert catalog["issue"] == 1362
    assert catalog["municipality_id"] == MID
    assert catalog["municipality_key"] == "kagoshima-prefecture"
    assert catalog["population"]["project_count"] == 15
    assert catalog["population"]["fiscal_year"] == 2022
    assert "15の柱" in catalog["population"]["description"]
    assert "321件" in catalog["population"]["description"]
    selections = catalog["selections"]
    assert len(selections) == 15
    project_ids = {p["id"] for p in projects()}
    for i, sel in enumerate(selections):
        assert sel["policy_number"] == i + 1
        assert sel["project_id"] in project_ids
        assert sel["official_title"] == EXPECTED[i][1]
        assert sel["source_ids"] == [
            SRC_PAGE,
            BOOK_SOURCES[i + 1],
            SRC_TARGETS,
        ]


def test_plan_review_covers_stage2() -> None:
    review = load_json(PKG / "plan_review.json")
    assert review["id"] == "phase35-kagoshima-plan-review"
    assert review["official_code"] == "460001"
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
    assert "321件" in impl["statement"]
    governance = next(
        r for r in review["records"]
        if r["evidence_role"] == "progress_governance"
    )
    assert "not_assessable" in governance["statement"]
    identity = next(
        r for r in review["records"]
        if r["evidence_role"] == "current_plan_identity"
    )
    assert identity["value"].startswith("かごしま未来創造ビジョン")


def test_projects_register_all_15_pillars() -> None:
    items = projects()
    assert len(items) == 15
    assert [p["id"] for p in items] == [PREFIX + e[0] for e in EXPECTED]
    assert [p["official_title"] for p in items] == [e[1] for e in EXPECTED]
    for i, p in enumerate(items):
        assert p["municipality_id"] == MID
        assert p["fiscal_year"] == 2022
        assert p["review_status"] == "reviewed"
        assert p["confidence"] == "high"
        assert p["policy_area"] == EXPECTED[i][2]
        assert p["parent_policy"] == PARENT
        assert p["series_id"] == f"{MID}-project-series-{EXPECTED[i][0]}"
        assert p["sources"] == [
            SRC_PAGE,
            BOOK_SOURCES[i + 1],
            SRC_TARGETS,
        ]
        assert len(p["kpis"]) == EXPECTED[i][3]
        assert len(p["budget_records"]) == 1
        record = p["budget_records"][0]
        assert record["amount_yen"] is None
        assert record["fiscal_year"] == 2022
        assert "公表していない" in record["note"]
        evaluation = p["official_evaluation"]
        assert evaluation["rating"] is None
        assert evaluation["direction"] is None
        assert "県は柱単位の総合評価を公表していない" in evaluation["note"]
        # Departments are set per individual plan/project, not per
        # pillar.
        assert p["responsible_department"] is None
        # Promise links were registered at stage 3 (Issue #1362).
        assert p["related_promise_ids"] == EXPECTED_PROMISE_LINKS[i]
        assert "施策体系" in p["purpose"]
        assert "中項目" in p["purpose"]


def test_kpis_register_all_321_indicators() -> None:
    items = kpis()
    assert len(items) == 321
    ids = [k["id"] for k in items]
    assert len(set(ids)) == 321
    assert Counter(k["assessment"] for k in items) == Counter({
        "not_assessable": 321,
    })
    by_project: dict[str, list[int]] = {}
    for k in items:
        assert k["review_status"] == "reviewed"
        assert k["confidence"] == "high"
        assert k["causality_note"] is None
        assert k["sources"] == [SRC_TARGETS]
        if k["id"] == PREFIX + "pillar15-public-finance-kpi-no01":
            # The balanced-budget indicator has no unit.
            assert k["unit"] is None
        else:
            assert k["unit"] is not None
        assert k["baseline"]["source_ids"] == [SRC_TARGETS]
        assert k["target"]["source_ids"] == [SRC_TARGETS]
        assert k["target"]["status"] == "available"
        assert k["target"]["value"] is not None
        if k["baseline"]["status"] == "not_published":
            assert k["baseline"]["value"] is None
        else:
            assert k["baseline"]["status"] == "available"
            assert k["baseline"]["value"] is not None
        # The compilation carries no actuals column.
        assert k["actuals"] == []
        assert "not_assessableとした" in k["definition"]
        number = int(k["id"].rsplit("-kpi-no", 1)[1])
        by_project.setdefault(k["project_id"], []).append(number)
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
            assert summary["assessment"] == record["assessment"]
            assert summary["actual"] is None


def test_kpi_spot_values() -> None:
    items = kpis()
    by_id = {k["id"]: k for k in items}

    # First KPI of the plan (pillar 1, long-life plan).
    first = by_id[PREFIX + "pillar01-individuality-kpi-no01"]
    assert first["name"].startswith("「週１回以上、毎回運動を実施する」")
    assert first["baseline"]["value"] == 3.7
    assert first["target"]["value"] == 5
    assert first["unit"] == "%"

    # Waiting-list children: the July 2026 edition prints the
    # FY2030 target (the October 2025 edition printed FY2024).
    waiting = by_id[PREFIX + "pillar02-childrearing-kpi-no04"]
    assert waiting["name"] == "保育所等待機児童数"
    assert waiting["baseline"]["value"] == 61
    assert waiting["baseline"]["period"] == "R5年度"
    assert waiting["target"]["value"] == 0
    assert waiting["target"]["period"] == "R11年度"
    assert waiting["unit"] == "人"

    # Healthy life expectancy: the baseline is the printed pair of
    # male/female values and the target is a printed sentence.
    health = by_id[PREFIX + "pillar03-health-longevity-kpi-no01"]
    assert health["baseline"]["value"] == "男性73.40 女性76.23"
    assert health["target"]["value"] == (
        "平均寿命の増加分 を上回る健康寿命 の増加"
    )
    assert health["unit"] == "年"
    assert health["direction"] == "increase"

    # Greenhouse gases: the baseline period is printed but the
    # baseline value is a dash, so it stays unpublished.
    ghg = by_id[
        PREFIX + "pillar05-decarbonization-nature-kpi-no01"
    ]
    assert ghg["baseline"]["status"] == "not_published"
    assert ghg["baseline"]["period"] == "H25年度"
    assert ghg["baseline"]["value"] is None
    assert ghg["target"]["value"] == "46％削減（森林 吸収量を含む）"
    assert ghg["direction"] == "decrease"

    # The traffic-safety plan prints its target period as
    # "R12.12"; it is transcribed as printed.
    traffic = next(
        k for k in items if k["name"] == "交通事故死者数41人以下"
    )
    assert traffic["target"]["period"] == "R12.12"
    assert traffic["baseline"]["period"] == "R2～R7"
    assert traffic["baseline"]["value"] == 43
    assert traffic["target"]["value"] == "41人以下"

    # Tourism consumption is re-listed under pillars 9 (three
    # measures), 11 and 14: five registrations, as printed.
    tourism = [k for k in items if k["name"] == "観光消費額"]
    assert len(tourism) == 5
    for k in tourism:
        assert k["baseline"]["value"] == "約2,929億円"
        assert k["target"]["value"] == 4100

    # The forestry plan's timber-output target is re-listed ten
    # times across pillars 5, 6, 8, 9, 10, 13 and 14.
    timber = [k for k in items if k["name"] == "木材生産額の５割アップ"]
    assert len(timber) == 10
    for k in timber:
        assert k["baseline"]["value"] == 102
        assert k["target"]["value"] == 150
        assert "再掲" in k["definition"]

    # The fisheries production value is printed with different
    # targets in the pillar-10 and pillar-14 listings; both are
    # registered as printed.
    production = [
        k for k in items if k["name"] == "生産額（漁業生産額）"
    ]
    assert len(production) == 2
    assert {k["target"]["value"] for k in production} == {
        "123,303 百万円",
        "107,257 百万円",
    }

    # Prefectural-bond balance: the printed baseline and target
    # use different scales (oku/trillion yen), so no direction is
    # asserted.
    bonds = by_id[PREFIX + "pillar15-public-finance-kpi-no02"]
    assert bonds["baseline"]["value"] == "1兆598億円"
    assert bonds["target"]["value"] == "1.1兆円程度"
    assert bonds["direction"] == "not_applicable"


def test_evidence_packets_cover_all_projects() -> None:
    items = packets()
    assert len(items) == 15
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
