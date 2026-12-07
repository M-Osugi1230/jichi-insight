# Saga Prefecture (Reviewed)

Issue #1333 stage-1 registration for Saga Prefecture (official code
410000), built entirely from primary sources:

- `municipality.json` — the prefecture record.
- `fiscal_records.json` — the FY2026 initial budget (general account
  total revenue, prefectural tax and total expenditure), bill
  Kou No. 1, adopted as proposed ("原案可決") on 2026-03-16 with 35
  votes for and 1 against in the member-level table (assembly of 37,
  chair excluded).
- `settlement_records.json` / `settlement_evidence_packets.json` —
  FY2022-FY2024 ordinary-account settlements (51 records), cross-checked
  between the Ministry of Internal Affairs settlement cards and the
  prefecture's fiscal-situation collections published on the MIC site;
  all values matched. The cross-check limitation (both series derive
  from the same national settlement statistics) is recorded in every
  evidence packet.
- `plan_review.json` — identity review of the current governing
  document, the Saga Prefecture Policy Direction 2023 (FY2023-FY2026).
  The Phase 9 programme's 435 reviewed target statements are a separate
  layer and are untouched.

Governor Yamaguchi Yoshinori's current term (2023-01-11 to 2027-01-10,
third term, 195,907 votes in the 2022-12-18 election, arithmetic
verified against the MIC election result report) is registered in the
shared executive ledgers. The 2022 gubernatorial election bulletin is
not currently published on the prefectural election commission site
(the candidate page now serves the 2026 election) and no Wayback
capture could be confirmed, so the manifesto source search is recorded
as `no_stable_primary_source_found`; re-search continues under #706.
The gubernatorial election for the next term (vote on 2026-12-20) is in
progress; the winner's new term will be registered in the post-election
update cycle, not here.

Saga City additions for stage 1 live in `../saga-city/` (the mayor's
term, the FY2026 local-tax record and its evidence packet). Mayor
Sakai Hidetaka's second term (2025-10-23 to 2029-10-22) follows an
uncontested re-election: the city election commission's official
meeting materials record that the 2025 mayoral election was uncontested
（無投票）, so no election bulletin exists for the current term and the
manifesto source search records exactly that.

Stage 2 (Issue #1333) registers the plan itself, in the document's own
structure:

- `../catalog/saga_prefecture_project_sources.json` — the plan landing
  page, the plan book (24 pp., SHA-256 b1a96013…) and the FY2025 /
  FY2024 implementation reports (412 pp., SHA-256 85bb3709…; 390 pp.,
  SHA-256 e4799c5e…).
- `projects.json` / `project_kpis.json` /
  `project_evidence_packets.json` — the eight future visions and the
  ten priority projects of the Policy Direction 2023 as 18 projects.
  The 26 policy fields and 77 measures under the visions are recorded
  in full in each vision project's purpose. The priority projects carry
  no indicators of their own in the plan book or the reports, so they
  are registered with empty KPI lists.
- 86 KPIs: the implementation report prints one "direction to aim for"
  (目指す方向性) per measure — 88 printed listings after wording
  variants are merged, minus the Genkai nuclear-safety measure, for
  which the report prints a dash (no indicator), and minus one
  duplicate, because the healthy-life-expectancy indicator is printed
  identically under two measures. Eleven measures carry two
  indicators. The indicator set was cross-checked between the FY2024
  and FY2025 reports and matched exactly; four values revised between
  editions (per-capita prefectural income, gross prefectural product,
  and the Ariake / Genkai sea production figures, the latter two
  finalised from estimates) and two inconsistencies inside the FY2025
  report itself (the FY2024 lifelong-learning headcount, printed as
  115,832 in the vision summary table and 111,425 on the measure's own
  page — the latter is registered — and the water-supply unit, printed
  as households in the summary and cases on the measure page — cases
  are registered) are recorded in the affected KPI definitions.
- The prefecture sets no numeric targets (the goal is the printed
  direction itself), so every KPI target is unpublished, and it
  publishes no per-indicator progress grade, so every assessment is
  `not_assessable`; the published yearly actuals for FY2023-FY2025 are
  registered in `actuals`.
- Successor document: as of 2026-12-07 no successor to the Policy
  Direction 2023 for FY2027 onward has been published on the
  prefecture's official channels (the FY2026 public-comment schedule
  lists only sectoral plans). The gubernatorial election is in
  progress (vote on 2026-12-20); a successor is expected under the
  next administration and the plan identity will be re-checked when
  it appears.

Stage 4 (Issue #1333) registers the Saga Prefectural Assembly
(`assembly/`, sources in
`../catalog/saga_prefecture_assembly_sources.json`):

- The assembly of the 2023-04-30 to 2027-04-29 term: 37 seats, all
  filled. Factions per the official roster of 2025-04-01: Liberal
  Democratic Party 17, LDP Next Saga 11, Kenmin Network 6, Komeito 2,
  Japanese Communist Party 1. Chair Miyahara Shin'ichi (LDP, in
  office since 2025-04-24); the roster lists nine committees
  including the settlement special committee.
- Two regular sessions of 2026 (February: 2026-02-13 to 2026-03-16;
  November: 2026-11-05 to 2026-11-26) with 106 proposals in total
  (78 + 28). One opinion paper was rejected (No. 13 of the November
  session, 9 for / 27 against); all others were approved.
- The FY2025 settlements (Bills Otsu No. 59 and No. 60) were
  submitted on 2026-09-08, referred to the settlement special
  committee on 2026-09-10 and kept under review during the recess;
  the committee certified them unanimously on 2026-10-09 and the
  plenary certified both on 2026-11-26 (printed word: 認定), so they
  are registered as certified, not pending. Otsu No. 59 passed 35-1,
  Otsu No. 60 passed 36-0.
- Member-level votes are published per session as a result table
  (○ for, × against, △ leaving the chamber, 欠 absent, 議 chair).
  All 106 printed tallies were recomputed from the marks and matched
  exactly. Votes are taken by standing vote: the chair asks members
  in favour to stand and declares the result by the number standing,
  as recorded in the official flash minutes of the September 2026
  plenary, so `method` is `standing` for every vote. (The minutes
  search system at www.pref.saga.dbsr.jp returned HTTP 429 at
  verification time, so the collation used the official flash
  minutes instead.) The chair does not vote and is excluded from the
  member votes; faction tallies are aggregated from the member votes
  (530 records), with the chair counted in his faction's membership.
- One name discrepancy: the vote tables print the Takeo member's
  name as 猪村理恵子, while the official roster and the assembly's
  own question listings give 猪村利恵子; the roster form is
  registered, and the discrepancy is recorded in the assembly
  evidence packet.
- Political activity expenses are granted per faction (JPY 300,000
  per month per member) and published per faction. The five FY2025
  faction reports are registered as published (grants total
  JPY 133,200,000; spending JPY 110,534,650; returned
  JPY 22,665,350 — every faction's category breakdown and balance
  arithmetic verified). Receipts are filed with the chair and may be
  inspected in person by anyone without a disclosure request, but
  are not published online (`in_person_only`).
- No petitions were referred or decided in the two registered
  sessions (neither session page carries a petition list).
  Committee inspection trips are published per trip on the official
  site but are outside this stage's registration scope
  (`inspection_trips.json` is empty).
