"""Issue #1209 stage 2: Tokyo Metropolis plan (2050 Tokyo Strategy) registration.

The population is the official policy-target list (January 2026 edition):
25 policy areas, 99 policies and 304 policy targets. The registration unit
follows the printed structure (policy area > policy > policy target):
policies are projects and policy targets are KPIs. Policy area 25
(Tama / islands) has no policy subdivision, so the area itself is the
project; projects total 100. The target list publishes each target's trend
as a chart without a tabular current value, so every baseline is
not_published and no chart-read value is registered.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "reviewed" / "tokyo-prefecture"
PREFIX = "jp-local-130001-project-2025-"
KPI_COUNTS = [
    4, 4, 1, 2, 6, 1, 6, 3, 2, 4, 5, 2, 1, 5, 2, 2, 1, 3, 2, 4,
    3, 3, 1, 4, 6, 2, 2, 4, 1, 2, 2, 6, 2, 7, 6, 7, 2, 3, 3, 3,
    1, 3, 1, 4, 4, 2, 2, 2, 3, 1, 2, 4, 3, 2, 2, 5, 1, 2, 2, 3,
    3, 2, 3, 2, 1, 5, 1, 3, 2, 3, 1, 2, 3, 2, 7, 4, 6, 3, 3, 6,
    1, 1, 5, 6, 9, 4, 6, 2, 3, 2, 2, 1, 3, 2, 1, 2, 2, 1, 2, 9,
]
CLAIM_FIELDS = {
    "registration_unit", "official_title", "selection", "purpose",
    "responsible_department", "budget_records", "official_evaluation",
    "kpis", "review_basis",
}


def load(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def test_projects_match_the_printed_policy_structure() -> None:
    projects = load("projects.json")
    assert len(projects) == 100
    assert [len(p["kpis"]) for p in projects] == KPI_COUNTS
    assert sum(KPI_COUNTS) == 304
    assert projects[0]["id"] == PREFIX + "child-perspective-policy"
    assert projects[0]["official_title"] == "子供目線に立った政策の推進"
    assert projects[0]["parent_policy"] == "政策分野01「子供（Children）」"
    assert projects[-1]["id"] == PREFIX + "tama-islands"
    assert projects[-1]["official_title"] == "多摩・島しょ"
    for project in projects:
        assert project["municipality_id"] == "jp-local-130001"
        assert project["fiscal_year"] == 2025
        assert project["review_status"] == "reviewed"
        assert project["official_evaluation"] is None
        assert project["responsible_department"] is None
        assert project["related_promise_ids"] == []
        assert project["budget_records"][0]["amount_yen"] is None
        assert "公表していない" in project["budget_records"][0]["note"]


def test_kpis_cover_every_policy_target_card_in_order() -> None:
    cards = json.loads(
        (ROOT / "data" / "reviewed" / "tokyo_policy_target_cards.json")
        .read_text(encoding="utf-8"))["items"]
    kpis = load("project_kpis.json")
    assert len(kpis) == len(cards) == 304
    for number, (kpi, card) in enumerate(zip(kpis, cards, strict=True), start=1):
        assert kpi["id"].endswith(f"-kpi-no{number:03d}")
        assert kpi["name"] == card["target_name_original"]
        assert kpi["target"]["value"] == card["target_name_original"]
        assert kpi["target"]["status"] == "available"
        assert kpi["baseline"]["status"] == "not_published"
        assert kpi["baseline"]["value"] is None
        assert kpi["actuals"] == []
        assert kpi["assessment"] == "not_assessable"
        assert "not_assessable" in kpi["definition"]
        assert "not_published" in kpi["definition"]


def test_kpi_spot_values() -> None:
    by_id = {k["id"]: k for k in load("project_kpis.json")}
    first = by_id[PREFIX + "child-perspective-policy-kpi-no001"]
    assert first["name"] == "「毎日たくさん笑っている」子供の割合を85%以上まで向上"
    assert first["unit"] == "％"
    assert first["direction"] == "increase"
    assert first["target"]["period"] == "2035年"
    platform = by_id[PREFIX + "senior-friendly-outing-kpi-no062"]
    assert platform["name"] == "地下鉄駅のホームドア整備率を100％※に向上（2025年度）"
    assert platform["target"]["period"] == "2025年度"
    renewable = [k for k in by_id.values()
                 if k["project_id"] == PREFIX + "renewable-energy-mainstream"]
    assert len(renewable) == 7


def test_embedded_kpis_match_detailed_kpis() -> None:
    projects = load("projects.json")
    kpis = {k["id"]: k for k in load("project_kpis.json")}
    seen = 0
    for project in projects:
        detailed = [k for k in kpis.values() if k["project_id"] == project["id"]]
        assert len(detailed) == len(project["kpis"])
        for embedded, detail in zip(project["kpis"], detailed, strict=True):
            assert embedded["name"] == detail["name"]
            assert embedded["unit"] == detail["unit"]
            assert embedded["target"] == detail["target"]["value"]
            assert embedded["baseline"] is None
            assert detail["baseline"]["status"] == "not_published"
            assert embedded["actual"] is None
            assert embedded["assessment"] == "not_assessable"
            seen += 1
    assert seen == 304


def test_selection_catalog_covers_the_population() -> None:
    selection = json.loads(
        (ROOT / "data" / "catalog" / "tokyo_prefecture_priority_project_selection.json")
        .read_text(encoding="utf-8"))
    assert selection["issue"] == 1209
    assert selection["municipality_id"] == "jp-local-130001"
    assert selection["population"]["project_count"] == 100
    project_ids = {p["id"] for p in load("projects.json")}
    selected = {s["project_id"] for s in selection["selections"]}
    assert selected == project_ids
    assert len(selection["selections"]) == 100


def test_evidence_packets_state_the_gaps() -> None:
    packets = load("project_evidence_packets.json")
    projects = load("projects.json")
    assert len(packets) == 100
    assert {p["subject_id"] for p in packets} == {p["id"] for p in projects}
    for packet in packets:
        assert {c["field"] for c in packet["claims"]} == CLAIM_FIELDS
        assert packet["open_questions"]
        claims = {c["field"]: c for c in packet["claims"]}
        assert "公表していない" in claims["budget_records"]["statement"]
        assert "公表されていない" in claims["responsible_department"]["statement"]
        assert "所有者本人のレビューではない" in claims["review_basis"]["review_note"]
        assert "印字構造" in claims["registration_unit"]["statement"]
