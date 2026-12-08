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
