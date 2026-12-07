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
