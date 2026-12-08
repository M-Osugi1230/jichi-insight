"""Issues #1332/#1333: cluster-33 (Yamaguchi/Saga) Web-finish contracts."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUGS = ("yamaguchi-prefecture", "yamaguchi-city", "saga-prefecture", "saga-city")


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
        "yamaguchi_prefecture_assembly_sources.json",
        "yamaguchi_city_assembly_sources.json",
        "saga_prefecture_assembly_sources.json",
        "saga_city_assembly_sources.json",
    ):
        assert catalog in ASSEMBLY_REGISTRY
    # Yamaguchi Prefecture's disclosure items omit the per-item note
    # and source URL and its expense records omit the breakdown,
    # Saga Prefecture omits report_status on its expense records,
    # and Yamaguchi City's trips omit policy_follow_up; all are
    # normalized without inventing values.
    assert (
        "normalizeYamaguchiPrefectureDisclosure(yamaguchiPrefectureDisclosure)"
        in ASSEMBLY_REGISTRY
    )
    assert (
        "normalizeYamaguchiPrefectureExpenses(yamaguchiPrefectureExpenses)"
        in ASSEMBLY_REGISTRY
    )
    assert (
        "normalizeSagaPrefectureExpenses(sagaPrefectureExpenses)"
        in ASSEMBLY_REGISTRY
    )
    assert "normalizeYamaguchiCityTrips(yamaguchiCityTrips)" in ASSEMBLY_REGISTRY
    # Yamaguchi City spans two terms across the 2026 election, so it
    # is registered through the prior-term aware builder.
    assert "registryWithPriorTerm(" in ASSEMBLY_REGISTRY
    assert '"yamaguchi-city": registryWithPriorTerm(' in ASSEMBLY_REGISTRY


def test_assembly_counts_and_attention_notes_match_stage4_records():
    assert "101議会" in ASSEMBLIES
    assert "鳥取・島根・山口・佐賀・長崎・大分・宮崎・鹿児島・沖縄の101議会" in ASSEMBLIES
    assert "101議会の一覧に戻る" in ASSEMBLY_DETAIL
    for phrase in (
        "議案86件・表決80件分を登録し、議員別の賛否は公表されていないため復元しません",
        "令和7年度決算6件は継続審査中です",
        "旧任期（定数34人）と新任期（定数32人）の2任期分を登録しています",
        "令和7年度決算14件は認定済みです",
        "議案106件分を登録し、会派別賛否は議員別からの集計です",
        "表決方法は会議録速報版と突合済みで、全件起立採決です",
        "令和7年度決算2件は2026年11月26日に認定済みです",
        "賛否が分かれた14件分のみ市議会だよりで公表されています",
        "令和7年度決算9件は認定済みです",
        "政務活動費は市の公開ページが一時停止中のため、金額は登録していません",
    ):
        assert phrase in ASSEMBLY_DETAIL


def test_registered_assembly_data_counts():
    expected = {
        # slug: (proposals, expenses, votes, faction votes, published)
        "yamaguchi-prefecture": (86, 46, 80, 946, 0),
        "yamaguchi-city": (122, 8, 117, 936, 117),
        "saga-prefecture": (106, 5, 106, 530, 106),
        "saga-city": (87, 0, 87, 126, 14),
    }
    expected_methods = {
        "yamaguchi-prefecture": {"unknown": 80},
        "yamaguchi-city": {"unknown": 117},
        "saga-prefecture": {"standing": 106},
        "saga-city": {"standing": 14, "voice": 73},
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


def test_yamaguchi_city_registers_both_terms():
    records = data("data/reviewed/yamaguchi-city/assembly/assembly_records.json")
    assert [record["id"] for record in records] == [
        "jp-local-352039-assembly-2022",
        "jp-local-352039-assembly-2026",
    ]
    assert [record["seat_count"] for record in records] == [34, 32]
    profiles = data("data/reviewed/yamaguchi-city/assembly/disclosure_profiles.json")
    assert [profile["assembly_id"] for profile in profiles] == [
        "jp-local-352039-assembly-2022",
        "jp-local-352039-assembly-2026",
    ]
    sessions = data("data/reviewed/yamaguchi-city/assembly/sessions.json")
    assert {session["assembly_id"] for session in sessions} == {
        "jp-local-352039-assembly-2022",
        "jp-local-352039-assembly-2026",
    }
    # The detail page renders the prior term in the same format.
    assert "priorTerms" in ASSEMBLY_DETAIL
    assert "改選前の任期の構成" in ASSEMBLY_DETAIL


def test_prefecture_pages_discovery_and_sitemap():
    yamaguchi_page = src("apps/web/app/municipalities/yamaguchi-prefecture/page.tsx")
    saga_page = src("apps/web/app/municipalities/saga-prefecture/page.tsx")
    assert "やまぐち未来維新プラン" in yamaguchi_page
    assert "佐賀県施策方針2023" in saga_page
    for slug in ("yamaguchi-prefecture", "saga-prefecture"):
        assert f'slug="{slug}"' in (
            yamaguchi_page if slug.startswith("yamaguchi") else saga_page
        )
        assert f'"/municipalities/{slug}"' in SITEMAP
        assert f'lastModifiedByRoute.set("/municipalities/{slug}"' in SITEMAP
        assert f'"{slug}"' in TOHOKU_FINANCE
        assert f'"{slug}"' in PROJECT_REGISTRY
        assert f'"{slug}"' in DISCOVERY
        assert f'"{slug}"' in REVIEW_COMPONENT
    assert 'code: "35", area: "山口県・山口市"' in MUNICIPALITIES
    assert 'code: "41", area: "佐賀県・佐賀市"' in MUNICIPALITIES


def test_projects_connected_in_registry():
    yamaguchi_projects = data("data/reviewed/yamaguchi-prefecture/projects.json")
    saga_projects = data("data/reviewed/saga-prefecture/projects.json")
    assert len(yamaguchi_projects) == 20
    assert len(saga_projects) == 18
    assert "normalizeYamaguchiProjects(yamaguchiPrefProjects)" in PROJECT_REGISTRY
    assert "normalizeSagaProjects(sagaPrefProjects)" in PROJECT_REGISTRY
    assert "yamaguchi_prefecture_project_sources.json" in PROJECT_REGISTRY
    assert "saga_prefecture_project_sources.json" in PROJECT_REGISTRY


def test_export_validator_covers_cluster33():
    assert "def validate_cluster33_export()" in EXPORT_VALIDATOR
    assert "failures.extend(validate_cluster33_export())" in EXPORT_VALIDATOR
    assert "101議会" in EXPORT_VALIDATOR
    for slug in SLUGS:
        assert f'"municipalities/{slug}/index.html"' in EXPORT_VALIDATOR
        assert f'"assemblies/{slug}/index.html"' in EXPORT_VALIDATOR
