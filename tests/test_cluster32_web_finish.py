"""Issues #1317/#1318: cluster-32 (Tottori/Shimane) Web-finish contracts."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUGS = ("tottori-prefecture", "tottori-city", "shimane-prefecture", "matsue-city")


def src(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def data(path: str):
    return json.loads(src(path))


ASSEMBLY_REGISTRY = src("apps/web/lib/assemblyRegistry.ts")
ASSEMBLIES = src("apps/web/app/assemblies/page.tsx")
ASSEMBLY_DETAIL = src("apps/web/app/assemblies/[slug]/page.tsx")
MUNICIPALITIES = src("apps/web/app/municipalities/page.tsx")
SITEMAP = src("apps/web/app/sitemap.ts")
REVIEW_COMPONENT = src("apps/web/components/TohokuMunicipalityReview.tsx")
DISCOVERY = src("apps/web/lib/municipalityDiscovery.ts")
PROJECT_REGISTRY = src("apps/web/lib/projectRegistry.ts")
TOHOKU_FINANCE = src("apps/web/lib/tohokuFinance.ts")
EXPORT_VALIDATOR = src("scripts/validate_static_export.py")


def test_all_four_assemblies_registered_with_stage4_catalogs():
    for slug in SLUGS:
        assert f'"{slug}"' in ASSEMBLY_REGISTRY
    for catalog in (
        "tottori_prefecture_assembly_sources.json",
        "tottori_city_assembly_sources.json",
        "shimane_prefecture_assembly_sources.json",
        "matsue_city_assembly_sources.json",
    ):
        assert catalog in ASSEMBLY_REGISTRY
    # Tottori Prefecture records expense amounts under grant_yen /
    # expenditure_yen without the access/status fields, Shimane
    # Prefecture omits report_status, and Matsue City's
    # economics-committee trip omits the participants list while its
    # trips omit policy_follow_up; all are normalized from the
    # registered disclosure profiles without inventing values.
    assert (
        "normalizeTottoriPrefectureExpenses(tottoriPrefectureExpenses)"
        in ASSEMBLY_REGISTRY
    )
    assert (
        "normalizeShimanePrefectureExpenses(shimanePrefectureExpenses)"
        in ASSEMBLY_REGISTRY
    )
    assert "normalizeMatsueCityTrips(matsueCityTrips)" in ASSEMBLY_REGISTRY


def test_assembly_counts_and_attention_notes_match_stage4_records():
    assert "101議会" in ASSEMBLIES
    assert "鳥取・島根・山口・佐賀・長崎・大分・宮崎・鹿児島・沖縄の101議会" in ASSEMBLIES
    assert "101議会の一覧に戻る" in ASSEMBLY_DETAIL
    for phrase in (
        "議案108件分を登録し、会派別賛否は議員別からの集計です",
        "令和7年度決算3件は継続審査中です",
        "議案116件・表決99件分を登録し、会派別賛否は議員別からの集計です",
        "令和7年度決算5件は認定済みです",
        "議案125件・表決118件分を登録し、会派別賛否は議員別からの集計です",
        "令和7年度決算7件は継続審査中です",
        "議案140件・表決118件分を登録し、会派別賛否は議員別からの集計です",
        "表決方法は会議録と突合済みで、全件電子表決です",
        "令和7年度決算14件は認定済みです",
    ):
        assert phrase in ASSEMBLY_DETAIL


def test_registered_assembly_data_counts():
    expected = {
        # slug: (proposals, expenses, votes, faction votes, published)
        "tottori-prefecture": (108, 47, 108, 432, 108),
        "tottori-city": (116, 11, 99, 594, 99),
        "shimane-prefecture": (125, 41, 118, 708, 118),
        "matsue-city": (140, 36, 118, 708, 118),
    }
    expected_methods = {
        "tottori-prefecture": {"unknown": 108},
        "tottori-city": {"unknown": 99},
        "shimane-prefecture": {"unknown": 118},
        "matsue-city": {"recorded": 118},
    }
    for slug, counts in expected.items():
        base = f"data/reviewed/{slug}/assembly"
        proposals = data(f"{base}/proposals.json")
        expenses = data(f"{base}/political_activity_expenses.json")
        votes = data(f"{base}/votes.json")
        faction_votes = data(f"{base}/faction_votes.json")
        published = sum(
            1 for vote in votes
            if vote["member_vote_availability"] == "published"
        )
        assert (
            len(proposals), len(expenses), len(votes),
            len(faction_votes), published,
        ) == counts
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        assert methods == expected_methods[slug]


def test_prefecture_pages_discovery_and_sitemap():
    tottori_page = src("apps/web/app/municipalities/tottori-prefecture/page.tsx")
    shimane_page = src("apps/web/app/municipalities/shimane-prefecture/page.tsx")
    assert "輝く鳥取創造総合戦略" in tottori_page
    assert "第2期島根創生計画" in shimane_page
    for slug in ("tottori-prefecture", "shimane-prefecture"):
        assert f'slug="{slug}"' in (
            tottori_page if slug.startswith("tottori") else shimane_page
        )
        assert f'"/municipalities/{slug}"' in SITEMAP
        assert f'lastModifiedByRoute.set("/municipalities/{slug}"' in SITEMAP
        assert f'"{slug}"' in TOHOKU_FINANCE
        assert f'"{slug}"' in PROJECT_REGISTRY
        assert f'"{slug}"' in DISCOVERY
        assert f'"{slug}"' in REVIEW_COMPONENT
    assert 'code: "31", area: "鳥取県・鳥取市"' in MUNICIPALITIES
    assert 'code: "32", area: "島根県・松江市"' in MUNICIPALITIES


def test_projects_connected_in_registry():
    tottori_projects = data("data/reviewed/tottori-prefecture/projects.json")
    shimane_projects = data("data/reviewed/shimane-prefecture/projects.json")
    assert len(tottori_projects) == 4
    assert len(shimane_projects) == 8
    assert "normalizeTottoriProjects(tottoriPrefProjects)" in PROJECT_REGISTRY
    assert "normalizeShimaneProjects(shimanePrefProjects)" in PROJECT_REGISTRY
    assert "tottori_prefecture_project_sources.json" in PROJECT_REGISTRY
    assert "shimane_prefecture_project_sources.json" in PROJECT_REGISTRY


def test_export_validator_covers_cluster32():
    assert "def validate_cluster32_export()" in EXPORT_VALIDATOR
    assert "failures.extend(validate_cluster32_export())" in EXPORT_VALIDATOR
    assert "101議会" in EXPORT_VALIDATOR
    for slug in SLUGS:
        assert f'"municipalities/{slug}/index.html"' in EXPORT_VALIDATOR
        assert f'"assemblies/{slug}/index.html"' in EXPORT_VALIDATOR
