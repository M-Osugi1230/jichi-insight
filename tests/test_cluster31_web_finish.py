"""Issues #1303/#1304: cluster-31 (Nara/Wakayama) Web-finish contracts."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUGS = ("nara-prefecture", "nara-city", "wakayama-prefecture", "wakayama-city")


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
        "nara_prefecture_assembly_sources.json",
        "nara_city_assembly_sources.json",
        "wakayama_prefecture_assembly_sources.json",
        "wakayama_city_assembly_sources.json",
    ):
        assert catalog in ASSEMBLY_REGISTRY
    # Wakayama Prefecture records expense amounts under grant_yen /
    # expenditure_yen without the access/status fields, Nara
    # Prefecture omits report_status, and Nara's policy collection
    # publishes no field-level rating; all are normalized from the
    # registered disclosure profiles without inventing values.
    assert (
        "normalizeWakayamaPrefectureExpenses(wakayamaPrefectureExpenses)"
        in ASSEMBLY_REGISTRY
    )
    assert (
        "normalizeNaraPrefectureExpenses(naraPrefectureExpenses)"
        in ASSEMBLY_REGISTRY
    )
    assert "normalizeNaraProjects(naraPrefProjects)" in PROJECT_REGISTRY


def test_assembly_counts_and_attention_notes_match_stage4_records():
    assert "101議会" in ASSEMBLIES
    assert (
        "奈良・和歌山・鳥取・島根・山口・佐賀・長崎・大分・宮崎・鹿児島・沖縄の101議会"
        in ASSEMBLIES
    )
    assert "101議会の一覧に戻る" in ASSEMBLY_DETAIL
    for phrase in (
        "議案121件分を登録し、会派別賛否は議員別からの集計です",
        "令和7年度決算2件は認定済みです",
        "議員別賛否は記号が印字された28件分のみ",
        "令和7年度一般会計決算は不認定で、他の決算9件は認定済みです",
        "議案110件分を登録し、議員別の賛否は公表されていないため復元しません",
        "表決方法は会議録と突合済みで起立採決99件・異議なし8件・無記名投票1件です",
        "議員別賛否は88件分、会派別賛否は議員別からの集計です",
        "令和7年度決算17件と条例改正1件は継続審査中です",
    ):
        assert phrase in ASSEMBLY_DETAIL


def test_registered_assembly_data_counts():
    expected = {
        # slug: (proposals, expenses, votes, faction votes, published)
        "nara-prefecture": (121, 44, 121, 935, 121),
        "nara-city": (133, 58, 108, 224, 28),
        "wakayama-prefecture": (110, 50, 108, 883, 0),
        "wakayama-city": (107, 8, 107, 704, 88),
    }
    expected_methods = {
        "nara-prefecture": {"standing": 12, "voice": 109},
        "nara-city": {"recorded": 22, "voice": 86},
        "wakayama-prefecture": {"standing": 99, "voice": 8, "recorded": 1},
        "wakayama-city": {"unknown": 107},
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
    nara_page = src("apps/web/app/municipalities/nara-prefecture/page.tsx")
    wakayama_page = src(
        "apps/web/app/municipalities/wakayama-prefecture/page.tsx"
    )
    assert "奈良県政策集＜令和8年度版＞" in nara_page
    assert "和歌山県総合計画" in wakayama_page
    for slug in ("nara-prefecture", "wakayama-prefecture"):
        assert f'slug="{slug}"' in (
            nara_page if slug.startswith("nara") else wakayama_page
        )
        assert f'"/municipalities/{slug}"' in SITEMAP
        assert f'"/municipalities/{slug}", {slug.replace("-", "_")}' not in SITEMAP
        assert f'lastModifiedByRoute.set("/municipalities/{slug}"' in SITEMAP
        assert f'"{slug}"' in TOHOKU_FINANCE
        assert f'"{slug}"' in PROJECT_REGISTRY
        assert f'"{slug}"' in DISCOVERY
        assert f'"{slug}"' in REVIEW_COMPONENT
    assert 'code: "29", area: "奈良県・奈良市"' in MUNICIPALITIES
    assert 'code: "30", area: "和歌山県・和歌山市"' in MUNICIPALITIES


def test_nara_projects_connected_in_registry():
    projects = data("data/reviewed/nara-prefecture/projects.json")
    assert len(projects) == 18
    assert '"nara-prefecture"' in PROJECT_REGISTRY
    assert "nara_prefecture_project_sources.json" in PROJECT_REGISTRY
    assert "nara_prefecture_priority_project_selection.json" in PROJECT_REGISTRY


def test_export_validator_covers_cluster31():
    assert "def validate_cluster31_export()" in EXPORT_VALIDATOR
    assert "failures.extend(validate_cluster31_export())" in EXPORT_VALIDATOR
    assert "101議会" in EXPORT_VALIDATOR
    for slug in SLUGS:
        assert f'"municipalities/{slug}/index.html"' in EXPORT_VALIDATOR
        assert f'"assemblies/{slug}/index.html"' in EXPORT_VALIDATOR
