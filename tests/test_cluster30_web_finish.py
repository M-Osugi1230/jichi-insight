"""Issues #1284/#1285: cluster-30 (Mie/Shiga) Web-finish contracts."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUGS = ("mie-prefecture", "tsu-city", "shiga-prefecture", "otsu-city")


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
        "mie_prefecture_assembly_sources.json",
        "tsu_city_assembly_sources.json",
        "shiga_prefecture_assembly_sources.json",
        "otsu_city_assembly_sources.json",
    ):
        assert catalog in ASSEMBLY_REGISTRY
    # Otsu City proposals omit the fiscal linkage, and Shiga's
    # projects carry no policy-level rating; both are normalized
    # without inventing values.
    assert "normalizeProposals(otsuCityProposals)" in ASSEMBLY_REGISTRY
    assert "normalizeShigaProjects(shigaPrefProjects)" in PROJECT_REGISTRY


def test_assembly_counts_and_attention_notes_match_stage4_records():
    assert "101議会" in ASSEMBLIES
    assert (
        "三重・滋賀・奈良・和歌山・鳥取・島根・山口・佐賀・長崎・大分・宮崎・鹿児島・沖縄の101議会"
        in ASSEMBLIES
    )
    assert "101議会の一覧に戻る" in ASSEMBLY_DETAIL
    for phrase in (
        "議案255件分を登録し、会派別賛否は議員別からの集計です",
        "令和6年度決算16件は全件認定済みです",
        "その公表範囲で17件分を登録し、賛成した議員の個別の賛否は復元しません",
        "令和7年度決算12件は認定済みです。3月定例会の議案19件は未登録です",
        "議案138件分を登録し、会派別賛否は議員別からの集計です",
        "令和7年度決算6件と剰余金処分1件は認定・可決済みです",
        "議案138件のうち50件分を登録しています",
        "令和7年度決算13件は認定済みです",
    ):
        assert phrase in ASSEMBLY_DETAIL


def test_registered_assembly_data_counts():
    expected = {
        # slug: (proposals, expenses, votes, faction votes, published)
        "mie-prefecture": (255, 56, 255, 1543, 255),
        "tsu-city": (79, 23, 79, 0, 17),
        "shiga-prefecture": (138, 48, 138, 966, 138),
        "otsu-city": (138, 7, 138, 578, 50),
    }
    expected_methods = {
        "mie-prefecture": {"recorded": 255},
        "tsu-city": {"unknown": 78, "recorded": 1},
        "shiga-prefecture": {"standing": 131, "unknown": 7},
        "otsu-city": {"recorded": 32, "voice": 54, "unknown": 52},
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
    mie_page = src("apps/web/app/municipalities/mie-prefecture/page.tsx")
    shiga_page = src("apps/web/app/municipalities/shiga-prefecture/page.tsx")
    assert "強じんな美し国ビジョンみえ" in mie_page
    assert "みえ元気プラン" in mie_page
    assert "滋賀県基本構想「変わる滋賀 続く幸せ」" in shiga_page
    for slug in ("mie-prefecture", "shiga-prefecture"):
        assert f'slug="{slug}"' in (
            mie_page if slug.startswith("mie") else shiga_page
        )
        assert f'"/municipalities/{slug}"' in SITEMAP
        assert f'"/municipalities/{slug}", {slug.replace("-", "_")}' not in SITEMAP
        assert f'lastModifiedByRoute.set("/municipalities/{slug}"' in SITEMAP
        assert f'"{slug}"' in TOHOKU_FINANCE
        assert f'"{slug}"' in PROJECT_REGISTRY
        assert f'"{slug}"' in DISCOVERY
        assert f'"{slug}"' in REVIEW_COMPONENT
    assert 'code: "24", area: "三重県・津市"' in MUNICIPALITIES
    assert 'code: "25", area: "滋賀県・大津市"' in MUNICIPALITIES


def test_export_validator_covers_cluster30():
    assert "def validate_cluster30_export()" in EXPORT_VALIDATOR
    assert "failures.extend(validate_cluster30_export())" in EXPORT_VALIDATOR
    assert "101議会" in EXPORT_VALIDATOR
    for slug in SLUGS:
        assert f'"municipalities/{slug}/index.html"' in EXPORT_VALIDATOR
        assert f'"assemblies/{slug}/index.html"' in EXPORT_VALIDATOR
