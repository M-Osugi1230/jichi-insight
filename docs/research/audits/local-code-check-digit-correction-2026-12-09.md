# 団体コード検査数字の誤登録5市 是正記録（2026-12-09）

- 実施日: 2026-12-09（JST）
- 追跡: Issue #706 comment 7337747392（2026-12-02 の全数監査結果）
- 先行是正: 長野市 202010 → 202011（PR #1270、第29クラスター段階1）

## 1. 背景

2026-12-02 の全数監査（repo 内の jp-local コード121件を総務省「都道府県コード及び市区町村コード」正本と全数照合）で、検査数字の算定規則の取り違えによる誤登録が6市あることが判明した。公式規則では、先頭5桁への重み付き合計（重み 6,5,4,3,2）を11で割った余りが0の場合、検査数字は **1** である（誤った規則では 0 としていた）。長野市は PR #1270 で是正済みであり、残る5市は reviewed パッケージ・議会登録・Web ルートが誤コードの ID で構築されていたため、専用是正として #706 で追跡されていた。本書はその専用是正の記録である。

## 2. 是正対象と一次資料による裏取り

正値は、総務省正本との照合（2026-12-02 監査。総務省「都道府県コード及び市区町村コード」令和6年1月1日更新・公式 Excel、SHA-256: 7d04c8a7…、PR #1270 で記録）に加え、本是正で国税庁法人番号公表サイト（国の法人番号登録）の各市の法人番号から独立に裏取りした。地方公共団体の法人番号は末尾6桁が団体コードであり、全5市で正本の値と一致した。あわせて公式の検査数字算定でも全5市が整合する（いずれも重み付き合計が11の倍数となり、検査数字は1）。

| 市 | 誤登録 | 正値 | 法人番号（国税庁法人番号公表サイト） | 重み付き合計 |
|---|---|---|---|---|
| 宇都宮市 | 092010 | **092011** | 7000020092011 | 55（55 mod 11 = 0） |
| 新宿区 | 131040 | **131041** | 7000020131041 | 33（33 mod 11 = 0） |
| 明石市 | 282030 | **282031** | 9000020282031 | 66（66 mod 11 = 0） |
| 鳥取市 | 312010 | **312011** | 9000020312011 | 33（33 mod 11 = 0） |
| 長崎市 | 422010 | **422011** | 6000020422011 | 44（44 mod 11 = 0） |

- 法人番号の確認先: https://www.houjin-bangou.nta.go.jp/henkorireki-johoto.html?selHouzinNo=（各番号）— 鳥取市については市公式サイトのフッター表記（法人番号 9000020312011）とも一致する。

## 3. 影響範囲の洗い出しと是正方法

旧コード文字列の出現箇所を repo 全体（.git・node_modules を除く）で全件洗い出し、出現文脈を分類したうえで是正した。

- 是正した出現: **7,882件 / 174ファイル**（ID `jp-local-<code>-…`、自治体レコードの `official_code`、Phase 14 レジストリ・Phase 15 キュー等のカタログ、共有台帳（executives 配下）、議会パッケージ、Web の `apps/web/lib/executives.ts` のキー、テストのピン・期待値・共有コード一覧）。置換は「前後に数字が続かない出現」に限定し、金額等の数値の一部である出現を巻き込まないことを文脈分類で確認した。
- 是正しなかった出現（誤検出、コード参照ではない）:
  - `data/reviewed/hirakata-city/settlement_records.json` の金額 1213104000円（131040 を含む数値）
  - `data/reviewed/hachioji-city/settlement_records.json` の金額 119828203000円（282030 を含む数値）
  - `data/reviewed/tokyo_policy_target_cards.json` の年度並び「…2026202820302035…」（282030 は 2028 と 2030 の連なり）
  - `data/reviewed/fukuoka-city/assembly/political_activity_expenses.json` の支出額 3120109円（312010 を含む数値）
- ID の付け替えに伴い、付け替え先 ID を参照する他レコード（証拠パケットの subject_id、term・公約・財政レコード間の参照、Web レジストリのキー）も同一置換で整合させた。付け替え後の新コードは、従来は叙述文中の「正値」言及としてのみ存在し、ID としての衝突はないことを確認した。
- ファイル名・ディレクトリ名に旧コードを含むものは存在しなかった。

## 4. 履歴記録の扱い

- 段階0棚卸し文書・監査文書・検証メモ（計8文書）は、当時の履歴記録として本文を変更せず、各文書の冒頭に是正注記（2026-12-09）を追加した: `docs/research/tochigi/stage0-inventory-city-2026-12-01.md`、`docs/research/tokyo/stage0-inventory-city-2026-12-02.md`、`docs/research/tottori/stage0-inventory-city-2026-12-07.md`、`docs/research/nagasaki/stage0-inventory-city-2026-12-08.md`、`docs/research/kagoshima/stage0-inventory-city-2026-12-08.md`、`docs/research/audits/audit-2026-11-15.md`、`docs/research/phase15/utsunomiya-maebashi-value-verification-2026-11-15.md`、`docs/research/phase15/utsunomiya-review-prep-verification-2026-11-15.md`。
- 「既存キーを保持し、是正は #706 で行う」と記録していた叙述文は、是正済みであることが追える形に改めた（過去形＋是正日）: 鳥取県パッケージ README（`data/reviewed/tottori-prefecture/README.md`）、鳥取市議会・長崎市議会の証拠パケットの open_questions、共有台帳の鳥取市長 term 証拠パケットの open_questions、鳥取市・長崎市
...[truncated 1037 chars]の段階1テストの docstring。
- Phase 14 レジストリのテスト（`tests/test_phase14_core_capital_registry.py`）の「既知の例外」表は除去し、全行が公式ルールに一致することの検証へ改めた（旧登録値への言及は是正経緯としてコメントに残す）。

## 5. 検証結果

- 全体 pytest: 全 6,539 件合格（exit 0。テストファイル923件を3分割して実行し、全チャンクで exit 0 を確認）。
- `ruff check scripts tests`: All checks passed。
- Web: `pnpm install --frozen-lockfile` 成功、apps/web の lint は error 0（既存 warning 2件のみ）、typecheck 合格（NODE_OPTIONS=--max-old-space-size=4096）、build 成功、`scripts/validate_static_export.py` は passed、`scripts/audit_static_site.py` は passed（1,628 HTML files）。
- ビルド成果物（apps/web/out）に残る旧コード文字列は、是正経緯を記した叙述文中の過去形の言及（鳥取市・長崎市の議会ページ、首長一覧）と、年度並び・金額の数値の一部（誤検出）のみであり、登録 ID としての残存はない。
