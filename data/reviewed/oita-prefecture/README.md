# Oita Prefecture reviewed data

Stage 1 registration for Issue #1347 (Cluster 34), following the Saga
stage-1 package of PR #1337.

## Contents

- `municipality.json` — prefecture identity (jp-local-440001).
- `fiscal_records.json` / `evidence_packets.json` — FY2026 initial
  budget: Bill No. 1 "FY2026 Oita Prefecture General Account Budget",
  passed by the prefectural assembly on 2026-03-26 (39 for, 2 against).
  The 15 revenue categories in the budget description sum to the
  printed total of 730,058,000 thousand yen (verified).
- `settlement_records.json` / `settlement_evidence_packets.json` —
  FY2022–FY2024 ordinary-account settlements (51 records),
  cross-checked between two series: the Ministry of Internal Affairs
  and Communications settlement cards and the prefecture's own fiscal
  situation collections, published on the prefectural website. Every
  overlapping figure agreed, and all internal arithmetic relations
  (revenue minus expenditure equals the formal balance, and so on)
  were verified. Both series ultimately derive from the national
  settlement statistics, so the cross-check detects transcription and
  aggregation errors but is not an independent verification of the
  statistics themselves; this limitation is recorded in every
  evidence packet.
- `plan_review.json` — identity, policy structure, implementation
  layer and progress governance of the current long-term plan,
  "Anshin / Genki / Mirai Sozo Vision 2024" (FY2024–FY2033, 19
  policies under three pillars). The plan's 159 target indicators
  remain registered separately at target-statement level under
  Phase 9 and are unchanged.

## Executive terms (shared ledger)

Governor Sato Kiichiro's term (2023-04-28 to 2027-04-27, first term)
is registered in the shared executive ledger. The term end is printed
directly in both the federation of prefectural election commissions'
governor list and the Oita Prefectural Election Commission's
term-expiry list; the vote total of 271,400 was verified against the
Election Commission's official tally (candidate votes sum to the
valid-vote total). The 2023 gubernatorial election bulletin survives
on the Election Commission's official site and is registered as the
manifesto source.

Oita City Mayor Adachi Shinya's term is 2023-04-23 to 2027-04-22.
Stage 0 had composed 2023-04-24 to 2027-04-23, but the prefecture's
municipal handbook (FY2025 edition) prints the inauguration date as
2023-04-23 and the term end as 2027-04-22 directly, and the Election
Commission's term-expiry list prints the same term end; the handbook
values govern. (The predecessor resigned on 2023-03-02 to run for
governor, so the mayoralty was vacant and the term runs from the
election day under Article 259 of the Public Offices Election Act;
2023-04-24 was only the first day at the office.) The 2023 mayoral
election was uncontested: the Election Commission's official record
of the 2023 unified local elections prints "uncontested" for Oita
City in the vote and count tables and in the candidate table, so no
vote total exists and none is recorded.

## Stage 2 (plan registration)

Stage 2 registers the Vision 2024 plan itself, following the Saga
stage-2 package of PR #1344:

- `projects.json` / `project_kpis.json` /
  `project_evidence_packets.json` — the 19 policies of the basic plan
  (Anshin 7, Genki 7, Mirai Sozo 5) as policy-unit projects. Each
  project's purpose records the printed 10-year vision for the policy
  and all of its measures (57 in total) with their main departments
  and printed main initiatives. The 133 KPIs are the plan book's
  printed target indicators, each carrying the baseline, final target,
  and the FY2025 target / actual / achievement rate / prefectural
  evaluation transcribed from the prefecture's implementation report
  "Oita Prefecture Long-Term Comprehensive Plan Implementation Status"
  (FY2025 results, published September 2026), whose per-measure
  evaluation sheets restate the plan book's indicator tables. The
  extracted evaluation distribution (achieved 84, mostly achieved 36,
  partially achieved 5, not achieved 8) matches the report's own
  aggregate, and the pillar subtotals match as well (Anshin 27/13/2/7,
  Genki 33/7/2/0, Mirai Sozo 24/16/1/1). The plan book's indicator
  tables use embedded fonts and cannot be text-extracted, so indicator
  identity and values were fixed from the report's evaluation sheets
  and spot-checked visually against the plan book. Seven indicators are
  printed under two measures each (greenhouse-gas emissions, early-tree
  reforestation area, male childcare-leave uptake, employed persons
  with disabilities, SME manufacturing shipments, companies starting
  overseas trade through prefectural measures, foreign workers); they
  are registered under both measures exactly as printed, which is how
  the prefecture's own count of 133 is composed. Policy evaluations
  (A for 16 policies, B for 3) are the prefecture's own, recorded with
  attribution; the KPI assessments are conversions of the prefecture's
  evaluation bands into this site's scale, documented in each KPI's
  definition. Policy-level budget amounts are not published by the
  prefecture and are left null.
- `data/catalog/oita_prefecture_project_sources.json` — the three
  plan sources (plan page, plan book, FY2025 implementation report),
  with byte sizes and SHA-256 hashes for the two PDFs.
- `data/catalog/oita_prefecture_priority_project_selection.json` —
  the population record (19 policies, 57 measures, 133 indicators)
  and the full-population selection of all 19 policies in printed
  order.
