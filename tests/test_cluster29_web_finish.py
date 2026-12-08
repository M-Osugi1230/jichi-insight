"""Issues #1265/#1266: cluster-29 (Nagano/Gifu) Web-finish contracts."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUGS = ("nagano-prefecture", "nagano-city", "gifu-prefecture", "gifu-city")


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
        "nagano_prefecture_assembly_sources.json",
        "nagano_city_assembly_sources.json",
        "gifu_prefecture_assembly_sources.json",
        "gifu_city_assembly_sources.json",
    ):
        assert catalog in ASSEMBLY_REGISTRY
    # Nagano prefecture disclosure uses the key/notes shape and Nagano
    # City proposals omit the fiscal linkage; both are normalized.
    assert "normalizeDisclosureProfiles(naganoPrefectureDisclosure)" in (
        ASSEMBLY_REGISTRY
    )
    assert "normalizeProposals(naganoCityProposals)" in ASSEMBLY_REGISTRY


def test_assembly_counts_and_attention_notes_match_stage4_records():
    assert "101議会" in ASSEMBLIES
    assert (
        "長野・岐阜・三重・滋賀・奈良・和歌山・鳥取・島根・山口・佐賀・長崎・大分・宮崎・鹿児島・沖縄の101議会"
        in ASSEMBLIES
    )
    assert "101議会の一覧に戻る" in ASSEMBLY_DETAIL
    for phrase in (
        "議案185件分の議決結果のみ登録し、賛否は復元しません",
        "令和7年度決算認定2件と陳情15件は継続審査中",
        "22件分を登録しています",
        "令和7年度決算2件は認定済みです",
        "議案116件分を登録し、議員別の賛否は公表されていないため復元しません",
        "令和7年度決算等17件は継続審査中",
        "議案83件のうち80件分を登録しています",
        "令和7年度決算5件は認定済みです",
    ):
        assert phrase in ASSEMBLY_DETAIL


def test_registered_assembly_data_counts():
    expected = {
        # slug: (proposals, expenses, votes, faction votes, published)
        "nagano-prefecture": (185, 7, 168, 0, 0),
        "nagano-city": (109, 9, 109, 132, 22),
        "gifu-prefecture": (116, 48, 116, 98, 0),
        "gifu-city": (83, 37, 83, 640, 80),
    }
    expected_methods = {
        "nagano-prefecture": {"unknown": 168},
        "nagano-city": {"voice": 6, "recorded": 99, "other": 4},
        "gifu-prefecture": {
            "standing": 14, "voice_vote": 70, "unanimous": 15, "unknown": 17,
        },
        "gifu-city": {"unknown": 83},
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
    nagano_page = src("apps/web/app/municipalities/nagano-prefecture/page.tsx")
    gifu_page = src("apps/web/app/municipalities/gifu-prefecture/page.tsx")
    assert "しあわせ信州創造プラン3.0" in nagano_page
    assert "「清流の国ぎふ」創生総合戦略" in gifu_page
    for slug in ("nagano-prefecture", "gifu-prefecture"):
        assert f'slug="{slug}"' in (
            nagano_page if slug.startswith("nagano") else gifu_page
        )
        assert f'"/municipalities/{slug}"' in SITEMAP
        assert f'"/municipalities/{slug}", {slug.replace("-", "_")}' not in SITEMAP
        assert f'lastModifiedByRoute.set("/municipalities/{slug}"' in SITEMAP
        assert f'"{slug}"' in TOHOKU_FINANCE
        assert f'"{slug}"' in PROJECT_REGISTRY
        assert f'"{slug}"' in DISCOVERY
        assert f'"{slug}"' in REVIEW_COMPONENT
    assert 'code: "20", area: "長野県・長野市"' in MUNICIPALITIES
    assert 'code: "21", area: "岐阜県・岐阜市"' in MUNICIPALITIES


def test_export_validator_covers_cluster29():
    assert "def validate_cluster29_export()" in EXPORT_VALIDATOR
    assert "failures.extend(validate_cluster29_export())" in EXPORT_VALIDATOR
    assert "101議会" in EXPORT_VALIDATOR
    for slug in SLUGS:
        assert f'"municipalities/{slug}/index.html"' in EXPORT_VALIDATOR
        assert f'"assemblies/{slug}/index.html"' in EXPORT_VALIDATOR
