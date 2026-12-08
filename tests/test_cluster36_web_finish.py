"""Issue #1376: cluster-36 (Okinawa) Web-finish contracts."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUGS = ("okinawa-prefecture", "naha-city")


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


def test_both_assemblies_registered_with_stage4_catalogs():
    for slug in SLUGS:
        assert f'"{slug}"' in ASSEMBLY_REGISTRY
    for catalog in (
        "okinawa_prefecture_assembly_sources.json",
        "naha_city_assembly_sources.json",
    ):
        assert catalog in ASSEMBLY_REGISTRY
    # Both assemblies' disclosure items carry the full key set
    # (note and source URL included), so no disclosure normalizer
    # is registered for cluster 36.
    assert "normalizeOkinawa" not in ASSEMBLY_REGISTRY
    assert "normalizeNaha" not in ASSEMBLY_REGISTRY


def test_assembly_counts_and_attention_notes_match_stage4_records():
    assert "101議会" in ASSEMBLIES
    assert "宮崎・鹿児島・沖縄の101議会" in ASSEMBLIES
    assert "101議会の一覧に戻る" in ASSEMBLY_DETAIL
    for phrase in (
        "議案182件・表決147件分を登録し、会派別の賛否は議員別からの集計です",
        "簡易採決（異議なし）120件、11月定例会分27件は会議録未公表のため未確定（unknown）です",
        "令和7年度決算24件は認定済みです",
        "政務活動費は会派分と議員分の両単位で54件分を登録しています",
        "那覇市議会は議案156件・表決120件分を登録しています",
        "議員別の賛否は市が公表した賛否が分かれた10件分のみで、議員40人全員分を登録しています",
        "令和7年度決算10件は認定済みです",
    ):
        assert phrase in ASSEMBLY_DETAIL


def test_registered_assembly_data_counts():
    expected = {
        # slug: (proposals, expenses, votes, faction votes, published)
        "okinawa-prefecture": (182, 54, 147, 909, 147),
        "naha-city": (156, 45, 120, 90, 10),
    }
    expected_methods = {
        "okinawa-prefecture": {"voice": 120, "unknown": 27},
        "naha-city": {"unanimous": 110, "unknown": 10},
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


def test_prefecture_page_discovery_and_sitemap():
    okinawa_page = src("apps/web/app/municipalities/okinawa-prefecture/page.tsx")
    assert "沖縄県" in okinawa_page
    assert "新・沖縄21世紀ビジョン基本計画（沖縄振興計画）" in okinawa_page
    assert 'slug="okinawa-prefecture"' in okinawa_page
    assert '"/municipalities/okinawa-prefecture"' in SITEMAP
    assert (
        'lastModifiedByRoute.set("/municipalities/okinawa-prefecture"'
        in SITEMAP
    )
    assert '"okinawa-prefecture"' in TOHOKU_FINANCE
    assert '"okinawa-prefecture"' in PROJECT_REGISTRY
    assert '"okinawa-prefecture"' in DISCOVERY
    assert '"okinawa-prefecture"' in REVIEW_COMPONENT
    assert 'code: "47", area: "沖縄県・那覇市"' in MUNICIPALITIES


def test_projects_and_finance_records():
    projects = data("data/reviewed/okinawa-prefecture/projects.json")
    assert len(projects) == 36
    assert all(item["review_status"] == "reviewed" for item in projects)
    kpis = [
        kpi for item in projects for kpi in item.get("kpis", [])
    ]
    assert len(kpis) == 375
    fiscal = data("data/reviewed/okinawa-prefecture/fiscal_records.json")
    revenue = [
        item for item in fiscal if item["metric"] == "total_revenue"
    ]
    assert len(revenue) == 1
    assert revenue[0]["amount_yen"] == 946_780_000_000


def test_promise_display_counts_match_stage3_records():
    # Okinawa displays 16 Reviewed promises (governor 3, mayor 13),
    # both taken from the official election bulletins.
    promises = data("data/entities/executives/promises.json")
    expected = {
        "jp-local-470007-executive-2026-09-30": 3,
        "jp-local-472018-executive-2026-11-16": 13,
    }
    for term_id, count in expected.items():
        reviewed = [
            item for item in promises
            if item["executive_term_id"] == term_id
            and item["review_status"] in ("reviewed", "verified")
        ]
        assert len(reviewed) == count


def test_export_validator_covers_cluster36():
    assert "def validate_cluster36_export()" in EXPORT_VALIDATOR
    assert "failures.extend(validate_cluster36_export())" in EXPORT_VALIDATOR
    assert "101議会" in EXPORT_VALIDATOR
    for slug in SLUGS:
        assert f'"municipalities/{slug}/index.html"' in EXPORT_VALIDATOR
        assert f'"assemblies/{slug}/index.html"' in EXPORT_VALIDATOR
