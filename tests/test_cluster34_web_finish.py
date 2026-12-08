"""Issues #1346/#1347: cluster-34 (Nagasaki/Oita) Web-finish contracts."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUGS = ("nagasaki-prefecture", "nagasaki-city", "oita-prefecture", "oita-city")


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
        "nagasaki_prefecture_assembly_sources.json",
        "nagasaki_city_assembly_sources.json",
        "oita_prefecture_assembly_sources.json",
        "oita_city_assembly_sources.json",
    ):
        assert catalog in ASSEMBLY_REGISTRY
    # Nagasaki Prefecture's expense records omit the breakdown: the
    # published summary table prints member and faction totals only,
    # so the breakdown is filled empty instead of inventing
    # categories.
    assert (
        "normalizeNagasakiPrefectureExpenses(nagasakiPrefectureExpenses)"
        in ASSEMBLY_REGISTRY
    )


def test_assembly_counts_and_attention_notes_match_stage4_records():
    assert "101議会" in ASSEMBLIES
    assert "鳥取・島根・山口・佐賀・長崎・大分・宮崎・鹿児島・沖縄の101議会" in ASSEMBLIES
    assert "101議会の一覧に戻る" in ASSEMBLY_DETAIL
    for phrase in (
        "議案102件・表決99件分を登録し、会派別賛否は議員別からの集計です",
        "表決方法は会議録と突合済みで、電子表決16件・簡易表決82件・起立採決1件です",
        "令和7年度決算3件は継続審査中です",
        "議案75件・表決73件分を登録し、会派別賛否は議員別からの集計です",
        "令和7年度の水道・下水道事業会計決算2件は2026年12月7日に認定済みです",
        "議案102件・表決90件分を登録し、会派別賛否は議員別からの集計です",
        "表決方法は会議録と突合済みで、起立採決23件・全会一致67件です",
        "令和7年度決算13件は継続審査中です",
        "賛否が分かれた20件分のみ公表されています",
        "表決方法は会議録と突合済みで起立採決20件・発声採決72件です",
        "令和7年度決算3件は認定済みです",
        "政務活動費は議会全体の集計のみ公表されているため、会派別の金額は登録していません",
    ):
        assert phrase in ASSEMBLY_DETAIL


def test_registered_assembly_data_counts():
    expected = {
        # slug: (proposals, expenses, votes, faction votes, published)
        "nagasaki-prefecture": (102, 56, 99, 693, 99),
        "nagasaki-city": (75, 39, 73, 511, 73),
        "oita-prefecture": (102, 7, 90, 630, 90),
        "oita-city": (94, 0, 92, 160, 20),
    }
    expected_methods = {
        "nagasaki-prefecture": {"recorded": 16, "voice": 82, "standing": 1},
        "nagasaki-city": {"unknown": 73},
        "oita-prefecture": {"standing": 23, "unanimous": 67},
        "oita-city": {"standing": 20, "voice": 72},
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
    nagasaki_page = src("apps/web/app/municipalities/nagasaki-prefecture/page.tsx")
    oita_page = src("apps/web/app/municipalities/oita-prefecture/page.tsx")
    assert "みんなの未来図2030" in nagasaki_page
    assert "安心・元気・未来創造ビジョン2024" in oita_page
    for slug in ("nagasaki-prefecture", "oita-prefecture"):
        assert f'slug="{slug}"' in (
            nagasaki_page if slug.startswith("nagasaki") else oita_page
        )
        assert f'"/municipalities/{slug}"' in SITEMAP
        assert f'lastModifiedByRoute.set("/municipalities/{slug}"' in SITEMAP
        assert f'"{slug}"' in TOHOKU_FINANCE
        assert f'"{slug}"' in PROJECT_REGISTRY
        assert f'"{slug}"' in DISCOVERY
        assert f'"{slug}"' in REVIEW_COMPONENT
    assert 'code: "42", area: "長崎県・長崎市"' in MUNICIPALITIES
    assert 'code: "44", area: "大分県・大分市"' in MUNICIPALITIES


def test_projects_connected_in_registry():
    nagasaki_projects = data("data/reviewed/nagasaki-prefecture/projects.json")
    oita_projects = data("data/reviewed/oita-prefecture/projects.json")
    assert len(nagasaki_projects) == 45
    assert len(oita_projects) == 19
    assert "normalizeNagasakiProjects(nagasakiPrefProjects)" in PROJECT_REGISTRY
    assert "nagasaki_prefecture_project_sources.json" in PROJECT_REGISTRY
    assert "oita_prefecture_project_sources.json" in PROJECT_REGISTRY


def test_export_validator_covers_cluster34():
    assert "def validate_cluster34_export()" in EXPORT_VALIDATOR
    assert "failures.extend(validate_cluster34_export())" in EXPORT_VALIDATOR
    assert "101議会" in EXPORT_VALIDATOR
    for slug in SLUGS:
        assert f'"municipalities/{slug}/index.html"' in EXPORT_VALIDATOR
        assert f'"assemblies/{slug}/index.html"' in EXPORT_VALIDATOR
