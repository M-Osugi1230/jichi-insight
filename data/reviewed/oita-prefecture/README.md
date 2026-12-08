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

## Stage 3 (governor promises)

Stage 3 registers Governor Sato Kiichiro's promises from the 2023
gubernatorial election bulletin, following the Yamaguchi governor
stage-3 package of PR #1340:

- The bulletin PDF (2 pages, image only) still served on the
  Election Commission's official site was retrieved again at stage
  3; its SHA-256
  (2a5cd852ff2df24a0ee4ca7d228295ac583fd98c3be43a88b6d99aeae7a4d31b,
  2,078,305 bytes) matches the stage-1 source record byte for byte.
  Page 1 carries the other candidate's (Adachi Kiyoshi) panel;
  page 2 carries Sato's panel: the headline "Anshin Genki Mirai
  Sozo", a message, the three pillars — 1 "Anshin Genki" (4 bullet
  items), 2 "Mirai Sozo" (9 bullet items, 5 in the left column and
  4 in the right), 3 "A society that accepts diversity and stands
  by people who need support" (6 bullet items) — a career profile,
  a banner citing his two terms as Oita City mayor, and supporter
  association / SNS information. The texts were transcribed
  visually from the printed image and re-checked against enlarged
  crops, as the PDF has no text layer.
- The registration unit follows the bulletin's own structure (the
  Yamaguchi and Shimane governor precedents): each bullet item is
  one record — 19 promise records in total, in panel order. The
  headline, the message, the pillar banners and names, the career
  profile, the achievements banner and the SNS information are
  stances, labels or apparatus, not itemised promises. No item
  states a numeric goal, a deadline or a funding method, so every
  record is a directional commitment.
- No official progress evaluation of the individual bulletin
  items has been published (the prefecture's implementation
  report grades the plan's policies and indicators, not the
  bulletin items), so every record is not_assessable (the
  Yamaguchi governor precedent).
- All 19 promises are linked bidirectionally to the Vision 2024
  policies registered at stage 2 (22 pairs), as inferred links
  from the item and policy wording; no official mapping is
  published.
- Oita City Mayor Adachi Shinya was elected uncontested in 2023,
  so no election bulletin was issued and there is no stage-3
  registration for the city; the stage-1 search record stands.
- The review and promotion judgement rests on the owner's
  2026-11-15 delegation to Muse and is not recorded as the
  owner's own review.

## Stage 4 (assembly registration)

Stage 4 (Issue #1347) registers the Oita Prefectural Assembly
(`assembly/`, sources in
`../catalog/oita_prefecture_assembly_sources.json`):

- The assembly of the 2023-04-30 to 2027-04-29 term: 43 seats.
  Factions while all seats were filled (Liberal Democratic Party
  24, Kenmin Club 11, Komeito 3, Japanese Communist Party 2,
  Shishi no Kai 1, Mushozoku no Kai 1, Japan Innovation Party 1).
  Seat 17 (Inoue Akio, LDP) died on 2026-04-07 and the seat stayed
  vacant (no by-election), so the second registered session sits
  with 42 members (LDP 23); the assembly record carries the
  current 42-member composition and the vacancy is documented in
  the assembly evidence packet. Chair Shima Koichi (76th, in
  office since 2024-09-04); vice-chair Mori Seiichi (106th, since
  2026-03-26). Nine committees are registered, including the
  budget and settlement special committees.
- Two sessions of Reiwa 8: the 1st regular session
  (2026-02-24 to 2026-03-26) and the 3rd regular session
  (2026-09-03 to 2026-09-24). 102 proposals in total (governor's
  Bills 1-63 and Report 1, member Bill 1, committee Bill 1 and
  continuing petition 15 in session 1; governor's Bills 80-106,
  member Bills 11-15, committee Bill 2 and petitions 16-17 in
  session 3).
- 90 votes. The assembly publishes a member-level vote table for
  every vote; all 90 rows were transcribed as printed (including
  the chair, marked as presiding and registered as excused, and
  absent and recused members) and every row reconciles with the
  printed tallies. The vote method was collated bill by bill
  against the plenary minutes of both sessions: 23 standing
  votes and 67 unanimous (no-objection) decisions. Bill 63
  (consent to appoint audit commissioners) carries two votes,
  one per appointee, with the appointee recused in their own
  vote. Faction votes (630) are aggregated from the member
  votes with faction membership as of each session.
- The FY2025 settlements (Bills 92-104, 13 items) were referred
  to the settlement special committee on 2026-09-14 and remain
  under continuing review: they are registered as pending with
  no vote records and are not recorded as certified. Their
  outcome is tracked under Issue #706.
- Three petitions are registered with their member-level votes:
  continuing petition 15 (rejected), petition 16 (adopted; the
  corresponding committee Bill 2 opinion statement was passed),
  and petition 17 (rejected). Petition receipt dates are not
  printed in the official lists and are left null.
- Political activity expenses for FY2025: the grant is paid to
  factions at JPY 300,000 per member per month; all seven
  faction reports are registered, and every report's arithmetic
  was verified (the ten category amounts sum to the spending
  total, and grant plus interest minus spending equals the
  printed residual; grants total JPY 154,800,000, spending
  JPY 137,626,005, residuals JPY 17,202,256). The reports,
  account books and receipt copies are published online.
- Three FY2026 overseas inspection reports (France, Switzerland,
  Germany) are registered from the assembly's official report
  index; the reports are published but their costs are not, so
  costs are recorded as not published.
