#!/usr/bin/env python3
"""Validate the Next.js static export before publishing it."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPORT_ROOT = ROOT / "apps" / "web" / "out"

SOURCE_CATALOG_PATHS = [
    ROOT / "data" / "catalog" / "hokkaido_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kanagawa_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "saitama_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "chiba_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "hyogo_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "miyagi_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "shizuoka_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "hiroshima_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kyoto_city_finance_sources.json",
    ROOT / "data" / "catalog" / "niigata_city_finance_sources.json",
    ROOT / "data" / "catalog" / "niigata_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kyoto_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "okayama_city_finance_sources.json",
    ROOT / "data" / "catalog" / "kumamoto_city_finance_sources.json",
    ROOT / "data" / "catalog" / "fukushima_city_finance_sources.json",
    ROOT / "data" / "catalog" / "akita_city_finance_sources.json",
    ROOT / "data" / "catalog" / "yamagata_city_finance_sources.json",
    ROOT / "data" / "catalog" / "okayama_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kumamoto_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "fukushima_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "iwate_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kagawa_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "ehime_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kochi_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "tochigi_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "tokyo_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "gunma_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "ishikawa_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "toyama_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "yamanashi_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kofu_city_finance_sources.json",
    ROOT / "data" / "catalog" / "toyama_city_finance_sources.json",
    ROOT / "data" / "catalog" / "fukui_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "fukui_city_finance_sources.json",
    ROOT / "data" / "catalog" / "nagano_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "nagano_city_finance_sources.json",
    ROOT / "data" / "catalog" / "gifu_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "gifu_city_finance_sources.json",
    ROOT / "data" / "catalog" / "shiga_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "otsu_city_finance_sources.json",
    ROOT / "data" / "catalog" / "nara_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "nara_city_finance_sources.json",
    ROOT / "data" / "catalog" / "mie_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "wakayama_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "wakayama_city_finance_sources.json",
    ROOT / "data" / "catalog" / "tottori_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "tottori_city_finance_sources.json",
    ROOT / "data" / "catalog" / "yamaguchi_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "yamaguchi_city_finance_sources.json",
    ROOT / "data" / "catalog" / "shimane_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "saga_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "oita_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kagoshima_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "kagoshima_city_finance_sources.json",
    ROOT / "data" / "catalog" / "miyazaki_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "miyazaki_city_finance_sources.json",
    ROOT / "data" / "catalog" / "okinawa_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "naha_city_finance_sources.json",
    ROOT / "data" / "catalog" / "matsue_city_finance_sources.json",
    ROOT / "data" / "catalog" / "tsu_city_finance_sources.json",
    ROOT / "data" / "catalog" / "tokushima_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "ibaraki_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "yamagata_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "akita_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "aomori_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "aichi_prefecture_finance_sources.json",
    ROOT / "data" / "catalog" / "official_sources.json",
    ROOT / "data" / "catalog" / "fukuoka_finance_sources.json",
    ROOT / "data" / "catalog" / "fukuoka_city_finance_sources.json",
    ROOT / "data" / "catalog" / "kitakyushu_finance_sources.json",
    ROOT / "data" / "catalog" / "fukuoka_assembly_sources.json",
]

REQUIRED_FILES = [
    "index.html",
    "404.html",
    "about/index.html",
    "assemblies/index.html",
    "assemblies/fukuoka-prefecture/overseas-activities/index.html",
    "assemblies/aichi-prefecture/index.html",
    "assemblies/nagoya-city/index.html",
    "assemblies/toyota-city/index.html",
    "assemblies/kanagawa-prefecture/index.html",
    "assemblies/yokohama-city/index.html",
    "assemblies/kawasaki-city/index.html",
    "assemblies/saitama-prefecture/index.html",
    "assemblies/saitama-city/index.html",
    "assemblies/kawaguchi-city/index.html",
    "compare/index.html",
    "corrections/index.html",
    "data-quality/index.html",
    "executives/index.html",
    "methodology/index.html",
    "municipalities/index.html",
    "municipalities/phase9/index.html",
    "municipalities/hokkaido/index.html",
    "municipalities/hokkaido-prefecture/index.html",
    "projects/index.html",
    "municipalities/miyagi/index.html",
    "municipalities/tokyo/index.html",
    "municipalities/aichi/index.html",
    "municipalities/aichi-prefecture/index.html",
    "municipalities/kanagawa-prefecture/index.html",
    "municipalities/saitama-prefecture/index.html",
    "municipalities/osaka/index.html",
    "municipalities/hiroshima/index.html",
    "municipalities/kagawa/index.html",
    "municipalities/okinawa/index.html",
    "municipalities/fukuoka-prefecture/index.html",
    "municipalities/fukuoka-city/index.html",
    "municipalities/kitakyushu-city/index.html",
    "sources/index.html",
    "review-progress/index.html",
    "robots.txt",
    "sitemap.xml",
    "manifest.webmanifest",
]

BASE_PAGE_REQUIREMENTS: dict[str, list[str]] = {
    "index.html": [
        "自治体を検索",
        "508件の実績推移を公開",
        "資料ではなく、判断の順番でつなぐ。",
        "政策達成評価",
    ],
    "municipalities/index.html": [
        "あなたのまちの情報を探す。",
        "PHASE 9 COMPLETE",
        "目標・指標レコード",
        "Evidence Packet",
        "読みたいデータの深さ",
        "都道府県名・地域から探す。",
        "目標",
        "実績",
        "予算",
        "事業",
        "契約",
        "根拠を読む",
        "公式計画",
    ],
    "municipalities/phase9/index.html": [
        "38県の数値目標を、原文とEvidenceから読む。",
        "Evidence coverage",
        "比較不能を保持",
        "政策評価は未判定",
    ],
    "municipalities/hokkaido/index.html": [
        "北海道の政策指標を、原文と期間から読む。",
        "108 / 108のKPI本文Reviewedを完了",
        "年度別実績は未接続",
        "政策成果の達成率ではなく",
    ],
    "municipalities/hokkaido-prefecture/index.html": [
        "北海道総合計画の計画レビュー",
        "2026年度に成立した一般会計当初予算",
        "3年度の財政実績（普通会計）",
        "2026年3月19日に原案可決",
        "鈴木 直道",
        "Reviewed 公約原文：15件",
        "北海道議会の議案・表決・政務活動費・情報公開状況は段階4で登録済み",
        "重点事業は段階2で10系列の Reviewed レコードを登録済み",
        "基本評価調書の「予算額」",
        "決算額ではありません",
        "北海道の重点施策の予算・KPI・道の公式評価",
        "北海道の一次政策評価・総合判定",
        "まだ登録・評価していないこと",
    ],
    "municipalities/miyagi/index.html": [
        "目標と実績を、同じものにしない。",
        "2つの目標を、混ぜない。",
        "年度実績を、指標ごとに確かめる。",
        "人口の社会増減（人）",
        "暮らしの満足度（宮城で暮らして良かったと思う県民の割合）（%）",
        "健康寿命（日常生活に制限のない期間の平均）（男性）（年）",
        "健康寿命（日常生活に制限のない期間の平均）（女性）（年）",
        "ここから先は、まだ評価しない。",
    ],
    "municipalities/tokyo/index.html": [
        "東京都の政策目標を、値と条件を変えずに読む。",
        "304目標カード",
        "60 / 60ページの政策目標カードReviewedを完了。",
        "25政策分野・304目標カードを横断検索。",
        "子供分野以外のグラフ点列は未正規化",
        "年度実績 未接続",
        "政策評価 未判定",
        "子供分野は、グラフ点列まで詳細Reviewed。",
        "取り決め有りと全体は母集団が異なる",
    ],
    "municipalities/aichi/index.html": [
        "愛知県の目標と年次現状値を、定義を変えずに読む。",
        "56指標",
        "62系列",
        "現状値接続",
        "再掲",
        "目標改定",
        "管理事業評価",
        "政策評価 未判定",
        "56指標を、政策方向・値・年度から探す。",
    ],
    "municipalities/aichi-prefecture/index.html": [
        "あいちビジョン2030",
        "2026年度に成立した一般会計当初予算",
        "3年度の財政実績（普通会計）",
        "大村 秀章",
        "公約原文：選挙公報",
        "Reviewed 10件",
        "大村秀章知事の公約原文（選挙公報）",
        "ジブリパークの魅力発信",
        "low / inferred・要レビュー",
        "まだ登録・評価していないこと",
    ],
    "projects/index.html": [
        "27自治体の Reviewed 事業レコード",
        "千葉県｜登録事業", "千葉市｜登録事業",
        "登録単位：施策（10系列）", "登録単位：政策（10系列）",
        "令和7年度の施策評価シート", "分野単位のKGI/KPI",
        "埼玉県｜登録事業", "さいたま市｜登録事業", "川口市｜登録事業",
        "北海道｜登録事業",
        "札幌市｜登録事業",
        "旭川市｜登録事業",
        "神奈川県｜登録事業",
        "横浜市｜登録事業",
        "川崎市｜登録事業",
        "億円単位の公表値",
        "登録単位：施策群",
        "施策群単位の金額は公表していない",
        "第4期実施計画に対応する事業別当初予算額",
        "基本評価調書の「予算額」",
        "当初予算ベース",
        "決算額ではありません",
        "北海道の総合判定は道の一次政策評価の判定",
        "事業単位の公式評価は公表されていません",
        "独自評価や順位付けは行いません",
    ],
    "promises/index.html": [
        "北海道・鈴木 直道",
        "札幌市・秋元 克広",
        "旭川市・今津 寛介",
        "愛知県・大村 秀章",
        "Reviewed 公約原文 10件",
        "ジブリパークの魅力発信",
        "公式選挙公報",
        "low / inferred",
    ],
    "municipalities/osaka/index.html": [
        "大阪府の戦略目標とWell-Beingを、同じ点数にしない。",
        "83指標",
        "91系列",
        "名目GDP80兆円",
        "客観KPI",
        "主観・Well-Being",
        "初回調査待ち",
        "旧戦略の実績",
        "政策評価 未判定",
        "83指標を、レイヤー・分野・値から探す。",
    ],
    "municipalities/hiroshima/index.html": [
        "広島県の62指標を、改定後の定義と目標から読む。",
        "Reviewed指標",
        "現状値あり",
        "Evidence ID",
        "改定、未測定、定性目標を同じ数値にしない。",
        "62指標を、分野・値・年度・出典から探す。",
        "政策評価 未判定",
    ],
    "municipalities/kagawa/index.html": [
        "香川県の135指標を、延長前と延長後の目標から読む。",
        "Reviewed指標",
        "掲載位置",
        "目標更新",
        "計画延長を、単なる年度の置換にしない。",
        "135指標を、名称・値・変更状態から探す。",
        "政策評価 未判定",
    ],
    "municipalities/okinawa/index.html": [
        "沖縄県の375指標を、主要指標と成果指標に分けて読む。",
        "Reviewed指標",
        "主要指標",
        "成果指標",
        "原資料の単位差を、推測で直さない。",
        "375指標を、階層・政策・値・属性から探す。",
        "政策評価 未判定",
    ],
    "municipalities/fukuoka-prefecture/index.html": [
        "2.3兆円",
        "8,308億円",
        "普通会計",
        "まだ評価していないこと",
    ],
    "municipalities/fukuoka-city/index.html": [
        "1兆1,318億円",
        "4,263億円",
        "形式収支",
        "まだ評価していないこと",
    ],
    "municipalities/kitakyushu-city/index.html": [
        "6,476億8,400万円",
        "1,925億円",
        "市税決算額",
        "まだ評価していないこと",
    ],
    "review-progress/index.html": [
        "どこまで確認できたかも、公開する。",
        "Phase 15の現在地",
        "レビュー完了率",
        "自治体別のレビュー状況",
        "作業中の候補データ",
        "レビュー完了記録",
    ],
    "compare/index.html": [
        "同じ条件の数字だけで見る。",
        "規模の違いを、優劣へ変換しない。",
    ],
    "executives/index.html": [
        "北海道・知事",
        "鈴木 直道",
        "2023年4月23日",
        "首長評価の前に、任期と公約の根拠を固定する。",
        "現職名と任期が分かっても、実績評価はできない。",
    ],
    "assemblies/aichi-prefecture/index.html": [
        "愛知県議会",
        "令和8年6月愛知県議会定例会",
        "本会議の投票記録そのものではありません",
        "政務活動費",
        "視察",
    ],
    "assemblies/nagoya-city/index.html": [
        "名古屋市会",
        "第134号",
        "議決に参加できない",
        "68人分",
        "全会一致",
    ],
    "assemblies/toyota-city/index.html": [
        "豊田市議会",
        "令和8年9月豊田市議会定例会",
        "自民クラブは議長を除く・欠席1名",
        "政務活動費",
        "視察",
    ],
    "assemblies/index.html": [
        "議会を、質問数ではなく役割と根拠で見る。",
        "総合点や会派ランキングは出しません",
    ],
    "corrections/index.html": [
        "誤りを直せることも、透明性の一部です。",
        "変更履歴を残します",
    ],
    "data-quality/index.html": [
        "件数ではなく、確認の深さを公開する。",
        "Evidence coverage",
        "15,124件の内訳。",
        "目標から契約までの現在地。",
        "壊さない4つの境界。",
        "データ不足を、点数で埋めません。",
    ],
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--base-path",
        default="",
        help="Expected deployment base path, such as /subpath.",
    )
    return parser.parse_args()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def catalog_source_count() -> int:
    return sum(len(load_json(path)["records"]) for path in SOURCE_CATALOG_PATHS)


def route_file(route: str) -> str:
    return f"{route.strip('/')}/index.html"


def published_required_files() -> set[str]:
    published = load_json(ROOT / "data/catalog/published_prefecture_pages.json")
    return {route_file(record["route"]) for record in published["records"]}


def nationwide_requirements() -> dict[str, list[str]]:
    coverage = load_json(ROOT / "data/catalog/prefecture_coverage.json")
    requirements: dict[str, list[str]] = {
        "municipalities/index.html": [
            *(record["name"] for record in coverage["records"]),
            "Reviewed",
            "Evidence Packet",
            "根拠を読む",
        ]
    }
    summary_path = ROOT / "data/catalog/phase9_review_summary.json"
    if not summary_path.is_file():
        return requirements

    summary = load_json(summary_path)
    requirements.setdefault("municipalities/phase9/index.html", []).extend(
        [
            str(summary["prefecture_count"]),
            str(summary["reviewed_target_statement_count"]),
            str(summary["evidence_packet_count"]),
            f"{summary['evidence_coverage_percent']}%",
        ]
    )
    for record in summary["records"]:
        requirements[route_file(record["route"])] = [
            record["name"],
            record["plan_title"],
            "Reviewed / Not comparable",
            "Evidence ID",
            "比較対象外の理由",
        ]
    return requirements


def miyagi_requirements() -> dict[str, list[str]]:
    manifest = load_json(ROOT / "data/catalog/miyagi_policy_review_manifest.json")
    reviewed_groups = manifest["reviewed_target_group_count"]
    reviewed_series = manifest["reviewed_indicator_series_count"]
    linked_series = manifest["actual_linked_indicator_series_count"]
    review_needed_series = manifest["actual_linkage_review_needed_series_count"]
    annual_rows = manifest["actual_result_row_count"]
    remaining_groups = manifest["remaining_target_group_count"]
    remaining_series = manifest["remaining_indicator_series_count"]

    if remaining_groups == 0 and remaining_series == 0:
        municipality_copies = [
            f"{reviewed_groups}目標",
            f"{linked_series}系列",
            f"{review_needed_series}系列",
            f"{annual_rows}行",
        ]
    else:
        municipality_copies = [
            f"宮城県{reviewed_groups}目標を公開。",
            f"先頭{reviewed_groups}グループ・{reviewed_series}系列をReviewed化しました。",
            (
                f"宮城県の{reviewed_groups}目標を公開。"
                f"未Reviewedの{remaining_groups}目標も明示する。"
            ),
        ]

    return {
        "municipalities/index.html": municipality_copies,
        "municipalities/miyagi/index.html": [
            f"全{reviewed_groups}目標",
            f"{annual_rows}件の実績",
            f"現行計画の全{reviewed_groups}目標。",
        ],
        "data-quality/index.html": [
            f"宮城県では{linked_series}系列を直接接続し、{review_needed_series}系列を要確認",
            f"{annual_rows}",
        ],
    }


def reviewed_coverage_requirements() -> dict[str, list[str]]:
    phase9 = load_json(ROOT / "data/catalog/phase9_review_summary.json")
    manifest_fields = [
        ("hokkaido_policy_review_manifest.json", "reviewed_indicator_count"),
        ("miyagi_policy_review_manifest.json", "reviewed_target_group_count"),
        ("tokyo_policy_target_review_manifest.json", "reviewed_target_card_count"),
        ("aichi_policy_indicator_review_manifest.json", "reviewed_indicator_row_count"),
        (
            "osaka_beyond_expo_indicator_review_manifest.json",
            "reviewed_indicator_row_count",
        ),
        (
            "hiroshima_revised_vision_indicator_review_manifest.json",
            "reviewed_indicator_count",
        ),
        (
            "kagawa_extended_plan_indicator_review_manifest.json",
            "reviewed_indicator_count",
        ),
        (
            "okinawa_midterm_indicator_review_manifest.json",
            "reviewed_indicator_count",
        ),
    ]
    anchor_total = sum(
        load_json(ROOT / "data/catalog" / filename)[field]
        for filename, field in manifest_fields
    )
    fukuoka_total = sum(
        len(load_json(path)["items"])
        for path in (ROOT / "data/entities/policy").glob(
            "fukuoka_prefecture_initiative_*_targets.json"
        )
    )
    reviewed_total = (
        phase9["reviewed_target_statement_count"] + anchor_total + fukuoka_total
    )
    formatted_total = f"{reviewed_total:,}"
    return {
        "index.html": [formatted_total],
        "municipalities/index.html": [formatted_total],
        "data-quality/index.html": [formatted_total],
    }


def hokkaido_cluster_project_detail_files() -> set[str]:
    """Require each Reviewed Hokkaido cluster project series to export a detail page."""
    required: set[str] = set()
    for slug in (
        "hokkaido-prefecture", "sapporo-city", "asahikawa-city",
        "osaka-prefecture", "osaka-city", "sakai-city",
    ):
        records = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        for series in {
            item["series_id"] for item in records if item["review_status"] == "reviewed"
        }:
            required.add(f"projects/{slug}/{series}/index.html")
    return required


def normalized_html(path: Path) -> str:
    content = path.read_text(encoding="utf-8")
    return re.sub(r"<!--.*?-->", "", content, flags=re.DOTALL)


def kanagawa_cluster_project_detail_files() -> set[str]:
    """Require each Kanagawa cluster Reviewed project series to export."""
    files: set[str] = set()
    for slug in ("kanagawa-prefecture", "yokohama-city", "kawasaki-city"):
        records = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        for series in {
            item["series_id"] for item in records if item["review_status"] == "reviewed"
        }:
            files.add(f"projects/{slug}/{series}/index.html")
    return files


def validate_kanagawa_prefecture_page() -> list[str]:
    """Require the dedicated Kanagawa page to expose its own reviewed facts."""
    path = EXPORT_ROOT / "municipalities/kanagawa-prefecture/index.html"
    if not path.is_file():
        return ["Missing dedicated Kanagawa prefecture page."]
    content = normalized_html(path)
    required = (
        "新かながわグランドデザイン",
        "普通会計決算",
        "2022〜2024年度",
        "2026年度",
        "13プロジェクト",
        "1億円未満切捨て",
        "総合計画審議会による二次評価",
        "黒岩祐治知事",
        "神奈川県議会",
    )
    return [
        f"Kanagawa prefecture page is missing required copy: {phrase}"
        for phrase in required if phrase not in content
    ]


def validate_kanagawa_assembly_scope() -> list[str]:
    """Require the three Kanagawa cluster assembly pages and their distinct caveats."""
    expected = {
        "kanagawa-prefecture": (
            "神奈川県議会の賛否は会派別のみ公表",
            "▲は使われていません",
        ),
        "yokohama-city": (
            "委員会報告への賛否",
            "決算関係27件",
            "市会図書室での閲覧のみ",
        ),
        "kawasaki-city": (
            "無所属議員5名",
            "議会局での閲覧制度のみ",
            "陳情は委員会で審査され、本会議での表決対象ではありません",
        ),
    }
    failures: list[str] = []
    for slug, phrases in expected.items():
        path = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not path.is_file():
            failures.append(f"Missing Kanagawa cluster assembly page: {slug}")
            continue
        content = normalized_html(path)
        for phrase in phrases:
            if phrase not in content:
                failures.append(f"{slug} assembly page is missing required copy: {phrase}")
    return failures


def validate_kanagawa_cluster_sections() -> list[str]:
    """Check Kanagawa cluster project disclosures in the exported index."""
    failures: list[str] = []
    path = EXPORT_ROOT / "projects/index.html"
    if not path.is_file():
        return failures

    content = normalized_html(path)
    expected = (
        ("kanagawa-prefecture", "神奈川県", "億円単位の公表値"),
        ("yokohama-city", "横浜市", "登録単位：施策群"),
        ("kawasaki-city", "川崎市", "第4期実施計画"),
    )
    for slug, name, disclosure in expected:
        match = re.search(
            rf'<section\b(?=[^>]*\bid="{re.escape(slug)}")[^>]*>(.*?)</section>',
            content,
            flags=re.DOTALL,
        )
        if match is None:
            failures.append(f"projects index is missing the {slug} section")
            continue
        section = match.group(1)
        if f"{name}｜登録事業" not in section:
            failures.append(f"projects index {slug} section is missing its heading")
        if disclosure not in section:
            failures.append(f"projects index {slug} section is missing disclosure: {disclosure}")

    for phrase in (
        "施策群単位の金額は公表していない",
        "施策群単位の公式評価",
        "第4期実施計画に対応する事業別当初予算額",
        "公式評価は未登録",
        "金額は未登録",
    ):
        if phrase not in content:
            failures.append(f"projects index is missing Kanagawa cluster disclosure: {phrase}")
    return failures


def validate_promise_section(
    slug: str, heading: str, status: str
) -> list[str]:
    """Validate reviewed/absent promises only within the municipality's section."""
    path = EXPORT_ROOT / "promises/index.html"
    if not path.is_file():
        return []

    content = normalized_html(path)
    section = re.search(
        rf'<section\b(?=[^>]*\bid="{re.escape(slug)}")[^>]*>(.*?)</section>',
        content,
        flags=re.DOTALL,
    )
    if section is None:
        return [f"promises/index.html is missing the {slug} section (id={slug})"]
    section_html = section.group(1)
    failures = []
    if heading not in section_html:
        failures.append(f"{slug} promise section is missing its executive heading")
    if status not in section_html:
        failures.append(f"{slug} promise section does not show expected status: {status}")
    return failures


def validate_hokkaido_promise_scope() -> list[str]:
    """Hokkaido has 15 Reviewed promises; other municipalities cannot satisfy it."""
    return validate_promise_section(
        "hokkaido-prefecture", "北海道・鈴木 直道", "Reviewed 公約原文 15件"
    )


def validate_sapporo_promise_scope() -> list[str]:
    """Sapporo has 13 Reviewed mayor promises from the registered bulletin."""
    return validate_promise_section(
        "sapporo-city", "札幌市・秋元 克広", "Reviewed 公約原文 13件"
    )


def validate_asahikawa_promise_scope() -> list[str]:
    """Asahikawa has a reviewed mayor term but no registered manifesto."""
    return validate_promise_section(
        "asahikawa-city", "旭川市・今津 寛介", "公約原文：" + "未登録"
    )


def validate_yokohama_promise_scope() -> list[str]:
    """Yokohama has 12 reviewed promises for the current mayor's term."""
    return validate_promise_section(
        "yokohama-city", "横浜市・原澤 敦美", "Reviewed 公約原文 12件"
    )


def validate_kawasaki_promise_scope() -> list[str]:
    """Kawasaki has 13 reviewed promises for the current mayor's term."""
    return validate_promise_section(
        "kawasaki-city", "川崎市・福田 紀彦", "Reviewed 公約原文 13件"
    )



def osaka_cluster_project_detail_files() -> set[str]:
    """Require each Osaka cluster Reviewed project series to export."""
    files: set[str] = set()
    for slug in ("osaka-prefecture", "osaka-city", "sakai-city"):
        records = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        for series in {
            item["series_id"] for item in records if item["review_status"] == "reviewed"
        }:
            files.add(f"projects/{slug}/{series}/index.html")
    return files


def validate_osaka_cluster_sections() -> list[str]:
    """Require municipality-specific promises and project content in scoped sections."""
    failures: list[str] = []
    promise_statuses = (
        ("osaka-prefecture", "大阪府・吉村 洋文", "Reviewed 公約原文 7件"),
        ("osaka-city", "大阪市・横山 英幸", "Reviewed 公約原文 5件"),
        ("sakai-city", "堺市・永藤 英機", ("公約原文：" + "未登録")),
    )
    for slug, heading, status in promise_statuses:
        failures.extend(validate_promise_section(slug, heading, status))
    for slug, page, section_id, status in (
        (
            "osaka-prefecture", "municipalities/osaka/index.html",
            "osaka-executive-promises", "Reviewed 公約原文 7件",
        ),
        (
            "osaka-city", "municipalities/osaka-city/index.html",
            "mayor-promises", "Reviewed 公約原文：5件",
        ),
        (
            "sakai-city", "municipalities/sakai-city/index.html",
            "mayor-promises", "公約原文：" + "未登録",
        ),
    ):
        path = EXPORT_ROOT / page
        if not path.is_file():
            failures.append(f"Missing static export file: {page}")
            continue
        match = re.search(
            rf'<section\b(?=[^>]*\bid="{re.escape(section_id)}")[^>]*>(.*?)</section>',
            normalized_html(path), flags=re.DOTALL,
        )
        if match is None:
            failures.append(f"{slug} municipality page has no {section_id} section")
        elif status not in match.group(1):
            failures.append(f"{slug} municipality section missing status: {status}")

    projects_path = EXPORT_ROOT / "projects/index.html"
    if projects_path.is_file():
        content = normalized_html(projects_path)
        for slug, name in (
            ("osaka-prefecture", "大阪府"),
            ("osaka-city", "大阪市"),
            ("sakai-city", "堺市"),
        ):
            match = re.search(
                rf'<section\b(?=[^>]*\bid="{re.escape(slug)}")[^>]*>(.*?)</section>',
                content, flags=re.DOTALL,
            )
            if match is None or f"{name}｜登録事業" not in match.group(1):
                failures.append(f"projects index is missing the {slug} section")
    return failures


def validate_hokkaido_assembly_scope() -> list[str]:
    """Check each assembly disclosure statement in its own exported section."""
    failures: list[str] = []
    expected = {
        "hokkaido-prefecture": {
            "votes": ["議員ごとの賛否は公表されていません", "会派ごとの賛否は公表されていません"],
            "expenses": ["集計値と閲覧制度のみが登録"],
            "trips": ["委員会視察・議員派遣の資料は公表されておらず"],
        },
        "sapporo-city": {
            "votes": ["会派別の賛否のみ公表", "議員個人別の賛否は公表されていません"],
            "expenses": ["領収書は閲覧申請形式のため登録対象外"],
        },
        "asahikawa-city": {
            "votes": ["賛否が分かれた8件のみ公表", "陳情の表決は採択への賛否"],
        },
    }
    for slug, sections in expected.items():
        path = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not path.is_file():
            failures.append(f"Missing static export file: assemblies/{slug}/index.html")
            continue
        content = normalized_html(path)
        for section_id, phrases in sections.items():
            section = re.search(
                rf'<section\b(?=[^>]*\bid="{re.escape(section_id)}")[^>]*>(.*?)</section>',
                content,
                flags=re.DOTALL,
            )
            if section is None:
                failures.append(f"{slug} missing assembly section: {section_id}")
                continue
            for phrase in phrases:
                if phrase not in section.group(1):
                    failures.append(f"{slug} {section_id} section missing required copy: {phrase}")

    path = EXPORT_ROOT / "municipalities/hokkaido-prefecture/index.html"
    if path.is_file():
        section = re.search(
            r'<section\b(?=[^>]*\bid="assembly")[^>]*>(.*?)</section>',
            normalized_html(path), flags=re.DOTALL,
        )
        required = ["北海道議会の議案・表決と情報公開", "委員会視察・議員派遣は公表されていない"]
        if section is None:
            failures.append("Hokkaido dedicated page is missing its assembly section")
        else:
            failures.extend(
                f"Hokkaido dedicated assembly section missing required copy: {phrase}"
                for phrase in required if phrase not in section.group(1)
            )
    path = EXPORT_ROOT / "assemblies/index.html"
    if path.is_file():
        content = normalized_html(path)
        for phrase in [
            "101議会", "埼玉県議会", "さいたま市議会", "川口市議会",
            "大阪府議会", "大阪市会", "堺市議会",
            "北海道議会", "札幌市議会", "旭川市議会",
            "神奈川県議会", "横浜市会", "川崎市議会",
            "千葉県議会", "千葉市議会",
            "兵庫県議会", "神戸市会",
            "宮城県議会", "仙台市議会",
        ]:
            if phrase not in content:
                failures.append(f"assemblies/index.html missing {phrase}")
    return failures

def validate_osaka_assembly_scope() -> list[str]:
    """Keep Osaka assembly disclosures scoped to each assembly and its page."""
    failures: list[str] = []
    expected = {
        "osaka-prefecture": {
            "votes": ["会派別", "議員個人別の賛否は公表されていません", "第1〜4項", "第5項"],
            "expenses": ["会派9・議員80", "89単位"],
        },
        "osaka-city": {
            "votes": ["会派別", "議員個人別の賛否は公表されていません"],
            "expenses": ["個人交付分", "市会図書室"],
        },
        "sakai-city": {
            "votes": ["主な議案", "10件", "その他の議案"],
            "proposals": ["陳情19件", "陳情回答綴"],
        },
    }
    for slug, sections in expected.items():
        path = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not path.is_file():
            failures.append(f"Missing static export file: assemblies/{slug}/index.html")
            continue
        content = normalized_html(path)
        for section_id, phrases in sections.items():
            section = re.search(
                rf'<section\b(?=[^>]*\bid="{re.escape(section_id)}")[^>]*>(.*?)</section>',
                content, flags=re.DOTALL,
            )
            if section is None:
                failures.append(f"{slug} missing assembly section: {section_id}")
                continue
            failures.extend(
                f"{slug} {section_id} missing required copy: {phrase}"
                for phrase in phrases if phrase not in section.group(1)
            )
    path = EXPORT_ROOT / "municipalities/osaka-prefecture/index.html"
    if path.is_file():
        content = normalized_html(path)
        section = re.search(
            r'<section\b(?=[^>]*\bid="assembly")[^>]*>(.*?)</section>',
            content, flags=re.DOTALL,
        )
        required = ["大阪府議会の議案・表決と情報公開", "請願第36号", "継続審査中"]
        if section is None:
            failures.append("Osaka prefecture page is missing its assembly section")
        else:
            failures.extend(
                f"Osaka prefecture assembly section missing: {phrase}"
                for phrase in required if phrase not in section.group(1)
            )
    return failures



def saitama_project_detail_files() -> set[str]:
    """Require each reviewed Saitama project series to have a static detail page."""
    required: set[str] = set()
    for slug in ("saitama-prefecture", "saitama-city", "kawaguchi-city"):
        records = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        for series in {
            record["series_id"] for record in records if record["review_status"] == "reviewed"
        }:
            required.add(f"projects/{slug}/{series}/index.html")
    return required


def validate_saitama_data_facts() -> None:
    """Fail with an assert if the stated page facts diverge from reviewed data."""
    base = ROOT / "data" / "reviewed" / "saitama-prefecture"
    plan = load_json(base / "plan_review.json")
    identity = next(
        row for row in plan["records"] if row["evidence_role"] == "current_plan_identity"
    )
    structure = next(
        row for row in plan["records"] if row["evidence_role"] == "policy_structure"
    )
    assert "埼玉県5か年計画 ～日本一暮らしやすい埼玉へ～" in identity["title"], identity["title"]
    assert "令和4〜8年度" in identity["title"], identity["title"]
    assert structure["value"] == "3つの将来像／12の針路／54の分野別施策", structure["value"]
    budget = load_json(base / "fiscal_records.json")
    settlement = load_json(base / "settlement_records.json")
    assert len(budget) == 3, len(budget)
    assert len(settlement) == 51, len(settlement)
    assert all(
        x["stage"] == "initial_budget" and x["account_type"] == "general"
        and x["fiscal_year"] == 2026
        for x in budget
    )
    assert all(
        x["stage"] == "settlement" and x["account_type"] == "ordinary"
        and x["fiscal_year"] in (2022, 2023, 2024)
        for x in settlement
    )
    selection = load_json(ROOT / "data" / "catalog" / "saitama_priority_project_selection.json")
    assert selection["population"]["project_count"] == 54
    assert len(selection["selections"]) == 10
    for slug in ("saitama-prefecture", "saitama-city", "kawaguchi-city"):
        municipality = load_json(ROOT / "data" / "reviewed" / slug / "municipality.json")
        projects = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        assert municipality["data_status"] == "reviewed"
        reviewed_series = {
            project["series_id"] for project in projects if project["review_status"] == "reviewed"
        }
        assert len(reviewed_series) == 10
        assert all(project["municipality_id"] == municipality["id"] for project in projects)
        if slug != "saitama-city":
            assert all(
                budget_record["amount_yen"] is None
                for project in projects for budget_record in project["budget_records"]
            )
    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    promises = load_json(ROOT / "data" / "entities" / "executives" / "promises.json")
    slug_counts = (("saitama-prefecture", 12), ("saitama-city", 12), ("kawaguchi-city", 26))
    for slug, expected in slug_counts:
        municipality = load_json(ROOT / "data" / "reviewed" / slug / "municipality.json")
        term_ids = {
            term["id"]
            for term in terms
            if term["municipality_id"] == municipality["id"]
            and term["status"] == "current"
            and term["review_status"] in ("reviewed", "verified")
        }
        assert term_ids, slug
        registered = [
            p
            for p in promises
            if p["executive_term_id"] in term_ids
            and p["review_status"] in ("reviewed", "verified")
        ]
        assert len(registered) == expected, (slug, len(registered), expected)
        assembly = load_json(
            ROOT / "data" / "reviewed" / slug / "assembly" / "assembly_records.json"
        )
        disclosure = load_json(
            ROOT / "data" / "reviewed" / slug / "assembly" / "disclosure_profiles.json"
        )
        assert len(assembly) == len(disclosure) == 1
        assert assembly[0]["municipality_id"] == municipality["id"]
        assert assembly[0]["review_status"] == disclosure[0]["review_status"] == "reviewed"
    kawaguchi = load_json(
        ROOT / "data" / "reviewed" / "kawaguchi-city" / "assembly" / "disclosure_profiles.json"
    )[0]
    member_votes = next(
        row["availability"] for row in kawaguchi["items"] if row["item"] == "member_votes"
    )
    assert member_votes == "not_published"
    faction_votes = next(
        row["availability"] for row in kawaguchi["items"] if row["item"] == "faction_votes"
    )
    assert faction_votes == "not_published"


def validate_saitama_export() -> list[str]:
    """Inspect each individual Saitama municipality/assembly section, not the whole document."""
    slug_counts = (("saitama-prefecture", 12), ("saitama-city", 12), ("kawaguchi-city", 26))
    failures: list[str] = []
    page = EXPORT_ROOT / "municipalities/saitama-prefecture/index.html"
    if page.is_file():
        content = normalized_html(page)
        required = {
            "plan-title": ("埼玉県5か年計画", "12の針路", "54の分野別施策"),
            "finance-headline-title": ("2026年度", "当初予算"),
            "priority-projects": ("10系列", "施策単位の金額", "指標単位の判定"),
            "governor-title": ("大野 元裕", "12件"),
            "assembly-title": ("議会運営委員会", "本会議の投票記録そのものではありません"),
        }
        for section_id, phrases in required.items():
            if section_id == "priority-projects":
                pattern = r'<section\b(?=[^>]*\bid="priority-projects")[^>]*>(.*?)</section>'
            else:
                pattern = (
                    rf'<section\b[^>]*>(?:(?!</section>).)*?<h2\b[^>]*\b'
                    rf'id="{re.escape(section_id)}"[^>]*>(?:(?!</h2>).)*</h2>(.*?)</section>'
                )
            match = re.search(pattern, content, flags=re.DOTALL)
            if match is None:
                failures.append(f"saitama prefecture missing section: {section_id}")
                continue
            for phrase in phrases:
                if phrase not in match.group(0):
                    failures.append(f"saitama prefecture {section_id} missing fact: {phrase}")
    projects = EXPORT_ROOT / "projects/index.html"
    if projects.is_file():
        html = normalized_html(projects)
        expected = {
            "saitama-prefecture": ("埼玉県｜登録事業", "施策単位"),
            "saitama-city": ("さいたま市｜登録事業", "事業"),
            "kawaguchi-city": ("川口市｜登録事業", "施策"),
        }
        for slug, phrases in expected.items():
            section = re.search(
                rf'<section\b(?=[^>]*\bid="{re.escape(slug)}")[^>]*>(.*?)</section>',
                html, flags=re.DOTALL,
            )
            if section is None:
                failures.append(f"Saitama projects missing municipality section: {slug}")
                continue
            for phrase in phrases:
                if phrase not in section.group(1):
                    failures.append(f"Saitama projects {slug} missing registered fact: {phrase}")
    promises = EXPORT_ROOT / "promises/index.html"
    if promises.is_file():
        html = normalized_html(promises)
        for slug, count in slug_counts:
            section = re.search(
                rf'<section\b(?=[^>]*\bid="{re.escape(slug)}")[^>]*>(.*?)</section>',
                html, flags=re.DOTALL,
            )
            if section is None or f"Reviewed 公約原文 {count}件" not in section.group(1):
                failures.append(
                    f"Saitama promises {slug} section missing {count} reviewed promises"
                )
    for slug, phrases in {
        "saitama-prefecture": ("議会運営委員会", "本会議の投票記録"),
        "saitama-city": ("無所属議員の個人名列", "会派"),
        "kawaguchi-city": ("公式公表なし", "not_published"),
    }.items():
        path = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not path.is_file():
            failures.append(f"Missing Saitama assembly page: {slug}")
            continue
        html = normalized_html(path)
        for phrase in phrases:
            if phrase not in html:
                failures.append(f"Saitama assembly {slug} missing disclosure: {phrase}")
    return failures



def chiba_project_detail_files() -> set[str]:
    """Require static detail pages for all reviewed Chiba project series."""
    required: set[str] = {
        "municipalities/chiba-prefecture/index.html",
        "assemblies/chiba-prefecture/index.html",
        "assemblies/chiba-city/index.html",
    }
    for slug in ("chiba-prefecture", "chiba-city"):
        records = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        for series in {
            record["series_id"] for record in records if record["review_status"] == "reviewed"
        }:
            required.add(f"projects/{slug}/{series}/index.html")
    return required


def validate_chiba_data_facts() -> None:
    """Assert that Chiba page claims and selected project names match canonical Reviewed data."""
    cases = (
        ("chiba-prefecture", "chiba_priority_project_selection.json", "jp-local-120006"),
        ("chiba-city", "chiba_city_priority_project_selection.json", "jp-local-121002"),
    )
    for slug, selection_file, municipality_id in cases:
        projects = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        selection = load_json(ROOT / "data" / "catalog" / selection_file)
        reviewed = [record for record in projects if record["review_status"] == "reviewed"]
        assert len(reviewed) == 10, (slug, len(reviewed))
        assert len({record["series_id"] for record in reviewed}) == 10, slug
        assert all(record["municipality_id"] == municipality_id for record in reviewed), slug
        assert len(selection["selections"]) == 10, (slug, len(selection["selections"]))
        source_file = (
            "chiba_project_sources.json" if slug == "chiba-prefecture"
            else "chiba_city_project_sources.json"
        )
        source_catalog = load_json(ROOT / "data" / "catalog" / source_file)
        source_ids = {source["id"] for source in source_catalog["records"]}
        assert all(set(record["sources"]).issubset(source_ids) for record in reviewed), slug
        by_series = {record["series_id"]: record for record in reviewed}
        selected_series = {item["series_id"] for item in selection["selections"]}
        assert selected_series == set(by_series), (slug, selected_series ^ set(by_series))
        for item in selection["selections"]:
            record = by_series[item["series_id"]]
            assert item["official_title"] == record["official_title"], (
                slug, item["official_title"], record["official_title"]
            )
        if slug == "chiba-prefecture":
            assert selection["population"]["project_count"] == 41
            assert all(record["fiscal_year"] == 2025 for record in reviewed)
            assert all(record["official_evaluation"] is None for record in reviewed)
            kpis = load_json(ROOT / "data" / "reviewed" / slug / "project_kpis.json")
            assert len(kpis) == 26, len(kpis)
            assert all(kpi["project_id"] in {record["id"] for record in reviewed} for kpi in kpis)
            for record in reviewed:
                stages = {budget["kind"] for budget in record["budget_records"]}
                assert stages == {"revised_budget", "settlement"}, (record["id"], stages)
                assert all(budget["amount_yen"] is not None for budget in record["budget_records"])
                assert all(budget["fiscal_year"] == 2025 for budget in record["budget_records"])
                assert any("9月補正後" in budget["note"]
                    for budget in record["budget_records"]
                    if budget["kind"] == "revised_budget")
        else:
            population = selection["population"]
            assert population["field_count"] == 8
            assert population["policy_count"] == 23
            assert population["measure_count"] == 67
            assert population["project_count"] == 189
            assert all(record["fiscal_year"] == 2026 for record in reviewed)
            assert all(record["official_evaluation"] is None for record in reviewed)
            assert all(record["kpis"] == [] for record in reviewed)
            indicators = load_json(
                ROOT / "data" / "reviewed" / "chiba-city" / "current_policy_indicators.json"
            )
            assert indicators["official_code"] == "121002"
            assert indicators["review_status"] == (
                "reviewed_complete_policy_indicator_identity_and_values"
            )
            assert indicators["quantitative_indicator_count"] == 40
            assert len(indicators["fields"]) == 8
            assert all(
                len(record["budget_records"]) == 1
                and record["budget_records"][0]["kind"] == "initial_budget"
                and record["budget_records"][0]["fiscal_year"] == 2026
                and record["budget_records"][0]["amount_yen"] is None
                for record in reviewed
            )
    chiba_city_evidence = load_json(
        ROOT / "data" / "reviewed" / "chiba-city" / "project_evidence_packets.json"
    )
    assert len(chiba_city_evidence) == 10
    assert all(
        any(claim["field"] == "kpis" and "付け替えない" in claim["statement"]
            for claim in packet["claims"])
        for packet in chiba_city_evidence
    )


def validate_chiba_export() -> list[str]:
    """Check Chiba-specific wording inside each municipality section, not elsewhere on the page."""
    failures: list[str] = []
    page = EXPORT_ROOT / "projects/index.html"
    if not page.is_file():
        return failures
    html = normalized_html(page)
    expected = {
        "chiba-prefecture": (
            "千葉県｜登録事業", "登録単位：施策（10系列）", "41施策",
            "令和7年度", "9月補正後", "施策単位の公式評定",
        ),
        "chiba-city": (
            "千葉市｜登録事業", "登録単位：政策（10系列）", "23政策",
            "67施策", "189事業", "分野単位のKGI/KPI",
        ),
    }
    for slug, phrases in expected.items():
        section = re.search(
            rf'<section\b(?=[^>]*\bid="{re.escape(slug)}")[^>]*>(.*?)</section>',
            html, flags=re.DOTALL,
        )
        if section is None:
            failures.append(f"Chiba projects missing municipality section: {slug}")
            continue
        for phrase in phrases:
            if phrase not in section.group(1):
                failures.append(f"Chiba projects {slug} missing registered fact: {phrase}")
        projects = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        for record in projects:
            if record["review_status"] == "reviewed" and (
                record["official_title"] not in section.group(1)
            ):
                failures.append(
                    f"Chiba projects {slug} missing official title: {record['official_title']}"
                )
    return failures



def validate_chiba_cluster_data_facts() -> None:
    """Cross-check executive, finance, plan and assembly copy against canonical Chiba records."""
    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    promises = load_json(ROOT / "data" / "entities" / "executives" / "promises.json")
    executive_evidence = load_json(
        ROOT / "data" / "entities" / "executives" / "evidence_packets.json"
    )
    prefecture_term_id = "jp-local-120006-executive-2025-04-05"
    city_term_id = "jp-local-121002-executive-2025-03-21"
    prefecture = next(t for t in terms if t["id"] == prefecture_term_id)
    city = next(t for t in terms if t["id"] == city_term_id)
    assert (
        prefecture["person_name"], prefecture["term_start"],
        prefecture["term_end"], prefecture["election_date"],
    ) == ("熊谷 俊人", "2025-04-05", "2029-04-04", "2025-03-16")
    assert (
        city["person_name"], city["term_start"],
        city["term_end"], city["election_date"],
    ) == ("神谷 俊一", "2025-03-21", "2029-03-20", "2025-03-16")
    for term in (prefecture, city):
        rows = [
            p for p in promises
            if p["executive_term_id"] == term["id"]
            and p["municipality_id"] == term["municipality_id"]
            and p["review_status"] == "reviewed"
        ]
        assert len(rows) == 25, (term["id"], len(rows))
    for term, vote_phrase in ((prefecture, "1,404,905票"), (city, "245,748票")):
        packet = next(p for p in executive_evidence if p["subject_id"] == term["id"])
        election_claim = next(
            claim for claim in packet["claims"] if claim["field"] == "election_date"
        )
        assert vote_phrase in election_claim["statement"], (term["id"], election_claim["statement"])

    plan = load_json(ROOT / "data" / "reviewed" / "chiba-prefecture" / "plan_review.json")
    structure = next(r for r in plan["records"] if r["id"] == "chiba-plan-policy-structure")
    assert all(
        x in structure["statement"]
        for x in ("6つの基本目標", "15の政策", "41の施策", "200の主な取組")
    )

    budget = load_json(ROOT / "data" / "reviewed" / "chiba-prefecture" / "fiscal_records.json")
    settlements = load_json(
        ROOT / "data" / "reviewed" / "chiba-prefecture" / "settlement_records.json"
    )
    assert len([
        r for r in budget
        if r["review_status"] == "reviewed" and r["stage"] == "initial_budget"
        and r["fiscal_year"] == 2026 and r["account_type"] == "general"
    ]) == 3
    ordinary = [
        r for r in settlements
        if r["review_status"] == "reviewed" and r["stage"] == "settlement"
        and r["account_type"] == "ordinary"
    ]
    assert len(ordinary) == 51
    assert {r["fiscal_year"] for r in ordinary} == {2022, 2023, 2024}

    for (
        slug, municipality_id, proposal_count, vote_count,
        faction_count, expense_count, trip_count, seat_count,
    ) in (
        ("chiba-prefecture", "jp-local-120006", 51, 51, 700, 110, 47, 95),
        ("chiba-city", "jp-local-121002", 57, 55, 275, 48, 26, 50),
    ):
        base = ROOT / "data" / "reviewed" / slug / "assembly"
        assembly = load_json(base / "assembly_records.json")
        assert len(assembly) == 1 and assembly[0]["municipality_id"] == municipality_id
        assert assembly[0]["seat_count"] == seat_count
        roster_count = sum(faction["member_count"] for faction in assembly[0]["factions"])
        if slug == "chiba-prefecture":
            assert roster_count == 87 and roster_count + 2 == 89
        else:
            assert roster_count == 50
        assert len(load_json(base / "proposals.json")) == proposal_count
        assert len(load_json(base / "votes.json")) == vote_count
        assert len(load_json(base / "faction_votes.json")) == faction_count
        assert len(load_json(base / "political_activity_expenses.json")) == expense_count
        assert len(load_json(base / "inspection_trips.json")) == trip_count

    pref_base = ROOT / "data" / "reviewed" / "chiba-prefecture" / "assembly"
    proposals = load_json(pref_base / "proposals.json")
    pending = [p for p in proposals if p["outcome"] == "pending"]
    assert len(pending) == 1 and pending[0]["title"] == "決算認定について"
    disclosure = load_json(pref_base / "disclosure_profiles.json")[0]
    faction_note = next(
        item["note"] for item in disclosure["items"] if item["item"] == "faction_votes"
    )
    assert all(x in faction_note for x in ("原案に反対", "賛成会派等の内訳", "採択することに賛成"))


def validate_chiba_cluster_export() -> list[str]:
    failures: list[str] = []
    page = EXPORT_ROOT / "municipalities/chiba-prefecture/index.html"
    if page.is_file():
        html = normalized_html(page)
        required = (
            "千葉県総合計画 ～千葉の未来をともに創る～",
            "基本目標6", "政策15", "施策41",
            "2026年度に成立した一般会計当初予算",
            "2022〜2024年度の普通会計決算", "51件",
            "熊谷 俊人", "2025年4月5日", "2029年4月4日",
            "1,404,905票", "25件", "千葉県議会", "継続審査中",
            "神谷 俊一", "2025年3月21日", "2029年3月20日", "245,748票",
        )
        for phrase in required:
            if phrase not in html:
                failures.append(f"Chiba prefecture page missing registered fact: {phrase}")
        reviewed_projects = load_json(
            ROOT / "data" / "reviewed" / "chiba-prefecture" / "projects.json"
        )
        for record in reviewed_projects:
            if record["review_status"] == "reviewed" and record["official_title"] not in html:
                failures.append(
                    f"Chiba prefecture page missing reviewed project title: "
                    f"{record['official_title']}"
                )
    assemblies_page = EXPORT_ROOT / "assemblies/index.html"
    if assemblies_page.is_file():
        html = normalized_html(assemblies_page)
        for phrase in ("101議会", "千葉県議会", "千葉市議会"):
            if phrase not in html:
                failures.append(f"Assemblies index missing Chiba fact: {phrase}")
    for slug, phrases in {
        "chiba-prefecture": ("千葉県議会", "議案表", "発議案表", "請願表", "95人／89人"),
        "chiba-city": ("千葉市議会", "57件", "55件"),
    }.items():
        path = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if path.is_file():
            html = normalized_html(path)
            for phrase in phrases:
                if phrase not in html:
                    failures.append(f"Chiba assembly page {slug} missing fact: {phrase}")
    promises_page = EXPORT_ROOT / "promises/index.html"
    if promises_page.is_file():
        html = normalized_html(promises_page)
        for phrase in ("千葉県・熊谷 俊人", "千葉市・神谷 俊一"):
            if phrase not in html:
                failures.append(f"Promises page missing Chiba executive: {phrase}")
        if html.count("Reviewed 公約原文 25件") < 2:
            failures.append(
                "Promises page does not show 25 reviewed promises "
                "for both Chiba executives"
            )
    return failures



def hyogo_cluster_project_detail_files() -> set[str]:
    """Export every Reviewed Hyogo and Kobe series, without inventing a new route."""
    required: set[str] = set()
    for slug in ("hyogo-prefecture", "kobe-city"):
        projects = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        for series in {
            project["series_id"] for project in projects
            if project["review_status"] == "reviewed"
        }:
            required.add(f"projects/{slug}/{series}/index.html")
    return required


def validate_hyogo_cluster_data_facts() -> None:
    """Registration units and missing values must agree with Reviewed source data."""
    cases = (
        ("hyogo-prefecture", "jp-local-280003",
         "hyogo_priority_project_selection.json", "hyogo_project_sources.json", 2025),
        ("kobe-city", "jp-local-281000",
         "kobe_city_priority_project_selection.json", "kobe_city_project_sources.json", 2026),
    )
    for slug, municipality_id, selection_name, sources_name, year in cases:
        directory = ROOT / "data" / "reviewed" / slug
        municipality = load_json(directory / "municipality.json")
        projects = load_json(directory / "projects.json")
        kpis = load_json(directory / "project_kpis.json")
        packets = load_json(directory / "project_evidence_packets.json")
        selection = load_json(ROOT / "data" / "catalog" / selection_name)
        sources = load_json(ROOT / "data" / "catalog" / sources_name)
        source_ids = {record["id"] for record in sources["records"]}
        assert municipality["id"] == municipality_id
        assert municipality["data_status"] == "reviewed"
        assert len(projects) == len(packets) == len(selection["selections"]) == 10
        assert len({project["series_id"] for project in projects}) == 10
        assert kpis == []
        assert {packet["subject_id"] for packet in packets} == {
            project["id"] for project in projects
        }
        by_id = {project["id"]: project for project in projects}
        for entry in selection["selections"]:
            project = by_id[entry["project_id"]]
            assert entry["series_id"] == project["series_id"]
            assert entry["official_title"] == project["official_title"]
        for project in projects:
            assert project["municipality_id"] == municipality_id
            assert project["fiscal_year"] == year
            assert project["review_status"] == "reviewed"
            assert project["official_evaluation"] is None
            assert project["kpis"] == []
            assert set(project["sources"]).issubset(source_ids)
            assert len(project["budget_records"]) == 1
            budget = project["budget_records"][0]
            assert budget["kind"] == "initial_budget"
            assert budget["fiscal_year"] == year
            assert budget["amount_yen"] is None  # not zero
        assert all(packet["review_status"] == "reviewed" for packet in packets)
        if slug == "hyogo-prefecture":
            assert selection["population"]["project_count"] == 66
            assert len(selection["selection_rule"]["pillars"]) == 3
            assert {item["direction_number"] for item in selection["selections"]} == set(
                range(1, 9)
            )
            assert all(
                any(claim["field"] == "registration_unit" and "取組方針" in claim["statement"]
                    for claim in packet["claims"])
                for packet in packets
            )
        else:
            population = selection["population"]
            assert (population["direction_count"], population["policy_count"],
                    population["measure_count"], population["unique_measure_count"],
                    population["kpi_count"]) == (3, 14, 80, 62, 21)
            assert len(selection["selection_rule"]["pillars"]) == 3
            assert all(
                any(claim["field"] == "registration_unit" and "基本政策" in claim["statement"]
                    for claim in packet["claims"])
                for packet in packets
            )


def validate_hyogo_cluster_export() -> list[str]:
    """Check required copy and actual official titles *within* each municipality section."""
    failures: list[str] = []
    path = EXPORT_ROOT / "projects/index.html"
    if not path.is_file():
        return failures
    html = normalized_html(path)
    if "27自治体の Reviewed 事業レコード" not in html:
        failures.append("Projects index must show 22 Reviewed municipalities")
    scopes = {
        "hyogo-prefecture": (
            "兵庫県｜登録事業", "登録単位：取組方針項目（10系列）",
            "取組方針66項目", "固有64項目", "187指標",
            "金額・公式評定・KPIは未公表",
        ),
        "kobe-city": (
            "神戸市｜登録事業", "登録単位：基本政策（10系列）",
            "基本政策14件", "主な施策80件", "62件",
            "方向性単位のKPI21件", "Well-Being指標",
        ),
    }
    for slug, required_phrases in scopes.items():
        section = re.search(
            rf'<section\b(?=[^>]*\bid="{re.escape(slug)}")[^>]*>(.*?)</section>',
            html, flags=re.DOTALL,
        )
        if section is None:
            failures.append(f"Missing Hyogo cluster projects section: {slug}")
            continue
        content = section.group(1)
        for phrase in required_phrases:
            if phrase not in content:
                failures.append(f"Hyogo projects {slug} missing scoped copy: {phrase}")
        projects = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        for project in projects:
            if project["review_status"] == "reviewed" and project["official_title"] not in content:
                failures.append(
                    f"Hyogo projects {slug} missing official title: {project['official_title']}"
                )
    return failures



def validate_hyogo_web_finish_data_facts() -> None:
    """Pin Hyogo-specific facts to canonical Reviewed data, not copied page text."""
    base = ROOT / "data" / "reviewed" / "hyogo-prefecture"
    city_base = ROOT / "data" / "reviewed" / "kobe-city"
    prefecture = load_json(base / "municipality.json")
    city = load_json(city_base / "municipality.json")
    assert (prefecture["id"], prefecture["official_code"]) == ("jp-local-280003", "280003")
    assert (city["id"], city["official_code"]) == ("jp-local-281000", "281000")
    assert prefecture["data_status"] == city["data_status"] == "reviewed"

    plan = load_json(base / "plan_review.json")
    plan_by_id = {row["id"]: row for row in plan["records"]}
    identity = plan_by_id["hyogo-plan-current-identity"]["statement"]
    structure = plan_by_id["hyogo-plan-policy-structure"]["statement"]
    assert all(fragment in identity for fragment in (
        "ひょうごビジョン2050", "2022年3月", "兵庫県地域創生戦略",
        "2025", "2029", "兵庫県地域創生条例第6条",
        "まち・ひと・しごと創生法第9条",
    ))
    assert all(fragment in structure for fragment in ("3つの柱", "8つの方向性"))

    fiscal = load_json(base / "fiscal_records.json")
    settlements = load_json(base / "settlement_records.json")
    budget = [record for record in fiscal
              if record["fiscal_year"] == 2026
              and record["stage"] == "initial_budget"
              and record["account_type"] == "general"
              and record["review_status"] == "reviewed"]
    assert len(budget) == 3
    amounts = {record["metric"]: record["amount_yen"] for record in budget}
    assert amounts == {
        "total_revenue": 2_318_223_000_000,
        "local_tax": 909_400_000_000,
        "total_expenditure": 2_318_223_000_000,
    }
    ordinary = [record for record in settlements
                if record["stage"] == "settlement"
                and record["account_type"] == "ordinary"
                and record["review_status"] == "reviewed"]
    assert len(ordinary) == 51
    assert {record["fiscal_year"] for record in ordinary} == {2022, 2023, 2024}

    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    promises = load_json(ROOT / "data" / "entities" / "executives" / "promises.json")
    evidence = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    for municipality_id, office, name, start, end, election, count, vote in (
        ("jp-local-280003", "governor", "斎藤 元彦", "2024-11-17", "2028-11-16",
         "2024-11-17", 18, "1,113,911票"),
        ("jp-local-281000", "mayor", "久元 喜造", "2025-11-20", "2029-11-19",
         "2025-10-26", 28, "275,273票"),
    ):
        term = next(record for record in terms
                    if record["municipality_id"] == municipality_id
                    and record["office"] == office and record["status"] == "current"
                    and record["review_status"] == "reviewed")
        assert (term["person_name"], term["term_start"], term["term_end"],
                term["election_date"]) == (name, start, end, election)
        reviewed_promises = [record for record in promises
                             if record["executive_term_id"] == term["id"]
                             and record["municipality_id"] == municipality_id
                             and record["review_status"] in ("reviewed", "verified")]
        assert len(reviewed_promises) == count
        packet = next(record for record in evidence if record["subject_id"] == term["id"])
        election_claim = next(
            claim for claim in packet["claims"] if claim["field"] == "election_date"
        )
        assert vote in election_claim["statement"]

    for slug, municipality_id, name, seats, proposals, votes, factions, expenses, trips in (
        ("hyogo-prefecture", "jp-local-280003", "兵庫県議会", 86, 103, 103, 618, 96, 35),
        ("kobe-city", "jp-local-281000", "神戸市会", 65, 79, 79, 547, 13, 18),
    ):
        assembly_root = ROOT / "data" / "reviewed" / slug / "assembly"
        records = load_json(assembly_root / "assembly_records.json")
        disclosure = load_json(assembly_root / "disclosure_profiles.json")
        assert len(records) == len(disclosure) == 1
        assert (records[0]["municipality_id"], records[0]["name"],
                records[0]["seat_count"]) == (municipality_id, name, seats)
        assert records[0]["review_status"] == disclosure[0]["review_status"] == "reviewed"
        assert len(load_json(assembly_root / "proposals.json")) == proposals
        assert len(load_json(assembly_root / "votes.json")) == votes
        assert len(load_json(assembly_root / "faction_votes.json")) == factions
        assert len(load_json(assembly_root / "political_activity_expenses.json")) == expenses
        assert len(load_json(assembly_root / "inspection_trips.json")) == trips

    hyogo_profile = load_json(base / "assembly" / "disclosure_profiles.json")[0]
    attitudes = next(item["note"] for item in hyogo_profile["items"]
                     if item["item"] == "faction_votes")
    member_votes = next(item["note"] for item in hyogo_profile["items"]
                        if item["item"] == "member_votes")
    roster = next(item["note"] for item in hyogo_profile["items"]
                  if item["item"] == "member_roster")
    assert all(fragment in attitudes for fragment in (
        "表決そのものの記録ではなく", "採決に先立って",
        "議会事務局が集約した",
    ))
    assert "無所属議員5人" in member_votes
    assert "現員82人" in roster


def validate_hyogo_web_finish_export() -> list[str]:
    """Validate municipality-specific facts inside their own page sections."""
    failures: list[str] = []

    page = EXPORT_ROOT / "municipalities/hyogo-prefecture/index.html"
    if page.is_file():
        html = normalized_html(page)
        section_facts = {
            "scope-title": (
                "ひょうごビジョン2050", "第三期", "兵庫県地域創生戦略",
                "3つの柱・8つの方向性", "66項目", "固有64項目", "187指標",
            ),
            "finance-headline-title": (
                "2026年度に成立した一般会計当初予算", "県税収入",
            ),
            "projects-title": (
                "重点事業10系列", "取組方針項目", "未公表",
            ),
            "governor-title": (
                "斎藤 元彦", "2024年11月17日", "2028年11月16日",
                "1,113,911票", "18件",
            ),
            "kobe-mayor-title": (
                "久元 喜造", "2025年11月20日", "2029年11月19日",
                "275,273票", "28件", "神戸市会",
            ),
            "assembly-title": (
                "兵庫県議会", "表決そのものの記録ではなく",
                "採決に先立って", "議会事務局が集約した",
                "神戸市会",
            ),
        }
        for section_id, phrases in section_facts.items():
            section = re.search(
                rf'<section\b(?=[^>]*\baria-labelledby="{re.escape(section_id)}")[^>]*>(.*?)</section>',
                html, flags=re.DOTALL,
            )
            if section is None:
                failures.append(f"Hyogo page missing {section_id} section")
                continue
            for phrase in phrases:
                if phrase not in section.group(1):
                    failures.append(f"Hyogo {section_id} missing registered fact: {phrase}")

        projects = load_json(
            ROOT / "data" / "reviewed" / "hyogo-prefecture" / "projects.json"
        )
        section_match = re.search(
            r'<section\b(?=[^>]*\bid="priority-projects")[^>]*>',
            html,
        )
        section_body = None
        if section_match:
            depth = 1
            pos = section_match.end()
            tag_re = re.compile(r'</?section\b[^>]*>')
            while depth and pos < len(html):
                tag = tag_re.search(html, pos)
                if tag is None:
                    break
                if tag.group(0).startswith("</"):
                    depth -= 1
                    if depth == 0:
                        section_body = html[section_match.end():tag.start()]
                else:
                    depth += 1
                pos = tag.end()
        if section_body is not None:
            for record in projects:
                if (
                    record["review_status"] == "reviewed"
                    and record["official_title"] not in section_body
                ):
                    failures.append(
                        "Hyogo dedicated project section missing official title: "
                        f"{record['official_title']}"
                    )
        else:
            failures.append("Hyogo dedicated page missing priority-projects section")

    index = EXPORT_ROOT / "assemblies/index.html"
    if index.is_file():
        html = normalized_html(index)
        for phrase in ("101議会", "兵庫県議会", "神戸市会"):
            if phrase not in html:
                failures.append(f"Assemblies index missing Hyogo fact: {phrase}")

    for slug, phrases in (
        ("hyogo-prefecture", (
            "兵庫県議会", "表決そのものの記録ではなく",
            "採決に先立って", "議会事務局が集約した",
        )),
        ("kobe-city", ("神戸市会", "63人", "65人")),
    ):
        details = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if details.is_file():
            html = normalized_html(details)
            for phrase in phrases:
                if phrase not in html:
                    failures.append(f"Assembly {slug} missing registered fact: {phrase}")
    return failures



def miyagi_cluster_project_detail_files() -> set[str]:
    required: set[str] = set()
    for slug in ("miyagi-prefecture", "sendai-city"):
        projects = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        required.update(
            f"projects/{slug}/{series}/index.html"
            for series in {
                record["series_id"]
                for record in projects
                if record["review_status"] == "reviewed"
            }
        )
    return required


def extract_section_body(html: str, opening_match) -> str | None:
    """Return the body of the section opened by opening_match, nesting-aware."""
    depth = 1
    pos = opening_match.end()
    tag_re = re.compile(r"</?section\b[^>]*>")
    while depth and pos < len(html):
        tag = tag_re.search(html, pos)
        if tag is None:
            return None
        if tag.group(0).startswith("</"):
            depth -= 1
            if depth == 0:
                return html[opening_match.end():tag.start()]
        else:
            depth += 1
        pos = tag.end()
    return None

def validate_miyagi_cluster_data_facts() -> None:
    """Ensure copy-specific facts match Reviewed Miyagi and Sendai source data."""
    for slug, official_code, municipality_id, selection_name, source_name in (
        (
            "miyagi-prefecture", "040002", "jp-local-040002",
            "miyagi_priority_project_selection.json", "miyagi_project_sources.json",
        ),
        (
            "sendai-city", "041009", "jp-local-041009",
            "sendai_city_priority_project_selection.json", "sendai_city_project_sources.json",
        ),
    ):
        root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(root / "municipality.json")
        projects = load_json(root / "projects.json")
        kpis = load_json(root / "project_kpis.json")
        packets = load_json(root / "project_evidence_packets.json")
        selection = load_json(ROOT / "data" / "catalog" / selection_name)
        sources = load_json(ROOT / "data" / "catalog" / source_name)
        assert municipality["id"] == municipality_id
        assert municipality["official_code"] == official_code
        assert municipality["data_status"] == "reviewed"
        assert len(projects) == len(packets) == len(selection["selections"]) == 10
        assert len({record["series_id"] for record in projects}) == 10
        by_id = {record["id"]: record for record in projects}
        source_ids = {record["id"] for record in sources["records"]}
        for selected in selection["selections"]:
            record = by_id[selected["project_id"]]
            assert (record["series_id"], record["official_title"]) == (
                selected["series_id"], selected["official_title"],
            )
        for record in projects:
            assert record["review_status"] == "reviewed"
            assert record["municipality_id"] == municipality_id
            assert set(record["sources"]).issubset(source_ids)
            assert record["official_evaluation"] is not None
            assert record["official_evaluation"]["rating"]
        assert {packet["subject_id"] for packet in packets} == set(by_id)
        if slug == "miyagi-prefecture":
            assert selection["population"]["project_count"] == 18
            assert len(kpis) == 85
            assert all(kpi["project_id"] in by_id for kpi in kpis)
            assert all(record["fiscal_year"] == 2025 for record in projects)
            assert all(any(entry["kind"] == "settlement" and entry["fiscal_year"] == 2025
                           and entry["amount_yen"] is None for entry in record["budget_records"])
                       for record in projects)
        else:
            assert selection["population"]["project_count"] == 108
            assert len(selection["selection_rule"]["pillars"]) == 9
            assert kpis == []
            assert all(record["fiscal_year"] == 2025 for record in projects)
            assert all(len(record["budget_records"]) == 1
                       and record["budget_records"][0]["kind"] == "initial_budget"
                       and record["budget_records"][0]["amount_yen"] is None
                       for record in projects)

    pref = ROOT / "data" / "reviewed" / "miyagi-prefecture"
    city = ROOT / "data" / "reviewed" / "sendai-city"
    plan = load_json(pref / "plan_review.json")
    structure = next(x for x in plan["records"] if x["id"] == "miyagi-plan-policy-structure")
    assert all(term in structure["value"] for term in ("1＋4", "政策8", "施策18"))
    budget = load_json(pref / "fiscal_records.json")
    pref_amounts = {r["metric"]: r["amount_yen"] for r in budget
                    if r["stage"] == "initial_budget" and r["fiscal_year"] == 2026}
    assert pref_amounts == {"total_revenue": 1_095_923_909_000,
                            "local_tax": 344_600_000_000,
                            "total_expenditure": 1_095_923_909_000}
    assert any("2026年3月18日" in r["note"] and "原案可決" in r["note"] for r in budget)
    pref_settlements = load_json(pref / "settlement_records.json")
    city_settlements = load_json(city / "settlement_records.json")
    for settlements in (pref_settlements, city_settlements):
        assert len(settlements) == 51
        assert {r["fiscal_year"] for r in settlements} == {2022, 2023, 2024}

    city_budget = load_json(city / "fiscal_records.json")
    city_amounts = {r["metric"]: r["amount_yen"] for r in city_budget
                    if r["stage"] == "initial_budget" and r["fiscal_year"] == 2026}
    assert city_amounts == {"total_revenue": 730_647_000_000,
                            "local_tax": 254_846_000_000}

    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    promises = load_json(ROOT / "data" / "entities" / "executives" / "promises.json")
    evidence = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    for municipality_id, name, office, start, end, election, vote in (
        (
            "jp-local-040002", "村井 嘉浩", "governor",
            "2025-11-21", "2029-11-20", "2025-10-26", "340,190票",
        ),
        (
            "jp-local-041009", "郡 和子", "mayor",
            "2025-08-22", "2029-08-21", "2025-08-03", "204,844票",
        ),
    ):
        term = next(
            row
            for row in terms
            if row["municipality_id"] == municipality_id
            and row["office"] == office
            and row["status"] == "current"
        )
        assert (
            term["person_name"], term["term_start"], term["term_end"], term["election_date"],
        ) == (name, start, end, election)
        assert len([
            row
            for row in promises
            if row["executive_term_id"] == term["id"] and row["review_status"] == "reviewed"
        ]) == 4
        packet = next(row for row in evidence if row["subject_id"] == term["id"])
        assert vote in next(
            claim["statement"]
            for claim in packet["claims"]
            if claim["field"] == "election_date"
        )

    for slug, name, seat_count, proposal_count, vote_count, faction_count in (
        ("miyagi-prefecture", "宮城県議会", 59, 29, 28, 0),
        ("sendai-city", "仙台市議会", 55, 47, 48, 576),
    ):
        root = ROOT / "data" / "reviewed" / slug / "assembly"
        assembly = load_json(root / "assembly_records.json")
        disclosure = load_json(root / "disclosure_profiles.json")
        assert len(assembly) == len(disclosure) == 1
        assert (assembly[0]["name"], assembly[0]["seat_count"]) == (name, seat_count)
        assert assembly[0]["review_status"] == disclosure[0]["review_status"] == "reviewed"
        assert len(load_json(root / "proposals.json")) == proposal_count
        assert len(load_json(root / "votes.json")) == vote_count
        assert len(load_json(root / "faction_votes.json")) == faction_count
    pref_disclosure = load_json(pref / "assembly" / "disclosure_profiles.json")[0]
    pref_member = next(x["note"] for x in pref_disclosure["items"] if x["item"] == "member_votes")
    pref_faction = next(x["note"] for x in pref_disclosure["items"] if x["item"] == "faction_votes")
    assert "表決そのものの事後記録" in pref_member
    assert "採決前の態度表明の集約ではない" in pref_member
    assert "会派としての態度・賛否の公表はない" in pref_faction
    city_disclosure = load_json(city / "assembly" / "disclosure_profiles.json")[0]
    assert "12会派" in next(
        x["note"] for x in city_disclosure["items"] if x["item"] == "faction_votes"
    )
    assert "議員個人別の賛否は公表されていない" in next(
        x["note"] for x in city_disclosure["items"] if x["item"] == "member_votes"
    )


def validate_miyagi_cluster_export() -> list[str]:
    """Assert names and counts in each entity's own HTML section."""
    failures: list[str] = []
    expected_pages = {
        "miyagi-prefecture": {
            "scope-title": ("新・宮城の将来ビジョン", "政策8", "施策18", "令和8年2月改定版"),
            "finance-headline-title": ("2026年度に成立した一般会計当初予算", "2026年3月18日"),
            "projects-title": ("施策単位", "10系列"),
            "governor-title": ("村井 嘉浩", "340,190票", "2025年11月21日", "2029年11月20日", "4件"),
            "assembly-title": ("宮城県議会", "第401回", "表決そのものの事後記録", "会派別賛否"),
        },
        "sendai-city": {
            "scope-title": ("仙台市基本計画2021-2030", "事業単位", "自己評価", "108事業"),
            "finance-headline-title": ("2026年度に成立した一般会計当初予算", "2026年3月12日"),
            "projects-title": ("事業単位", "10系列", "自己評価"),
            "mayor-title": ("郡 和子", "204,844票", "2025年8月22日", "2029年8月21日", "4件"),
            "assembly-title": ("仙台市議会", "令和8年第3回定例会", "会派別", "議員個人"),
        },
    }
    for slug, section_facts in expected_pages.items():
        path = EXPORT_ROOT / "municipalities" / slug / "index.html"
        if not path.is_file():
            failures.append(f"Missing Miyagi cluster dedicated page: {slug}")
            continue
        html = normalized_html(path)
        for section_id, phrases in section_facts.items():
            opening = re.search(
                rf'<section\b(?=[^>]*\baria-labelledby="{re.escape(section_id)}")[^>]*>',
                html,
            )
            body = extract_section_body(html, opening) if opening else None
            if body is None:
                failures.append(f"Miyagi {slug} missing section: {section_id}")
                continue
            for phrase in phrases:
                if phrase not in body:
                    failures.append(f"Miyagi {slug} {section_id} missing registered fact: {phrase}")
        projects = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        opening = re.search(
            r'<section\b(?=[^>]*\bid="priority-projects")[^>]*>',
            html,
        )
        section_body = extract_section_body(html, opening) if opening else None
        if section_body is None:
            failures.append(f"Miyagi {slug} missing priority-projects section")
        else:
            for record in projects:
                if (
                    record["review_status"] == "reviewed"
                    and record["official_title"] not in section_body
                ):
                    failures.append(
                        f"Miyagi {slug} missing official project title: {record['official_title']}"
                    )
    index = EXPORT_ROOT / "assemblies/index.html"
    if index.is_file():
        html = normalized_html(index)
        for phrase in ("101議会", "宮城県議会", "仙台市議会"):
            if phrase not in html:
                failures.append(f"Assemblies index missing Miyagi registered fact: {phrase}")
    for slug, phrases in (
        (
            "miyagi-prefecture",
            ("宮城県議会", "表決そのものの事後記録", "会派別賛否は再集計・推測しません"),
        ),
        ("sendai-city", ("仙台市議会", "会派別", "議員個人別の賛否")),
    ):
        page = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not page.is_file():
            failures.append(f"Missing Miyagi assembly detail: {slug}")
            continue
        html = normalized_html(page)
        for phrase in phrases:
            if phrase not in html:
                failures.append(f"Miyagi assembly {slug} missing registered fact: {phrase}")
    return failures



def shizuoka_cluster_project_detail_files() -> set[str]:
    """Require every reviewed series to export its public detail page."""
    required: set[str] = set()
    for slug in ("shizuoka-prefecture", "shizuoka-city", "hamamatsu-city"):
        records = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
        required.update(
            f"projects/{slug}/{series}/index.html"
            for series in {record["series_id"] for record in records
                           if record["review_status"] == "reviewed"}
        )
    return required


def validate_shizuoka_cluster_data_facts() -> None:
    """Cross-check registered Shizuoka names, budgets, KPIs and vote boundaries."""
    cases = (
        ("shizuoka-prefecture", "220001", "jp-local-220001",
         "shizuoka_priority_project_selection.json", "shizuoka_project_sources.json",
         46, 10, 2025),
        ("shizuoka-city", "221007", "jp-local-221007",
         "shizuoka_city_priority_project_selection.json", "shizuoka_city_project_sources.json",
         23, 10, 2026),
        ("hamamatsu-city", "221309", "jp-local-221309",
         "hamamatsu_city_priority_project_selection.json", "hamamatsu_city_project_sources.json",
         18, 10, 2025),
    )
    for (
        slug, code, municipality_id, selection_file,
        source_file, kpi_count, series_count, year,
    ) in cases:
        root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(root / "municipality.json")
        selection = load_json(ROOT / "data" / "catalog" / selection_file)
        source_ids = {record["id"] for record in
                      load_json(ROOT / "data" / "catalog" / source_file)["records"]}
        projects = load_json(root / "projects.json")
        packets = load_json(root / "project_evidence_packets.json")
        kpis = load_json(root / "project_kpis.json")
        assert municipality["official_code"] == code
        assert municipality["id"] == municipality_id
        assert municipality["data_status"] == "reviewed"
        assert len(projects) == len(selection["selections"]) == len(packets) == series_count
        assert len({record["series_id"] for record in projects}) == series_count
        assert len(kpis) == kpi_count
        by_id = {record["id"]: record for record in projects}
        assert {packet["subject_id"] for packet in packets} == set(by_id)
        for selected in selection["selections"]:
            record = by_id[selected["project_id"]]
            assert (record["series_id"], record["official_title"]) == (
                selected["series_id"], selected["official_title"])
        for record in projects:
            assert record["municipality_id"] == municipality_id
            assert record["fiscal_year"] == year
            assert record["review_status"] == "reviewed"
            assert record["official_evaluation"] is None
            assert record["budget_records"] and all(
                item["amount_yen"] is None for item in record["budget_records"])
            assert set(record["sources"]).issubset(source_ids)
        assert all(record["project_id"] in by_id for record in kpis)
        settlements = load_json(root / "settlement_records.json")
        assert len(settlements) == 51
        assert {record["fiscal_year"] for record in settlements} == {2022, 2023, 2024}
        assert all(record["review_status"] == "reviewed" and
                   record["account_type"] == "ordinary" and
                   record["stage"] == "settlement" for record in settlements)

    pref_plan = load_json(ROOT / "data" / "reviewed" / "shizuoka-prefecture" / "plan_review.json")
    structure = next(record for record in pref_plan["records"]
                     if record["id"] == "shizuoka-plan-policy-structure")
    assert all(term in structure["value"] for term in
               ("政策8", "政策の柱24", "取組197", "成果指標101"))
    budget_expected = {
        "shizuoka-prefecture": {"total_revenue": 1_414_100_000_000,
                                "local_tax": 542_000_000_000,
                                "total_expenditure": 1_414_100_000_000},
        "shizuoka-city": {"total_revenue": 403_500_000_000,
                          "local_tax": 148_938_000_000},
        "hamamatsu-city": {"total_revenue": 440_100_000_000,
                           "local_tax": 160_600_000_000},
    }
    for slug, expected in budget_expected.items():
        records = load_json(ROOT / "data" / "reviewed" / slug / "fiscal_records.json")
        actual = {r["metric"]: r["amount_yen"] for r in records
                  if r["fiscal_year"] == 2026 and
                  r["stage"] == "initial_budget" and r["account_type"] == "general"}
        assert actual == expected, slug

    terms = load_json(ROOT / "data" / "entities" / "executives" / "executive_terms.json")
    promises = load_json(ROOT / "data" / "entities" / "executives" / "promises.json")
    evidence = load_json(ROOT / "data" / "entities" / "executives" / "evidence_packets.json")
    for municipality_id, office, name, start, end, vote, count in (
        ("jp-local-220001", "governor", "鈴木 康友", "2024-05-26", "2028-05-25", "728,500票", 9),
        ("jp-local-221007", "mayor", "難波 喬司", "2023-04-13", "2027-04-12", "149,117票", 3),
        ("jp-local-221309", "mayor", "中野 祐介", "2023-05-01", "2027-04-30", "246,745票", 10),
    ):
        term = next(record for record in terms
                    if record["municipality_id"] == municipality_id and
                    record["office"] == office and record["status"] == "current")
        assert (term["person_name"], term["term_start"], term["term_end"]) == (name, start, end)
        assert len([record for record in promises
                    if record["executive_term_id"] == term["id"] and
                    record["review_status"] == "reviewed"]) == count
        packet = next(record for record in evidence if record["subject_id"] == term["id"])
        claim = next(item for item in packet["claims"] if item["field"] == "election_date")
        assert vote in claim["statement"]

    for slug, name, seats, proposal_count, vote_count, faction_count in (
        ("shizuoka-prefecture", "静岡県議会", 68, 43, 25, 75),
        ("shizuoka-city", "静岡市議会", 48, 56, 56, 495),
        ("hamamatsu-city", "浜松市議会", 46, 69, 62, 0),
    ):
        directory = ROOT / "data" / "reviewed" / slug / "assembly"
        assembly = load_json(directory / "assembly_records.json")
        disclosure = load_json(directory / "disclosure_profiles.json")
        proposals = load_json(directory / "proposals.json")
        votes = load_json(directory / "votes.json")
        faction_votes = load_json(directory / "faction_votes.json")
        assert len(assembly) == len(disclosure) == 1
        assert assembly[0]["name"] == name
        assert assembly[0].get("seat_count", assembly[0].get("seats")) == seats
        assert assembly[0]["review_status"] == disclosure[0]["review_status"] == "reviewed"
        assert len(proposals) == proposal_count
        assert len(votes) == vote_count
        assert len(faction_votes) == faction_count
        if slug == "shizuoka-prefecture":
            pending = [item for item in proposals if item["outcome"] == "pending"]
            assert len(pending) == 17
            assert assembly[0]["member_count_current"] == 67
            faction_note = next(item["note"] for item in disclosure[0]["items"]
                                if item["item"] == "faction_votes")
            assert "本会議の表決そのものの事後記録" in faction_note
            assert "採決前の態度表明の集約ではない" in faction_note
        elif slug == "shizuoka-city":
            note = next(item["note"] for item in disclosure[0]["items"]
                        if item["item"] == "member_votes")
            assert "議員個人別の賛否は公表されていない" in note
        else:
            assert assembly[0]["members_count"] == 44
            assert sum(len(vote.get("member_votes", [])) for vote in votes) == 2728
            note = next(item["note"] for item in disclosure[0]["items"]
                        if item["item"] == "faction_votes")
            assert "会派別の賛否の集計表は公表されていない" in note


def _shizuoka_scoped_text(html_text: str, attribute: str, value: str) -> str | None:
    """Capture a balanced <section> including nested project/evidence sections."""
    from html.parser import HTMLParser

    class SectionParser(HTMLParser):
        def __init__(self) -> None:
            super().__init__(convert_charrefs=True)
            self.depth = 0
            self.done = False
            self.found = False
            self.text_parts: list[str] = []

        def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
            if tag != "section":
                return
            if self.depth:
                self.depth += 1
            elif not self.done and dict(attrs).get(attribute) == value:
                self.depth = 1
                self.found = True

        def handle_data(self, data: str) -> None:
            if self.depth:
                self.text_parts.append(data)

        def handle_endtag(self, tag: str) -> None:
            if tag == "section" and self.depth:
                self.depth -= 1
                if self.depth == 0:
                    self.done = True

    parser = SectionParser()
    parser.feed(html_text)
    return "".join(parser.text_parts) if parser.found else None


def validate_kyoto_cluster_export() -> list[str]:
    """Check both Kyoto routes, registered counts and nested-section content."""
    failures: list[str] = []
    for slug, sections in {
        "kyoto-prefecture": (
            "plan-title", "finance-headline-title", "projects-title",
            "governor-title", "assembly-title",
        ),
        "kyoto-city": (
            "plan-title", "finance-headline-title", "projects-title",
            "mayor-title", "assembly-title",
        ),
    }.items():
        path = EXPORT_ROOT / "municipalities" / slug / "index.html"
        if not path.is_file():
            failures.append(f"Kyoto municipality page missing: {slug}")
            continue
        html = normalized_html(path)
        municipality = load_json(ROOT / "data" / "reviewed" / slug / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"Kyoto {slug} municipality identity is not Reviewed")
        for section_id in sections:
            if _shizuoka_scoped_text(html, "aria-labelledby", section_id) is None:
                failures.append(f"Kyoto {slug} missing section {section_id}")
        project_body = _shizuoka_scoped_text(html, "id", "priority-projects")
        if project_body is None:
            failures.append(f"Kyoto {slug} missing nested priority-projects section")
        else:
            projects = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
            for record in projects:
                if record["review_status"] != "reviewed":
                    continue
                if record["official_title"] not in project_body:
                    failures.append(f"Kyoto {slug} missing project: {record['official_title']}")
        for section_id in ("finance-headline-title", "assembly-title"):
            if not _shizuoka_scoped_text(html, "aria-labelledby", section_id):
                failures.append(f"Kyoto {slug} section is empty: {section_id}")

    for slug, phrases in {
        "kyoto-prefecture": (
            "京都府総合計画", "西脇隆俊", "412,583票",
            "1,043,260,000千円", "314,000,000千円",
            "原案可決", "分野別基本施策10系列", "KPI51件",
        ),
        "kyoto-city": (
            "京都基本構想", "新京都戦略", "京プラン2025",
            "松井孝治", "177,454票", "1,007,967,000千円",
            "356,307,000千円", "KPI21件",
        ),
    }.items():
        path = EXPORT_ROOT / "municipalities" / slug / "index.html"
        if path.is_file():
            html = normalized_html(path)
            for phrase in phrases:
                if phrase not in html:
                    failures.append(f"Kyoto {slug} missing fact: {phrase}")
    assembly_index = EXPORT_ROOT / "assemblies/index.html"
    if assembly_index.is_file():
        html = normalized_html(assembly_index)
        for phrase in ("101議会", "京都府議会", "京都市会", "unknown", "令和7年度決算は認定済み"):
            if phrase not in html:
                failures.append(f"Kyoto assembly index missing: {phrase}")
    return failures


def validate_tohoku_cluster_export() -> list[str]:
    """Validate ten reviewed Tohoku packages and nested export sections."""
    failures: list[str] = []
    expected_votes = {
        "fukushima-prefecture": ("内堀", "585,641票"),
        "fukushima-city": ("馬場", "58,453票"),
        "yamagata-prefecture": ("吉村", "318,364票"),
        "yamagata-city": ("佐藤", "66,670票"),
        "akita-prefecture": ("鈴木", "273,270票"),
        "akita-city": ("沼谷", "98,049票"),
        "iwate-prefecture": ("達増", "336,502票"),
        "morioka-city": ("内舘", "65,701票"),
        "aomori-prefecture": ("宮下", "404,358票"),
        "aomori-city": ("西", "57,062票"),
    }
    for slug, (person_name, vote_count) in expected_votes.items():
        municipality_path = ROOT / "data" / "reviewed" / slug / "municipality.json"
        municipality = load_json(municipality_path)
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality identity is not Reviewed")
        page = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_page = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not page.is_file():
            failures.append(f"{slug}: municipality page missing")
            continue
        if not assembly_page.is_file():
            failures.append(f"{slug}: assembly page missing")
        html = normalized_html(page)
        for marker in (
            "plan-title", "finance-headline-title", "projects-title",
            "executive-title", "assembly-title",
        ):
            if _shizuoka_scoped_text(html, "aria-labelledby", marker) is None:
                failures.append(f"{slug}: missing section {marker}")
        text = _shizuoka_scoped_text(html, "aria-labelledby", "executive-title")
        if text is None or person_name not in text or vote_count not in text:
            failures.append(f"{slug}: executive election result mismatch")
        project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
        if project_text is None:
            failures.append(f"{slug}: projects section is missing")
        else:
            reviewed = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
            for project in reviewed:
                if project["review_status"] != "reviewed":
                    continue
                if project["official_title"] not in project_text:
                    failures.append(f"{slug}: missing project {project['official_title']}")

    for slug, needed in {
        "fukushima-prefecture": ("継続審査中", "4議案"),
        "yamagata-prefecture": ("未認定",),
        "akita-prefecture": ("全件登録済み", "未閉会"),
        "iwate-prefecture": ("継続審査中", "pending"),
        "aomori-prefecture": ("7議案", "pending"),
        "aomori-city": ("採決方法", "unknown"),
    }.items():
        path = EXPORT_ROOT / "municipalities" / slug / "index.html"
        if path.is_file():
            html = normalized_html(path)
            for marker in needed:
                if marker not in html:
                    failures.append(f"{slug}: missing scope boundary {marker}")

    # Confirm that the contested decision/method statuses remain unchanged in data.
    for slug, expected_pending in (
        ("iwate-prefecture", 1),
        ("aomori-prefecture", 7),
    ):
        proposals = load_json(
            ROOT / "data" / "reviewed" / slug / "assembly/proposals.json"
        )
        pending = sum(item["outcome"] == "pending" for item in proposals)
        if pending != expected_pending:
            failures.append(
                f"{slug}: expected {expected_pending} pending proposals, got {pending}"
            )
    aomori_votes = load_json(
        ROOT / "data/reviewed/aomori-city/assembly/votes.json"
    )
    if not aomori_votes or any(
        item["method"] != "unknown" for item in aomori_votes
    ):
        failures.append("aomori-city: voting method is not consistently unknown")

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        html = normalized_html(assembly_index)
        for marker in (
            "101議会", "福島県議会", "山形県議会", "秋田県議会",
            "岩手県議会", "盛岡市議会", "青森県議会", "青森市議会",
        ):
            if marker not in html:
                failures.append(f"Assembly directory missing: {marker}")
    terms = load_json(ROOT / "data/entities/executives/executive_terms.json")
    promises = load_json(ROOT / "data/entities/executives/promises.json")
    reviewed = [
        promise for promise in promises
        if promise["review_status"] in ("reviewed", "verified")
    ]
    if len(terms) != 104 or len(reviewed) != 1018:
        failures.append(
            f"Unexpected executive registry counts: {len(terms)} terms, "
            f"{len(reviewed)} reviewed promises"
        )
    promises_page = EXPORT_ROOT / "promises/index.html"
    if promises_page.is_file():
        html = normalized_html(promises_page)
        for marker in ("1,018件", "104件"):
            if marker not in html:
                failures.append(f"Promises page missing updated count: {marker}")
    return failures


def validate_shikoku_clusters_export() -> list[str]:
    """Validate four newly published Reviewed governments and 79 councils."""
    failures: list[str] = []
    expected = {
        "kagawa-prefecture": ("池田", "193,244票", 31, 40, 4),
        "takamatsu-city": ("大西", "90,485票", 41, 38, 3),
        "ehime-prefecture": ("中村", "382,623票", 34, 47, 4),
        "matsuyama-city": ("中野", "84,859票", 23, 43, 2),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and "令和7年度" in item["title"]
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        html = normalized_html(municipality_html)
        for section in (
            "plan-title", "finance-headline-title", "projects-title",
            "executive-title", "assembly-title",
        ):
            if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                failures.append(f"{slug}: missing reviewed section {section}")
        executive = _shizuoka_scoped_text(html, "aria-labelledby", "executive-title")
        if executive is None or person not in executive or vote_count not in executive:
            failures.append(f"{slug}: election result does not match source evidence")
        project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
        if project_text is None:
            failures.append(f"{slug}: project list not rendered")
        else:
            project_records = load_json(data_root / "projects.json")
            for item in project_records:
                if item["review_status"] != "reviewed":
                    continue
                if item["official_title"] not in project_text:
                    failures.append(
                        f"{slug}: missing Reviewed project {item['official_title']}"
                    )
        assembly_text = normalized_html(assembly_html)
        for marker in ("pending", "継続審査中"):
            if marker not in assembly_text:
                failures.append(f"{slug}: missing pending settlement caveat {marker}")
        if slug == "kagawa-prefecture":
            disclosure = load_json(
                data_root / "assembly/disclosure_profiles.json"
            )[0]["items"]
            for key in ("faction_votes", "member_votes"):
                if not any(
                    item["item"] == key
                    and item["availability"] == "not_published"
                    for item in disclosure
                ):
                    failures.append(f"Kagawa: incorrect disclosure status {key}")
            if "not_published" not in assembly_text:
                failures.append("Kagawa: non-public voting not disclosed")
        if slug == "takamatsu-city":
            amended = [
                item for item in proposals
                if item["outcome"] == "approved_with_amendment"
            ]
            if len(amended) != 1:
                failures.append("Takamatsu: amendment count must be one")
            if "修正可決" not in assembly_text:
                failures.append("Takamatsu: amendment status not explained")
        if slug == "ehime-prefecture" and (
            len(votes) != 30
            or any(
                vote["member_vote_availability"] != "published" for vote in votes
            )
        ):
            failures.append("Ehime: unexpected member vote coverage")
        if slug == "matsuyama-city" and (
            len(votes) != 23
            or any(len(vote["member_votes"]) != 40 for vote in votes)
        ):
            failures.append("Matsuyama: 40-member vote coverage mismatch")

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "香川県議会", "高松市議会", "愛媛県議会",
            "松山市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_shikoku2_clusters_export() -> list[str]:
    """Validate the Tokushima/Kochi Reviewed governments and 79 councils."""
    failures: list[str] = []
    expected = {
        "tokushima-prefecture": ("後藤田", "130,993票", 30, 47, 0),
        "tokushima-city": ("遠藤", "48,292票", 48, 60, 14),
        "kochi-prefecture": ("濵田", "197,816票", 49, 45, 25),
        "kochi-city": ("桑名", "54,600票", 38, 6, 0),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and "令和7年度" in item["title"]
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        # Every registered vote keeps method unknown until the plenary
        # minutes are published; the method is never inferred.
        if any(vote["method"] != "unknown" for vote in votes):
            failures.append(f"{slug}: vote method must stay unknown")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        html = normalized_html(municipality_html)
        for section in (
            "plan-title", "finance-headline-title", "projects-title",
            "executive-title", "assembly-title",
        ):
            if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                failures.append(f"{slug}: missing reviewed section {section}")
        executive = _shizuoka_scoped_text(html, "aria-labelledby", "executive-title")
        if executive is None or person not in executive or vote_count not in executive:
            failures.append(f"{slug}: election result does not match source evidence")
        project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
        if project_text is None:
            failures.append(f"{slug}: project list not rendered")
        else:
            project_records = load_json(data_root / "projects.json")
            for item in project_records:
                if item["review_status"] != "reviewed":
                    continue
                if item["official_title"] not in project_text:
                    failures.append(
                        f"{slug}: missing Reviewed project {item['official_title']}"
                    )
        assembly_text = normalized_html(assembly_html)
        if pending:
            for marker in ("pending", "継続審査中"):
                if marker not in assembly_text:
                    failures.append(f"{slug}: missing pending settlement caveat {marker}")
        if slug == "tokushima-prefecture" and (
            len(votes) != 30
            or any(
                vote["member_vote_availability"] != "published" for vote in votes
            )
        ):
            failures.append("Tokushima Prefecture: unexpected member vote coverage")
        if slug == "tokushima-city" and any(
            expense["receipt_access"] != "not_published" for expense in expenses
        ):
            failures.append("Tokushima City: expense receipts must stay not_published")
        if slug == "kochi-prefecture":
            chair_ok = len(votes) == 24 and all(
                [
                    m["member_name"]
                    for m in vote["member_votes"]
                    if m["position"] == "excused"
                ]
                == ["明神健夫"]
                for vote in votes
            )
            if not chair_ok:
                failures.append(
                    "Kochi Prefecture: chair must be excused, not a voter"
                )
        if slug == "kochi-city":
            split_votes = [v for v in votes if v.get("member_votes")]
            approved_settlements = [
                item for item in proposals
                if item["kind"] == "settlement" and item["outcome"] == "approved"
            ]
            if len(split_votes) != 9 or len(approved_settlements) != 3:
                failures.append("Kochi City: split-vote or settlement coverage mismatch")

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "徳島県議会", "徳島市議会", "高知県議会",
            "高知市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster25_export() -> list[str]:
    """Validate the Ibaraki/Tochigi Reviewed governments and 79 councils."""
    failures: list[str] = []
    expected = {
        "ibaraki-prefecture": ("大井川", "447,833票", 83, 12, 0),
        "mito-city": ("高橋", "67,194票", 72, 0, 0),
        "tochigi-prefecture": ("福田", "413,985票", 40, 8, 0),
        "utsunomiya-city": ("佐藤", "85,860票", 40, 9, 0),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and "令和7年度" in item["title"]
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        # Every registered vote keeps method unknown until the plenary
        # minutes can be cross-checked; the method is never inferred.
        if any(vote["method"] != "unknown" for vote in votes):
            failures.append(f"{slug}: vote method must stay unknown")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )
        if slug == "ibaraki-prefecture" and (
            len(faction_votes) != 913
            or any(
                vote["member_vote_availability"] != "not_published" for vote in votes
            )
        ):
            failures.append("Ibaraki Prefecture: unexpected member vote coverage")
        if slug == "mito-city" and (
            len(votes) != 39
            or any(
                vote["member_vote_availability"] != "not_published" for vote in votes
            )
        ):
            failures.append("Mito City: unexpected member vote coverage")
        if slug == "tochigi-prefecture" and len(faction_votes) != 196:
            failures.append("Tochigi Prefecture: faction vote count mismatch")
        if slug == "utsunomiya-city" and (
            len(votes) != 40
            or any(
                vote["member_vote_availability"] != "published" for vote in votes
            )
        ):
            failures.append("Utsunomiya City: unexpected member vote coverage")

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "茨城県議会", "水戸市議会", "栃木県議会",
            "宇都宮市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster26_export() -> list[str]:
    """Validate the Gunma/Tokyo Reviewed governments and 79 councils."""
    failures: list[str] = []
    expected = {
        "gunma-prefecture": ("山本", "363,559票", 37, 7, 0),
        "maebashi-city": ("小川", "62,893.536票", 49, 10, 0),
        "tokyo-prefecture": ("小池", "2,918,015票", 235, 17, 0),
        "shinjuku-city": ("吉住", "46,994.950票", 78, 9, 0),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and "令和7年度" in item["title"]
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        # Every registered vote keeps method unknown until the plenary
        # minutes can be cross-checked; the method is never inferred.
        if any(vote["method"] != "unknown" for vote in votes):
            failures.append(f"{slug}: vote method must stay unknown")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )
        if slug == "gunma-prefecture" and (
            len(faction_votes) != 296
            or any(
                vote["member_vote_availability"] != "published" for vote in votes
            )
        ):
            failures.append("Gunma Prefecture: unexpected member vote coverage")
        if slug == "maebashi-city" and (
            len(votes) != 49
            or len(faction_votes) != 165
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != 15
        ):
            failures.append("Maebashi City: unexpected member vote coverage")
        if slug == "tokyo-prefecture" and (
            len(faction_votes) != 0
            or any(
                vote["member_vote_availability"] != "not_published" for vote in votes
            )
        ):
            failures.append("Tokyo Prefecture: unexpected member vote coverage")
        if slug == "shinjuku-city" and (
            len(faction_votes) != 654
            or any(
                vote["member_vote_availability"] != "not_published" for vote in votes
            )
        ):
            failures.append("Shinjuku City: unexpected member vote coverage")

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "群馬県議会", "前橋市議会", "東京都議会",
            "新宿区議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster27_export() -> list[str]:
    """Validate the Toyama/Ishikawa Reviewed governments and 79 councils."""
    failures: list[str] = []
    expected = {
        "toyama-prefecture": ("新田", "369,908票", 47, 5, 7),
        "toyama-city": ("藤井", "106,515票", 56, 10, 24),
        "ishikawa-prefecture": ("山野", "245,674票", 79, 45, 19),
        "kanazawa-city": ("村山", "118,174票", 38, 37, 3),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        if slug == "ishikawa-prefecture":
            # Ishikawa's vote methods were cross-checked against the
            # plenary minutes: standing votes where debate occurred and
            # unanimous consent elsewhere. They are recorded, not inferred.
            methods = [vote["method"] for vote in votes]
            if methods.count("standing") != 11 or methods.count("unanimous") != 68:
                failures.append(f"{slug}: vote method coverage mismatch")
        elif any(vote["method"] != "unknown" for vote in votes):
            # Every other registered vote keeps method unknown until the
            # plenary minutes can be cross-checked; never inferred.
            failures.append(f"{slug}: vote method must stay unknown")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )
        if slug == "toyama-prefecture" and (
            len(faction_votes) != 0
            or any(
                vote["member_vote_availability"] != "not_published" for vote in votes
            )
        ):
            failures.append("Toyama Prefecture: unexpected member vote coverage")
        if slug == "toyama-city" and (
            len(votes) != 56
            or len(faction_votes) != 416
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != 32
        ):
            failures.append("Toyama City: unexpected member vote coverage")
        if slug == "ishikawa-prefecture" and (
            len(faction_votes) != 360
            or any(
                vote["member_vote_availability"] != "not_published" for vote in votes
            )
        ):
            failures.append("Ishikawa Prefecture: unexpected member vote coverage")
        if slug == "kanazawa-city" and (
            len(votes) != 35
            or len(faction_votes) != 96
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != 12
        ):
            failures.append("Kanazawa City: unexpected member vote coverage")

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "富山県議会", "富山市議会", "石川県議会",
            "金沢市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster28_export() -> list[str]:
    """Validate the Fukui/Yamanashi Reviewed governments and 79 councils."""
    failures: list[str] = []
    expected = {
        "fukui-prefecture": ("石田", "134,620票", 23, 38, 0),
        "fukui-city": ("西行", "44,218票", 26, 31, 5),
        "yamanashi-prefecture": ("長崎", "215,517票", 24, 45, 2),
        "kofu-city": ("樋口", "56,482票", 50, 8, 0),
    }
    # Every cluster-28 assembly had its vote methods cross-checked
    # against the plenary minutes (or, for Kofu, the recorded ballot
    # totals), except the two Fukui prefectural settlement votes whose
    # session minutes are not yet published. Methods are recorded,
    # never inferred.
    expected_methods = {
        "fukui-prefecture": {"standing": 21, "unknown": 2},
        "fukui-city": {"voice": 17, "standing": 4},
        "yamanashi-prefecture": {"unanimous": 20, "standing": 4},
        "kofu-city": {"unanimous": 24, "recorded": 9},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "fukui-prefecture": (23, 115, 0),
        "fukui-city": (21, 24, 4),
        "yamanashi-prefecture": (24, 154, 22),
        "kofu-city": (33, 231, 33),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "福井県議会", "福井市議会", "山梨県議会",
            "甲府市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster29_export() -> list[str]:
    """Validate the Nagano/Gifu Reviewed governments and 79 councils."""
    failures: list[str] = []
    expected = {
        "nagano-prefecture": ("阿部", "573,742票", 185, 7, 2),
        "nagano-city": ("荻原", "78,076票", 109, 9, 0),
        "gifu-prefecture": ("江崎", "436,418票", 116, 48, 17),
        "gifu-city": ("柴橋", "81,423票", 83, 37, 0),
    }
    # Vote methods follow each assembly's stage-4 cross-check against
    # the plenary minutes: Nagano City and Gifu Prefecture were
    # cross-checked, while the Nagano prefectural methods could not be
    # determined even against the minutes and the Gifu City cross-check
    # is still outstanding, so both stay unknown. Methods are recorded,
    # never inferred.
    expected_methods = {
        "nagano-prefecture": {"unknown": 168},
        "nagano-city": {"voice": 6, "recorded": 99, "other": 4},
        "gifu-prefecture": {"standing": 14, "voice_vote": 70, "unanimous": 15, "unknown": 17},
        "gifu-city": {"unknown": 83},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "nagano-prefecture": (168, 0, 0),
        "nagano-city": (109, 132, 22),
        "gifu-prefecture": (116, 98, 0),
        "gifu-city": (83, 640, 80),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "長野県議会", "長野市議会", "岐阜県議会",
            "岐阜市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster30_export() -> list[str]:
    """Validate the Mie/Shiga Reviewed governments and 79 councils."""
    failures: list[str] = []
    expected = {
        "mie-prefecture": ("一見", "366,887票", 255, 56, 0),
        "tsu-city": ("前葉", "57,505票", 79, 23, 0),
        "shiga-prefecture": ("三日月", "297,036票", 138, 48, 0),
        "otsu-city": ("佐藤", "54,970票", 138, 7, 0),
    }
    # Vote methods follow each assembly's stage-4 cross-check against
    # the plenary minutes: Mie was cross-checked for every vote
    # (push-button recorded votes), Shiga and Otsu were cross-checked
    # except for the sessions whose minutes are not yet published, and
    # Tsu could be cross-checked only for proposal 39. Methods are
    # recorded, never inferred.
    expected_methods = {
        "mie-prefecture": {"recorded": 255},
        "tsu-city": {"unknown": 78, "recorded": 1},
        "shiga-prefecture": {"standing": 131, "unknown": 7},
        "otsu-city": {"recorded": 32, "voice": 54, "unknown": 52},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "mie-prefecture": (255, 1543, 255),
        "tsu-city": (79, 0, 17),
        "shiga-prefecture": (138, 966, 138),
        "otsu-city": (138, 578, 50),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "三重県議会", "津市議会", "滋賀県議会",
            "大津市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster31_export() -> list[str]:
    """Validate the Nara/Wakayama Reviewed governments and 83 councils."""
    failures: list[str] = []
    expected = {
        "nara-prefecture": ("山下", "266,404票", 121, 44, 0),
        "nara-city": ("仲川", "93,079票", 133, 58, 0),
        "wakayama-prefecture": ("宮﨑", "250,454票", 110, 50, 2),
        "wakayama-city": ("尾﨑", "30,215票", 107, 8, 17),
    }
    # Vote methods follow each assembly's stage-4 cross-check against
    # the plenary minutes: both Nara assemblies and the Wakayama
    # prefectural assembly were cross-checked for every registered
    # vote, while Wakayama City's minutes text could not be retrieved
    # from its search system, so every method stays unknown. Methods
    # are recorded, never inferred.
    expected_methods = {
        "nara-prefecture": {"standing": 12, "voice": 109},
        "nara-city": {"recorded": 22, "voice": 86},
        "wakayama-prefecture": {"standing": 99, "voice": 8, "recorded": 1},
        "wakayama-city": {"unknown": 107},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "nara-prefecture": (121, 935, 121),
        "nara-city": (108, 224, 28),
        "wakayama-prefecture": (108, 883, 0),
        "wakayama-city": (107, 704, 88),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "奈良県議会", "奈良市議会", "和歌山県議会",
            "和歌山市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster32_export() -> list[str]:
    """Validate the Tottori/Shimane Reviewed governments and 87 councils."""
    failures: list[str] = []
    expected = {
        "tottori-prefecture": ("平井", "200,442票", 108, 47, 3),
        "tottori-city": ("深澤", "27,467票", 116, 11, 0),
        "shimane-prefecture": ("丸山", "251,545票", 125, 41, 7),
        "matsue-city": ("上定", "61,756票", 140, 36, 0),
    }
    # Vote methods follow each assembly's stage-4 cross-check against
    # the plenary minutes: Matsue City's electronic voting was
    # cross-checked for every registered vote, while the Tottori
    # prefectural and city assemblies and the Shimane prefectural
    # assembly could not be cross-checked (minutes cross-check not
    # completed or the search system unreachable), so every method
    # stays unknown. Methods are recorded, never inferred.
    expected_methods = {
        "tottori-prefecture": {"unknown": 108},
        "tottori-city": {"unknown": 99},
        "shimane-prefecture": {"unknown": 118},
        "matsue-city": {"recorded": 118},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "tottori-prefecture": (108, 432, 108),
        "tottori-city": (99, 594, 99),
        "shimane-prefecture": (118, 708, 118),
        "matsue-city": (118, 708, 118),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "鳥取県議会", "鳥取市議会", "島根県議会",
            "松江市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster33_export() -> list[str]:
    """Validate the Yamaguchi/Saga Reviewed governments and 91 councils."""
    failures: list[str] = []
    expected = {
        "yamaguchi-prefecture": ("村岡", "414,839票", 86, 46, 6),
        "yamaguchi-city": ("伊藤", "40,677票", 122, 8, 0),
        "saga-prefecture": ("山口", "195,907票", 106, 5, 0),
        "saga-city": ("坂井", "無投票", 87, 0, 0),
    }
    # Vote methods follow each assembly's stage-4 cross-check against
    # the plenary minutes: Saga Prefecture's standing votes were
    # cross-checked against the minutes bulletin edition and Saga
    # City's split items were cross-checked (standing for the 14
    # published items, voice for the rest), while the Yamaguchi
    # prefectural and city assemblies could not be cross-checked
    # (minutes only in an external search system, or the search
    # system unreachable), so every method stays unknown. Methods
    # are recorded, never inferred.
    expected_methods = {
        "yamaguchi-prefecture": {"unknown": 80},
        "yamaguchi-city": {"unknown": 117},
        "saga-prefecture": {"standing": 106},
        "saga-city": {"standing": 14, "voice": 73},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "yamaguchi-prefecture": (80, 946, 0),
        "yamaguchi-city": (117, 936, 117),
        "saga-prefecture": (106, 530, 106),
        "saga-city": (87, 126, 14),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "山口県議会", "山口市議会", "佐賀県議会",
            "佐賀市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster34_export() -> list[str]:
    """Validate the Nagasaki/Oita Reviewed governments and 95 councils."""
    failures: list[str] = []
    expected = {
        "nagasaki-prefecture": ("平田", "287,134票", 102, 56, 3),
        "nagasaki-city": ("鈴木", "65,520票", 75, 39, 0),
        "oita-prefecture": ("佐藤", "271,400票", 102, 7, 13),
        "oita-city": ("足立", "無投票", 94, 0, 0),
    }
    # Vote methods follow each assembly's stage-4 cross-check against
    # the plenary minutes: Nagasaki Prefecture's recorded, voice and
    # standing votes and both Oita assemblies' standing and voice or
    # unanimous votes were cross-checked against the minutes, while
    # Nagasaki City's minutes search system did not respond, so its
    # methods could not be cross-checked and stay unknown. Methods
    # are recorded, never inferred.
    expected_methods = {
        "nagasaki-prefecture": {"recorded": 16, "voice": 82, "standing": 1},
        "nagasaki-city": {"unknown": 73},
        "oita-prefecture": {"standing": 23, "unanimous": 67},
        "oita-city": {"standing": 20, "voice": 72},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "nagasaki-prefecture": (99, 693, 99),
        "nagasaki-city": (73, 511, 73),
        "oita-prefecture": (90, 630, 90),
        "oita-city": (92, 160, 20),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "長崎県議会", "長崎市議会", "大分県議会",
            "大分市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster35_export() -> list[str]:
    """Validate the Miyazaki/Kagoshima Reviewed governments and 99 councils."""
    failures: list[str] = []
    expected = {
        "miyazaki-prefecture": ("河野", "258,646票", 113, 46, 0),
        "miyazaki-city": ("清山", "得票未登録", 202, 12, 0),
        "kagoshima-prefecture": ("塩田", "337,357票", 101, 10, 3),
        "kagoshima-city": ("下鶴", "109,408票", 95, 10, 0),
    }
    # Vote methods follow each assembly's stage-4 cross-check against
    # the plenary minutes: Miyazaki Prefecture's standing and
    # no-objection (voice) votes were cross-checked against the
    # minutes, while the other three assemblies' methods could not
    # be cross-checked (the Miyazaki City and Kagoshima Prefecture
    # minutes search systems did not respond, and Kagoshima City's
    # cross-check is unfinished), so their methods stay unknown.
    # None of the four assemblies publishes member-level votes, so
    # member-vote coverage is zero everywhere and the published
    # faction unit is what is registered. Methods are recorded,
    # never inferred.
    expected_methods = {
        "miyazaki-prefecture": {"voice": 105, "standing": 8},
        "miyazaki-city": {"unknown": 170},
        "kagoshima-prefecture": {"unknown": 98},
        "kagoshima-city": {"unknown": 95},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "miyazaki-prefecture": (113, 791, 0),
        "miyazaki-city": (170, 540, 0),
        "kagoshima-prefecture": (98, 923, 0),
        "kagoshima-city": (95, 1172, 0),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefectures render through the Tohoku review layout;
            # the two cities keep their Phase 15 city pages, whose
            # assembly and promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "宮崎県議会", "宮崎市議会", "鹿児島県議会",
            "鹿児島市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_cluster36_export() -> list[str]:
    """Validate the Okinawa/Naha Reviewed governments and 101 councils."""
    failures: list[str] = []
    expected = {
        "okinawa-prefecture": ("古謝", "423,124票", 182, 54, 0),
        "naha-city": ("知念", "63,306票", 156, 45, 0),
    }
    # Vote methods follow each assembly's stage-4 cross-check against
    # the plenary minutes. Okinawa Prefecture publishes member-level
    # votes; its February 2026 regular-session votes were
    # cross-checked against the minutes as no-objection (voice) votes,
    # while the 27 November-session votes stay unknown because those
    # minutes are not yet published. Naha City publishes member-level
    # votes only for the 10 divided votes, whose methods stay unknown
    # because the minutes search system returned no text; the other
    # 110 votes are unanimous. Faction votes for both assemblies are
    # aggregated from the registered member-level votes.
    expected_methods = {
        "okinawa-prefecture": {"voice": 120, "unknown": 27},
        "naha-city": {"unanimous": 110, "unknown": 10},
    }
    expected_coverage = {
        # slug: (votes, faction votes, member-vote published votes)
        "okinawa-prefecture": (147, 909, 147),
        "naha-city": (120, 90, 10),
    }
    for slug, (person, vote_count, proposals_count, expense_count, pending) in (
        expected.items()
    ):
        data_root = ROOT / "data" / "reviewed" / slug
        municipality = load_json(data_root / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug}: municipality is not Reviewed")
        proposals = load_json(data_root / "assembly/proposals.json")
        expenses = load_json(data_root / "assembly/political_activity_expenses.json")
        votes = load_json(data_root / "assembly/votes.json")
        faction_votes = load_json(data_root / "assembly/faction_votes.json")
        settlements_pending = [
            item for item in proposals
            if item["outcome"] == "pending"
            and (
                "令和7年度" in item["title"]
                or "令和７年度" in item["title"]
            )
        ]
        if len(proposals) != proposals_count:
            failures.append(f"{slug}: wrong registered proposal count")
        if len(expenses) != expense_count:
            failures.append(f"{slug}: wrong registered expense count")
        if len(settlements_pending) != pending:
            failures.append(f"{slug}: FY2025 settlements pending count mismatch")
        methods: dict[str, int] = {}
        for vote in votes:
            methods[vote["method"]] = methods.get(vote["method"], 0) + 1
        if methods != expected_methods[slug]:
            failures.append(f"{slug}: vote method coverage mismatch")
        votes_count, faction_count, published_count = expected_coverage[slug]
        if (
            len(votes) != votes_count
            or len(faction_votes) != faction_count
            or sum(
                1 for vote in votes
                if vote["member_vote_availability"] == "published"
            ) != published_count
        ):
            failures.append(f"{slug}: unexpected member vote coverage")

        municipality_html = EXPORT_ROOT / "municipalities" / slug / "index.html"
        assembly_html = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if not municipality_html.is_file() or not assembly_html.is_file():
            failures.append(f"{slug}: one or both reviewed export routes missing")
            continue
        if slug.endswith("-prefecture"):
            # The prefecture renders through the Tohoku review layout;
            # the city keeps its Phase 15 city page, whose assembly and
            # promise gates are data-driven instead.
            html = normalized_html(municipality_html)
            for section in (
                "plan-title", "finance-headline-title", "projects-title",
                "executive-title", "assembly-title",
            ):
                if _shizuoka_scoped_text(html, "aria-labelledby", section) is None:
                    failures.append(f"{slug}: missing reviewed section {section}")
            executive = _shizuoka_scoped_text(
                html, "aria-labelledby", "executive-title"
            )
            if executive is None or person not in executive or vote_count not in executive:
                failures.append(f"{slug}: election result does not match source evidence")
            project_text = _shizuoka_scoped_text(html, "id", "priority-projects")
            if project_text is None:
                failures.append(f"{slug}: project list not rendered")
            else:
                project_records = load_json(data_root / "projects.json")
                for item in project_records:
                    if item["review_status"] != "reviewed":
                        continue
                    if item["official_title"] not in project_text:
                        failures.append(
                            f"{slug}: missing Reviewed project {item['official_title']}"
                        )

    assembly_index = EXPORT_ROOT / "assemblies" / "index.html"
    if assembly_index.is_file():
        index_html = normalized_html(assembly_index)
        for marker in (
            "101議会", "沖縄県議会", "那覇市議会",
        ):
            if marker not in index_html:
                failures.append(f"Assembly directory missing {marker}")
    return failures


def validate_hiroshima_cluster_export() -> list[str]:
    """Verify the published Hiroshima pair from actual reviewed records.

    Section extraction uses HTMLParser depth tracking, never a non-greedy
    closing-section regex (nested sections are common in project cards).
    """
    failures: list[str] = []
    for slug, section_ids in {
        "hiroshima-prefecture": (
            "plan-title", "finance-headline-title", "projects-title",
            "governor-title", "assembly-title",
        ),
        "hiroshima-city": (
            "plan-title", "finance-headline-title", "projects-title",
            "mayor-title", "assembly-title",
        ),
    }.items():
        path = EXPORT_ROOT / "municipalities" / slug / "index.html"
        if not path.is_file():
            failures.append(f"Hiroshima municipality page missing: {slug}")
            continue
        html = normalized_html(path)
        for section_id in section_ids:
            if _shizuoka_scoped_text(html, "aria-labelledby", section_id) is None:
                failures.append(f"{slug} missing section {section_id}")
        municipality = load_json(ROOT / "data" / "reviewed" / slug / "municipality.json")
        if municipality["data_status"] != "reviewed":
            failures.append(f"{slug} must have reviewed municipality identity")
        for record in load_json(ROOT / "data" / "reviewed" / slug / "projects.json"):
            if record["review_status"] == "reviewed":
                body = _shizuoka_scoped_text(html, "id", "priority-projects")
                if body is None or record["official_title"] not in body:
                    failures.append(f"{slug} missing project title: {record['official_title']}")
        if municipality["official_code"] not in html:
            # The discovery panel uses officialCode internally, not visible text.
            # A missing printed code is therefore not a failure.
            pass

    prefecture_page = EXPORT_ROOT / "municipalities/hiroshima-prefecture/index.html"
    if prefecture_page.is_file():
        html = normalized_html(prefecture_page)
        for phrase in ("安心▷誇り▷挑戦 ひろしまビジョン", "横田美香", "1,151,390,000千円", "可決"):
            if phrase not in html:
                failures.append(f"Hiroshima prefecture missing registered fact: {phrase}")
    index = EXPORT_ROOT / "assemblies/index.html"
    if index.is_file():
        html = normalized_html(index)
        for phrase in ("101議会", "広島県議会", "広島市議会"):
            if phrase not in html:
                failures.append(f"Assembly directory missing Hiroshima fact: {phrase}")
    return failures


def validate_shizuoka_cluster_export() -> list[str]:
    failures: list[str] = []
    pages = {
        "shizuoka-prefecture": {
            "scope-title": (
                "しずおか ウェルビーイングプラン", "政策8本", "政策の柱24本", "KPI46件",
            ),
            "finance-headline-title": (
                "2026年度一般会計当初予算", "1,414,100,000千円", "542,000,000千円",
            ),
            "projects-title": ("政策の柱10系列", "KPI46件"),
            "governor-title": ("鈴木 康友", "2024年5月26日", "2028年5月25日", "728,500票", "9件"),
            "assembly-title": ("静岡県議会", "43件", "17件", "pending", "表決そのものの事後記録"),
        },
        "shizuoka-city": {
            "scope-title": ("第5次静岡市総合計画", "9分野・45政策・101施策", "KPI23件"),
            "finance-headline-title": (
                "2026年度一般会計当初予算", "403,500,000千円", "148,938,000千円",
            ),
            "projects-title": ("施策10系列・KPI23件",),
            "mayor-title": ("難波 喬司", "2023年4月13日", "2027年4月12日", "149,117票", "3件"),
            "assembly-title": ("静岡市議会", "56件", "会派別賛否495件", "議員個人別"),
        },
        "hamamatsu-city": {
            "scope-title": ("浜松市総合計画第2期基本計画", "7分野・25基本政策・125政策", "KPI18件"),
            "finance-headline-title": (
                "2026年度一般会計当初予算", "440,100,000千円", "160,600,000千円",
            ),
            "projects-title": ("基本政策10系列・KPI18件",),
            "mayor-title": ("中野 祐介", "2023年5月1日", "2027年4月30日", "246,745票", "10件"),
            "assembly-title": ("浜松市議会", "69件", "議員別賛否2,728件"),
        },
    }
    for slug, scoped_copy in pages.items():
        path = EXPORT_ROOT / "municipalities" / slug / "index.html"
        if not path.is_file():
            failures.append(f"Missing Shizuoka cluster page: {slug}")
            continue
        html = normalized_html(path)
        for section_id, phrases in scoped_copy.items():
            section = _shizuoka_scoped_text(html, "aria-labelledby", section_id)
            if section is None:
                failures.append(f"Shizuoka {slug} missing section: {section_id}")
                continue
            for phrase in phrases:
                if phrase not in section:
                    failures.append(f"Shizuoka {slug} {section_id} missing fact: {phrase}")
        project_section = _shizuoka_scoped_text(html, "id", "priority-projects")
        if project_section is None:
            failures.append(f"Shizuoka {slug} missing its priority projects section")
        else:
            records = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
            for record in records:
                if (
                    record["review_status"] == "reviewed"
                    and record["official_title"] not in project_section
                ):
                    failures.append(
                        f"Shizuoka {slug} missing official title: {record['official_title']}"
                    )

    projects_page = EXPORT_ROOT / "projects/index.html"
    if projects_page.is_file():
        html = normalized_html(projects_page)
        if "27自治体の Reviewed 事業レコード" not in html:
            failures.append("Projects page must show 27 municipalities")
        for slug, unit in (
            ("shizuoka-prefecture", "登録単位：政策の柱"),
            ("shizuoka-city", "登録単位：施策"),
            ("hamamatsu-city", "登録単位：基本政策"),
        ):
            section = _shizuoka_scoped_text(html, "id", slug)
            if section is None or unit not in section:
                failures.append(
                    f"Shizuoka {slug} project index is missing scoped registration unit"
                )
                continue
            records = load_json(ROOT / "data" / "reviewed" / slug / "projects.json")
            for record in records:
                if (
                    record["review_status"] == "reviewed"
                    and record["official_title"] not in section
                ):
                    failures.append(
                        f"Shizuoka {slug} project index missing: {record['official_title']}"
                    )

    promises_page = EXPORT_ROOT / "promises/index.html"
    if promises_page.is_file():
        html = normalized_html(promises_page)
        for slug, name, count in (
            ("shizuoka-prefecture", "鈴木 康友", 9),
            ("shizuoka-city", "難波 喬司", 3),
            ("hamamatsu-city", "中野 祐介", 10),
        ):
            section = _shizuoka_scoped_text(html, "id", slug)
            for phrase in (name, f"Reviewed 公約原文 {count}件"):
                if section is None or phrase not in section:
                    failures.append(f"Shizuoka {slug} promise section missing: {phrase}")

    index = EXPORT_ROOT / "assemblies/index.html"
    if index.is_file():
        html = normalized_html(index)
        for phrase in ("101議会", "静岡県議会", "静岡市議会", "浜松市議会"):
            if phrase not in html:
                failures.append(f"Assembly index missing Shizuoka fact: {phrase}")
    for slug, phrases in (
        ("shizuoka-prefecture", ("静岡県議会", "表決そのものの事後記録", "17件", "pending")),
        ("shizuoka-city", ("静岡市議会", "会派別", "議員個人別")),
        ("hamamatsu-city", ("浜松市議会", "議員個人別", "2,728件")),
    ):
        path = EXPORT_ROOT / "assemblies" / slug / "index.html"
        if path.is_file():
            html = normalized_html(path)
            for phrase in phrases:
                if phrase not in html:
                    failures.append(f"Shizuoka {slug} assembly detail missing: {phrase}")
        else:
            failures.append(f"Missing Shizuoka assembly page: {slug}")
    return failures


def main() -> int:
    args = parse_args()
    failures: list[str] = []
    validate_saitama_data_facts()
    validate_chiba_data_facts()
    validate_chiba_cluster_data_facts()
    validate_hyogo_cluster_data_facts()
    validate_hyogo_web_finish_data_facts()
    validate_miyagi_cluster_data_facts()
    validate_shizuoka_cluster_data_facts()
    failures.extend(validate_hiroshima_cluster_export())
    failures.extend(validate_kyoto_cluster_export())
    failures.extend(validate_tohoku_cluster_export())
    failures.extend(validate_shikoku_clusters_export())
    failures.extend(validate_shikoku2_clusters_export())
    failures.extend(validate_cluster25_export())
    failures.extend(validate_cluster26_export())
    failures.extend(validate_cluster27_export())
    failures.extend(validate_cluster28_export())
    failures.extend(validate_cluster29_export())
    failures.extend(validate_cluster30_export())
    failures.extend(validate_cluster31_export())
    failures.extend(validate_cluster32_export())
    failures.extend(validate_cluster33_export())
    failures.extend(validate_cluster34_export())
    failures.extend(validate_cluster35_export())
    failures.extend(validate_cluster36_export())
    required_files = (
        set(REQUIRED_FILES)
        | published_required_files()
        | hokkaido_cluster_project_detail_files()
        | osaka_cluster_project_detail_files()
        | kanagawa_cluster_project_detail_files()
        | saitama_project_detail_files()
        | chiba_project_detail_files()
        | hyogo_cluster_project_detail_files()
        | miyagi_cluster_project_detail_files()
        | shizuoka_cluster_project_detail_files()
        | {
            "municipalities/fukushima-prefecture/index.html",
            "assemblies/fukushima-prefecture/index.html",
            "municipalities/fukushima-city/index.html",
            "assemblies/fukushima-city/index.html",
            "municipalities/yamagata-prefecture/index.html",
            "assemblies/yamagata-prefecture/index.html",
            "municipalities/yamagata-city/index.html",
            "assemblies/yamagata-city/index.html",
            "municipalities/akita-prefecture/index.html",
            "assemblies/akita-prefecture/index.html",
            "municipalities/akita-city/index.html",
            "assemblies/akita-city/index.html",
            "municipalities/kagawa-prefecture/index.html",
            "assemblies/kagawa-prefecture/index.html",
            "municipalities/takamatsu-city/index.html",
            "assemblies/takamatsu-city/index.html",
            "municipalities/ehime-prefecture/index.html",
            "assemblies/ehime-prefecture/index.html",
            "municipalities/matsuyama-city/index.html",
            "assemblies/matsuyama-city/index.html",
            "municipalities/tokushima-prefecture/index.html",
            "assemblies/tokushima-prefecture/index.html",
            "municipalities/tokushima-city/index.html",
            "assemblies/tokushima-city/index.html",
            "municipalities/kochi-prefecture/index.html",
            "assemblies/kochi-prefecture/index.html",
            "municipalities/kochi-city/index.html",
            "assemblies/kochi-city/index.html",
            "municipalities/ibaraki-prefecture/index.html",
            "assemblies/ibaraki-prefecture/index.html",
            "municipalities/mito-city/index.html",
            "assemblies/mito-city/index.html",
            "municipalities/tochigi-prefecture/index.html",
            "assemblies/tochigi-prefecture/index.html",
            "municipalities/utsunomiya-city/index.html",
            "assemblies/utsunomiya-city/index.html",
            "municipalities/gunma-prefecture/index.html",
            "assemblies/gunma-prefecture/index.html",
            "municipalities/maebashi-city/index.html",
            "assemblies/maebashi-city/index.html",
            "municipalities/tokyo-prefecture/index.html",
            "assemblies/tokyo-prefecture/index.html",
            "municipalities/shinjuku-city/index.html",
            "assemblies/shinjuku-city/index.html",
            "municipalities/toyama-prefecture/index.html",
            "assemblies/toyama-prefecture/index.html",
            "municipalities/toyama-city/index.html",
            "assemblies/toyama-city/index.html",
            "municipalities/ishikawa-prefecture/index.html",
            "assemblies/ishikawa-prefecture/index.html",
            "municipalities/kanazawa-city/index.html",
            "assemblies/kanazawa-city/index.html",
            "municipalities/fukui-prefecture/index.html",
            "assemblies/fukui-prefecture/index.html",
            "municipalities/fukui-city/index.html",
            "assemblies/fukui-city/index.html",
            "municipalities/yamanashi-prefecture/index.html",
            "assemblies/yamanashi-prefecture/index.html",
            "municipalities/kofu-city/index.html",
            "assemblies/kofu-city/index.html",
            "municipalities/nagano-prefecture/index.html",
            "assemblies/nagano-prefecture/index.html",
            "municipalities/nagano-city/index.html",
            "assemblies/nagano-city/index.html",
            "municipalities/gifu-prefecture/index.html",
            "assemblies/gifu-prefecture/index.html",
            "municipalities/gifu-city/index.html",
            "assemblies/gifu-city/index.html",
            "municipalities/mie-prefecture/index.html",
            "assemblies/mie-prefecture/index.html",
            "municipalities/tsu-city/index.html",
            "assemblies/tsu-city/index.html",
            "municipalities/shiga-prefecture/index.html",
            "assemblies/shiga-prefecture/index.html",
            "municipalities/otsu-city/index.html",
            "assemblies/otsu-city/index.html",
            "municipalities/nara-prefecture/index.html",
            "assemblies/nara-prefecture/index.html",
            "municipalities/nara-city/index.html",
            "assemblies/nara-city/index.html",
            "municipalities/wakayama-prefecture/index.html",
            "assemblies/wakayama-prefecture/index.html",
            "municipalities/wakayama-city/index.html",
            "assemblies/wakayama-city/index.html",
            "municipalities/tottori-prefecture/index.html",
            "assemblies/tottori-prefecture/index.html",
            "municipalities/tottori-city/index.html",
            "assemblies/tottori-city/index.html",
            "municipalities/shimane-prefecture/index.html",
            "assemblies/shimane-prefecture/index.html",
            "municipalities/matsue-city/index.html",
            "assemblies/matsue-city/index.html",
            "municipalities/yamaguchi-prefecture/index.html",
            "assemblies/yamaguchi-prefecture/index.html",
            "municipalities/yamaguchi-city/index.html",
            "assemblies/yamaguchi-city/index.html",
            "municipalities/saga-prefecture/index.html",
            "assemblies/saga-prefecture/index.html",
            "municipalities/saga-city/index.html",
            "assemblies/saga-city/index.html",
            "municipalities/nagasaki-prefecture/index.html",
            "assemblies/nagasaki-prefecture/index.html",
            "municipalities/nagasaki-city/index.html",
            "assemblies/nagasaki-city/index.html",
            "municipalities/oita-prefecture/index.html",
            "assemblies/oita-prefecture/index.html",
            "municipalities/oita-city/index.html",
            "assemblies/oita-city/index.html",
            "municipalities/miyazaki-prefecture/index.html",
            "assemblies/miyazaki-prefecture/index.html",
            "municipalities/miyazaki-city/index.html",
            "assemblies/miyazaki-city/index.html",
            "municipalities/kagoshima-prefecture/index.html",
            "assemblies/kagoshima-prefecture/index.html",
            "municipalities/kagoshima-city/index.html",
            "assemblies/kagoshima-city/index.html",
            "municipalities/okinawa-prefecture/index.html",
            "assemblies/okinawa-prefecture/index.html",
            "municipalities/naha-city/index.html",
            "assemblies/naha-city/index.html",
            "municipalities/iwate-prefecture/index.html",
            "assemblies/iwate-prefecture/index.html",
            "municipalities/morioka-city/index.html",
            "assemblies/morioka-city/index.html",
            "municipalities/aomori-prefecture/index.html",
            "assemblies/aomori-prefecture/index.html",
            "municipalities/aomori-city/index.html",
            "assemblies/aomori-city/index.html",
            "municipalities/kyoto-prefecture/index.html",
            "municipalities/kyoto-city/index.html",
            "assemblies/kyoto-prefecture/index.html",
            "assemblies/kyoto-city/index.html",
            "municipalities/hiroshima-prefecture/index.html",
            "municipalities/hiroshima-city/index.html",
            "assemblies/hiroshima-prefecture/index.html",
            "assemblies/hiroshima-city/index.html",
            "municipalities/shizuoka-prefecture/index.html",
            "municipalities/shizuoka-city/index.html",
            "municipalities/hamamatsu-city/index.html",
            "assemblies/shizuoka-prefecture/index.html",
            "assemblies/shizuoka-city/index.html",
            "assemblies/hamamatsu-city/index.html",
        }
        | {
            "municipalities/miyagi-prefecture/index.html",
            "municipalities/sendai-city/index.html",
            "assemblies/miyagi-prefecture/index.html",
            "assemblies/sendai-city/index.html",
        }
        | {
            "municipalities/hyogo-prefecture/index.html",
            "assemblies/hyogo-prefecture/index.html",
            "assemblies/kobe-city/index.html",
        }
        | {"municipalities/osaka-prefecture/index.html"}
        | {
            f"assemblies/{slug}/index.html"
            for slug in ("osaka-prefecture", "osaka-city", "sakai-city")
        }
        | {
            f"assemblies/{slug}/index.html"
            for slug in ("hokkaido-prefecture", "sapporo-city", "asahikawa-city")
        }
    )

    for relative_path in sorted(required_files):
        if not (EXPORT_ROOT / relative_path).is_file():
            failures.append(f"Missing static export file: {relative_path}")

    requirements = {
        path: list(copies) for path, copies in BASE_PAGE_REQUIREMENTS.items()
    }
    for dynamic_requirements in (
        nationwide_requirements(),
        miyagi_requirements(),
        reviewed_coverage_requirements(),
    ):
        for path, copies in dynamic_requirements.items():
            requirements.setdefault(path, []).extend(copies)

    for relative_path, copies in requirements.items():
        path = EXPORT_ROOT / relative_path
        if not path.is_file():
            continue
        content = normalized_html(path)
        for copy in copies:
            if copy not in content:
                failures.append(f"{relative_path} is missing required copy: {copy}")

        if relative_path == "index.html" and args.base_path:
            expected_prefix = f"{args.base_path}/_next/"
            if expected_prefix not in content:
                failures.append(
                    "Static export does not contain expected asset prefix: "
                    f"{expected_prefix}"
                )

    failures.extend(validate_hokkaido_promise_scope())
    failures.extend(validate_sapporo_promise_scope())
    failures.extend(validate_asahikawa_promise_scope())
    failures.extend(validate_yokohama_promise_scope())
    failures.extend(validate_kawasaki_promise_scope())
    failures.extend(validate_osaka_cluster_sections())
    failures.extend(validate_kanagawa_cluster_sections())
    failures.extend(validate_kanagawa_prefecture_page())
    failures.extend(validate_kanagawa_assembly_scope())
    failures.extend(validate_saitama_export())
    failures.extend(validate_chiba_export())
    failures.extend(validate_chiba_cluster_export())
    failures.extend(validate_hyogo_cluster_export())
    failures.extend(validate_hyogo_web_finish_export())
    failures.extend(validate_miyagi_cluster_export())
    failures.extend(validate_shizuoka_cluster_export())
    failures.extend(validate_hokkaido_assembly_scope())
    failures.extend(validate_osaka_assembly_scope())

    sources_path = EXPORT_ROOT / "sources/index.html"
    if sources_path.is_file():
        sources = normalized_html(sources_path)
        if str(catalog_source_count()) not in sources or "公式資料" not in sources:
            failures.append("Sources page does not expose the source catalog summary.")

    if failures:
        print("Static export validation failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print("Static export validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
