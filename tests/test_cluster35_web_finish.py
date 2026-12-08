"""Issues #1361/#1362: cluster-35 (Miyazaki/Kagoshima) Web-finish contracts."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUGS = (
    "miyazaki-prefecture", "miyazaki-city",
    "kagoshima-prefecture", "kagoshima-city",
)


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
        "miyazaki_prefecture_assembly_sources.json",
        "miyazaki_city_assembly_sources.json",
        "kagoshima_prefecture_assembly_sources.json",
        "kagoshima_city_assembly_sources.json",
    ):
        assert catalog in ASSEMBLY_REGISTRY
    # Kagoshima Prefecture's disclosure items omit the per-item note
    # and source URL: the registry keeps the absence explicit (empty
    # note, null URL) instead of inventing notes.
    assert (
        "normalizeKagoshimaPrefectureDisclosure(kagoshimaPrefectureDisclosure)"
        in ASSEMBLY_REGISTRY
    )


def test_assembly_counts_and_attention_notes_match_stage4_records():
    assert "101議会" in ASSEMBLIES
    assert "宮崎・鹿児島・沖縄の101議会" in ASSEMBLIES
    assert "101議会の一覧に戻る" in ASSEMBLY_DETAIL
    for phrase in (
        "議案113件・表決113件分を登録し、議員別の賛否は公表されていないため復元しません",
        "表決方法は会議録と突合済みで、起立採決8件・簡易採決105件です",
        "令和7年度決算5件は認定済みです",
        "議案202件・表決170件分を登録しています",
        "会派別の賛否は市議会だよりで公表された賛否が分かれた40件分のみ",
        "令和7年度決算16件は認定済みです",
        "議案101件・表決98件分を登録し、議員別の賛否は公表されていないため復元しません",
        "令和7年度決算3件は継続審査中です",
        "議案95件・表決95件分を登録し、議員別の賛否は公表されていないため復元しません",
        "令和7年度決算15件は認定済みです",
    ):
        assert phrase in ASSEMBLY_DETAIL


def test_registered_assembly_data_counts():
    expected = {
        # slug: (proposals, expenses, votes, faction votes, published)
        "miyazaki-prefecture": (113, 46, 113, 791, 0),
        "miyazaki-city": (202, 12, 170, 540, 0),
        "kagoshima-prefecture": (101, 10, 98, 923, 0),
        "kagoshima-city": (95, 10, 95, 1172, 0),
    }
    expected_methods = {
        "miyazaki-prefecture": {"voice": 105, "standing": 8},
        "miyazaki-city": {"unknown": 170},
        "kagoshima-prefecture": {"unknown": 98},
        "kagoshima-city": {"unknown": 95},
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
    miyazaki_page = src("apps/web/app/municipalities/miyazaki-prefecture/page.tsx")
    kagoshima_page = src(
        "apps/web/app/municipalities/kagoshima-prefecture/page.tsx"
    )
    assert "宮崎県総合計画2023" in miyazaki_page
    assert "かごしま未来創造ビジョン" in kagoshima_page
    for slug in ("miyazaki-prefecture", "kagoshima-prefecture"):
        assert f'slug="{slug}"' in (
            miyazaki_page if slug.startswith("miyazaki") else kagoshima_page
        )
        assert f'"/municipalities/{slug}"' in SITEMAP
        assert f'lastModifiedByRoute.set("/municipalities/{slug}"' in SITEMAP
        assert f'"{slug}"' in TOHOKU_FINANCE
        assert f'"{slug}"' in PROJECT_REGISTRY
        assert f'"{slug}"' in DISCOVERY
        assert f'"{slug}"' in REVIEW_COMPONENT
    assert 'code: "45", area: "宮崎県・宮崎市"' in MUNICIPALITIES
    assert 'code: "46", area: "鹿児島県・鹿児島市"' in MUNICIPALITIES


def test_projects_connected_in_registry():
    miyazaki_projects = data("data/reviewed/miyazaki-prefecture/projects.json")
    kagoshima_projects = data(
        "data/reviewed/kagoshima-prefecture/projects.json"
    )
    assert len(miyazaki_projects) == 5
    assert len(kagoshima_projects) == 15
    assert "miyazaki_prefecture_project_sources.json" in PROJECT_REGISTRY
    assert "kagoshima_prefecture_project_sources.json" in PROJECT_REGISTRY


def test_promise_display_counts_match_stage3_records():
    # Miyazaki's stage 3 found no stable primary source for either
    # election bulletin, so both terms correctly display no promises.
    # Kagoshima displays 25 Reviewed promises (governor 11, mayor 14).
    promises = data("data/entities/executives/promises.json")
    expected = {
        "jp-local-450006-executive-2023-01-21": 0,
        "jp-local-452017-executive-2026-02-06": 0,
        "jp-local-460001-executive-2024-07-28": 11,
        "jp-local-462012-executive-2024-12-23": 14,
    }
    for term_id, count in expected.items():
        reviewed = [
            item for item in promises
            if item["executive_term_id"] == term_id
            and item["review_status"] in ("reviewed", "verified")
        ]
        assert len(reviewed) == count


def test_export_validator_covers_cluster35():
    assert "def validate_cluster35_export()" in EXPORT_VALIDATOR
    assert "failures.extend(validate_cluster35_export())" in EXPORT_VALIDATOR
    assert "101議会" in EXPORT_VALIDATOR
    for slug in SLUGS:
        assert f'"municipalities/{slug}/index.html"' in EXPORT_VALIDATOR
        assert f'"assemblies/{slug}/index.html"' in EXPORT_VALIDATOR
