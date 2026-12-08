# Okinawa Prefecture reviewed package

Issue #1376, cluster 36 stage 1 (2026-12-08). This package is the first
stage-1 registration for Okinawa Prefecture itself; until now the
prefecture only had Phase 9/11 plan-indicator series and a plan-based
public page, with no stage-1-grade municipality, fiscal, settlement,
executive-term or gazette-search records.

## Municipality and plan review

- `municipality.json`: jp-local-470007, official code 470007
  (verified against the National Tax Agency corporate-number registry
  at stage 0; no check-digit issue).
- `plan_review.json`: identity-level review of the current plan,
  "New Okinawa 21st Century Vision Basic Plan (Okinawa Promotion
  Plan)" (FY2022-FY2031, under the Okinawa Promotion Special Measures
  Act). The implementation plan is split into early/mid/late periods;
  the current mid-term plan (FY2025-FY2027) publishes 375 indicator
  series (36 main indicators, 339 outcome indicators) with policy
  codes, already reviewed at target-statement level in Phase 9/11.
  The basic plan is under a mid-term review during FY2026, so stage 2
  must first fix which edition to register record by record.

## FY2026 initial budget (3 records)

General account total 946,780,000 thousand yen and prefectural tax
178,192,000 thousand yen (18.8% of revenue), as enacted. The budget
was bill Ko No. 1 of the 1st regular session of 2026 (10 February -
27 March 2026) and was passed on 27 March 2026 with the minutes'
wording "approved as originally proposed" (the budget special
committee also adopted an attached resolution on bill Ko No. 1
unanimously). The enacted figures are printed in the prefectural
gazette's "Fiscal Circumstances" booklet (extra No. 21, 15 June 2026;
notice No. 245 annex), Tables 1-2; the 16 revenue items of Table 2
were re-added and match the total. The prefecture's official budget
overview prints the same total (946.8 billion yen). The tax figure is
the first-category (bracket) amount printed in the gazette; the
per-tax-item breakdown sits in the bill book and is not registered at
this stage.

## Settlements FY2022-FY2024 (51 records)

17 indicators x 3 years, ordinary account, cross-checked between the
MIC prefectural settlement cards (sheet "48 Okinawa") and the
prefecture's fiscal-situation collections published on the MIC site.
All internal arithmetic was re-verified (revenue minus expenditure
equals the formal balance; formal balance minus carryover resources
equals the real balance; purpose and nature breakdowns sum to total
expenditure; fund components sum to the fund balance). Population is
the Basic Resident Register population as of 1 January of the
following year. Both systems derive from the national settlement
statistics, so the cross-check detects transcription errors but is
not an independent verification of the statistics themselves; this
limitation is recorded in every evidence packet.

## Executive term and gazette search

- Governor Koja Genta (first term). Elected 13 September 2026,
  defeating the incumbent: 423,124 votes in the prefectural election
  commission's final tally (corrected edition, 16 September 2026);
  the six candidates' votes sum exactly to the 712,120 valid votes,
  and the federation of prefectural election commissions prints the
  same vote count and turnout (61.57%). Term: 30 September 2026 to
  29 September 2030. The expiry date is printed directly in the
  federation's governor list ("term expiry: 29 September 2030"); the
  start date is constructed as the day after the predecessor's
  expiry (29 September 2026) and is consistent with the governor
  profile page updated 30 September 2026. The MIC's official
  prefectural-governor election results compilation had not yet
  published this election as of 8 December 2026 (checked on the MIC
  index page); re-collation is an open question in the packet. Only
  the current term is registered, following the precedent of earlier
  governor-change clusters.
- The 2026 gubernatorial election gazette is officially published by
  the prefectural election commission (2 pages, image PDF), so the
  search result is `source_registered` and the gazette is connected
  to the term as its manifesto source. Candidate pledge extraction
  is stage 3 work.

## Related stage-1 registrations outside this package

- Naha City mayor Chinen Satoru (second term): elected 25 October
  2026 with 63,306 votes (city election commission record page and
  final tally; the four candidates sum exactly to the 88,417 valid
  votes). The record page prints the first term's expiry directly
  (15 November 2026), so the second term starts 16 November 2026 by
  construction (Public Offices Election Act, Article 259 proviso)
  and ends 15 November 2030 by the four-year construction (Local
  Autonomy Act, Article 140); direct printing of the second term's
  expiry remains an open question. The mayoral election gazette is
  officially published (an optional-issuance type for mayoral
  elections, but issued for this election), so the search result is
  `source_registered`.
- Naha City FY2026 city tax: 61,507,943 thousand yen (33.2%),
  printed in the finance division's revenue-breakdown sheet; the
  revenue total re-adds to the already-registered general account
  total of 185,220,000 thousand yen. Added to the existing Naha
  package and finance-source catalog.

## Stage 2: prefectural plan registration (2026-12-09)

Stage 2 (Issue #1376) registers the prefectural plan itself:
`projects.json` (36 projects), `project_kpis.json` (375 KPIs) and
`project_evidence_packets.json` (36 packets), with the source
catalogue `data/catalog/okinawa_prefecture_project_sources.json`
(5 sources) and the selection catalogue
`data/catalog/okinawa_prefecture_priority_project_selection.json`.

### Edition determination (made first, as the stage-1 review required)

The registered edition is the current Basic Plan decided on
15 May 2022 (plan period FY2022-FY2031) together with the current
Mid-Term Implementation Plan (FY2025-FY2027). The Basic Plan is in
its FY2026 mid-term review: the prefecture's draft revision was
presented to the Prefectural Promotion Council on 2 November 2026,
its general subcommittee met on 10 November 2026 (four meetings are
planned within the fiscal year) and the council's report is
expected in April 2027, according to press reports. As of the
8 December 2026 check, the prefecture's official Basic Plan page
still publishes only the current edition, and the prefectural
portal site publishes only the draft revision (案) with
old/new comparisons. A draft under deliberation is not registered;
when the revised edition is published, this registration is to be
replaced. The determination and its grounds are recorded in every
evidence packet (claim `plan_version`) and in the selection
catalogue.

### Registration unit and KPI records

- The 36 basic measures printed in the Basic Plan are the
  registration unit: the appendix's 36 major indicators are set one
  per basic measure and its 339 outcome indicators one per measure
  (施策), so the unit follows the structure of the official
  documents. Each project's purpose enumerates all of its policy
  expansions (107 in total) and measures (339 in total); each KPI
  definition names the expansion and measure it belongs to.
- All 375 indicators of the Mid-Term Implementation Plan appendix
  (36 major + 339 outcome) are registered as individual KPI
  records, with policy codes, baselines, FY2027 (R9) targets and
  national current values exactly as printed. The one indicator
  whose baseline is printed as "-" (the re-employment rate of
  former US military base employees) is registered as
  `not_published` with a null value; nothing is synthesised.
- The appendix prints no actuals and no achievement grades, and
  the prefecture publishes no overall evaluation per basic
  measure (the Phase 9/11 indicator review likewise assessed 0 of
  375), so every KPI is `not_assessable` with empty actuals; no
  site-specific evaluation is invented.
- One printed anomaly is kept as printed: the FY2027 target cell
  of the outcome indicator "renewable energy power ratio" reads
  "876万t-CO2", identical to the major indicator "CO2 emissions"
  target and inconsistent with the indicator's own baseline and
  unit; it is registered exactly as printed, with the anomaly
  noted in that KPI's definition and in the Phase record's
  `source_value_note`.
- The Phase 9/11 indicator series (375 records at
  target-statement level) are a separate layer and are untouched;
  this registration is the stage-2 record-level version of the
  same official indicators, and each KPI definition cites the
  Phase record id. Naha City's plan is not registered at stage-2
  level: the 5th Comprehensive Plan stays at the Phase 15
  identity-level review and the 6th plan is still being drafted
  (recorded as an open question in every packet).
