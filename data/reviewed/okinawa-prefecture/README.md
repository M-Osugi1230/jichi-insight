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

## Stage 3: governor and mayor promises (2026-12-09)

Stage 3 (Issue #1376) extracts the executive promises from the two
bulletins registered at stage 1.

- Governor Koja Genta: the panel (page 2, upper) presents "three
  pillars" for the next stage of Okinawa -- mamoru (protect),
  hiraku (open), tsunagu (connect) -- each made of a pillar name, a
  catchphrase and a description. Following the Yamagata City /
  Shizuoka City precedent (heading plus body as one record), the
  three pillars are registered as 3 promise records. The three
  right-side appeals ("take-home pay x2", "child-rearing support
  x2", "tourism consumption x2") carry numbers but sit outside the
  pillar structure as catch copy summarising pillars 1-2, so they
  are not registered (Sendai City precedent; the boundary judgement
  is kept in the review packet's open questions). No pillar states
  a numeric target, deadline or funding method, so all three are
  directional commitments with progress `not_assessable`.
- Seven inferred links connect the governor's promises to the
  stage-2 basic measures, each grounded in the plan's own wording:
  pillar 1 to measures 1-4 (culture), 2-3 (health and longevity),
  2-4 (all-risk safety) and 3-1 (prefectural income); pillar 2 to
  measures 2-8 (remote islands), 3-5 (science and technology
  innovation) and 3-12 (networks). Pillar 3 (dialogue itself) has
  no corresponding basic measure and is left unlinked. The links
  are registered bidirectionally in `projects.json`; they are
  inferences, and no official mapping has been published.
- Naha City Mayor Chinen Satoru: the panel (page 1, upper) carries
  two item structures -- the "8 promises" (eight items with field
  tags, arranged in two columns) and the "5 seeds for the future"
  (five items) -- registered as 13 promise records. The field tags
  are labels and are not part of the promise texts; the first-term
  achievements block, the headline, the closing message, the
  career profile and the QR/party apparatus are not promises. No
  project links are made: the city's 5th Comprehensive Plan is
  registered at Phase 15 identity level only, with no stage-2
  projects (the Matsue / Yamaguchi / Kagoshima City precedents),
  and the prefectural plan belongs to a different municipality.
  The mayoral bulletin is an optional-issuance bulletin under
  Article 172-2 of the Public Offices Election Act; its issuance
  by the city election commission is confirmed from the bulletin
  itself, but the title and text of the authorising city ordinance
  could not be identified from official online sources in the
  stage-3 check (kept as an open question in the packets).
- Both bulletins are image-only PDFs, re-retrieved at stage 3 and
  byte-identical to the stage-1 records (governor: 4,366,712
  bytes, SHA-256
  765e47691b9246a5107c4ad87126a8c63de9e2abdf074452517ca16847bebadf;
  mayor: 5,946,175 bytes, SHA-256
  3f608ab475a685b57b8b91b9ee47cdcaf200b5c4f9e724f939ea381f2ab51777);
  the texts were transcribed visually and re-checked against
  enlarged crops. The two manifesto reviews rest on the owner's
  2026-11-15 delegation to Muse and are not recorded as the
  owner's own reviews. Registry totals after stage 3: 1,018
  promises and 81 manifesto reviews.

## Stage 4: prefectural assembly (2026-12-09)

Stage 4 (Issue #1376) registers the Okinawa Prefectural Assembly
(`assembly/`, sources in
`../catalog/okinawa_prefecture_assembly_sources.json`):

- The assembly of the 2024-06-25 to 2028-06-24 term: 48 seats
  under the prefectural seat-apportionment ordinance. The faction
  composition changed during the target period: at the February
  2026 session 6 factions and 46 members in office (LDP /
  Independents 21, Tida Peace Network 7, CDP / Independents 7,
  Komeito 4, JCP Okinawa Prefectural Assembly Group 4, Okinawa
  Social Mass Party 3; 2 vacancies), and after the September 2026
  by-elections and a faction split, at the November 2026 session
  7 factions and 48 members (LDP / Independents 23, Tida 7,
  CDP / Independents 5, Komeito 4, JCP 4, Social Mass 3,
  Independents' Group 2). The assembly record carries the
  November composition; faction votes are aggregated with the
  composition of each vote date. Ten committees are registered
  (four standing committees, the Assembly Steering Committee,
  three special committees, and the Budget and Settlement
  Special Committees).
- Two regular sessions of 2026: the 1st regular session
  (2026-02-10 to 2026-03-27) with 120 proposals (45 Ko budget
  bills, 50 Otsu bills, 5 member bills, 19 petitions and 1
  investigation-expense item) and the 4th regular session
  (2026-11-25 to 2026-12-21, still in session at registration)
  with 62 proposals. Ko Bill No. 1 of the February session (the
  FY2026 general account budget) is linked to the stage-1
  fiscal records.
- Unlike the stage-0 inventory's expectation, the assembly
  publishes the post-hoc voting record at member level
  ("Gian-to ni taisuru giin no sanpi no jokyo", one PDF per
  decision day): each member's for (○) / against (×) /
  excused absence (欠) / not in the chamber (－) / recusal (除)
  / walk-out (退), plus printed attendance, voting, for and
  against totals. All 147 published rows were recomputed
  against the printed totals and match. No item in the target
  sessions drew a single against vote. The chair is printed as
  議 and does not vote, so the chair carries no member-vote
  position; faction counts include the chair in the membership
  count but not in the for / against counts. Faction votes
  (909 records) are aggregated from the member marks. The
  February session's method is `voice` for all 120 items,
  cross-checked against the official plenary minutes (no
  standing or recorded vote appears); the November session's
  minutes are not yet published, so its 27 decided items are
  `unknown` and tracked for later collation.
- The FY2025 settlements (Certification Bills No. 1 to No. 24)
  were all certified on 2026-11-25, the opening day of the 4th
  regular session, together with the two surplus-disposal bills
  (Otsu No. 13 and No. 14 of the 3rd session), each by 45 for
  and 0 against. This contrasts with the FY2024 and FY2023
  general account settlements, which were NOT certified: the
  FY2024 settlement was rejected in plenary on 2025-11-26 by a
  standing vote (standing minority) against the committee
  report, over the Washington office (Washington resident
  officer programme) accounting scandal, as recorded in the
  official minutes of the 7th regular session of 2025; the
  FY2023 settlement was rejected in the Settlement Special
  Committee on 2024-11-01 by a show of hands, as recorded in
  the official committee record (the plenary vote form of
  2024-11-26 could not be confirmed from an online official
  minutes edition). Following the earlier clusters' pattern,
  no proposal records were created for those past settlements;
  the history is recorded in the assembly evidence packet.
- The 35 governor bills of the 4th regular session (Ko No. 1-6
  supplementary budgets, Otsu No. 1-29 ordinances and decision
  items), submitted on 2026-11-25, are registered as `pending`
  with no vote records; they are scheduled for decision on the
  closing day, 2026-12-21, and must be updated once decided
  (the Kagoshima continued-review pattern).
- Political activity expenses are granted per faction
  (JPY 100,000 per month per member) and per member
  (JPY 150,000 per month) under the prefectural ordinance, and
  reports with receipt copies have been published online since
  the FY2018 grants. All 54 published FY2025 units (7 factions,
  47 members) are registered; for every unit the category
  breakdown (9 categories for factions, 10 for members) sums
  exactly to the printed expenditure total (grants total
  JPY 140,000,000, executed JPY 130,837,900). Units whose
  spending exceeded the grant print a remainder of zero (the
  LDP faction's remainder cell is blank in the original). Two
  reports print member names that differ from the assembly
  roster (Ozawa Yui for Gibo Yui; Owan Mio for Nakamura Mio);
  the recipient names follow the reports as printed and the
  variants are recorded in the evidence packets. One report
  (Ota Mamoru) is titled "FY2024" in the original although its
  cover letter, receipts and inspection report all belong to
  FY2025; it is registered as FY2025 with the misprint noted.
- Committee inspection trips are published per committee on
  yearly official pages with dates, destinations and subjects;
  the 14 trips of 2025 (10) and 2026 (4) are registered from
  those pages. Participants and costs are not printed on the
  index pages and are left unregistered.
