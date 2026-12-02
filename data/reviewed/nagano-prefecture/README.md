# Nagano Prefecture reviewed package

Scope: Nagano cluster stage 1 (Issue #1265) — entity identity,
the identity review of the top-level plan (Shiawase Shinshu
Sozo Plan 3.0, the prefecture's comprehensive five-year plan
for FY2023-FY2027, published on 24 March 2023), the FY2026
general-account initial budget, Governor Abe Shuichi's
current term, (stage-1 extension) the FY2022-FY2024
ordinary-account settlements, and Nagano City's FY2026
city tax record and Mayor Ogiwara Kenji's current term
(the terms live in the
shared executive registry; the Nagano City fiscal record
itself is appended to the existing Phase 15 package under
data/reviewed/nagano-city/). Nagano Prefecture had no
earlier reviewed deep-dive package in this repository (the
Phase 9 plan-target records and the prefecture-coverage
entry exist separately and are untouched), so this package
is a new registration standing on the prefecture's own
published documents alone; nothing was replaced.

- Municipality: 長野県 (`jp-local-200000`, official code
  200000, cross-checked against the corporate number
  1000020200000 printed on the prefecture's official site
  and against the Ministry of Internal Affairs and
  Communications' official code list).
- Nagano City code correction: the Phase 15 registration
  recorded Nagano City's official code as 202010. That value
  is wrong. The authoritative code is 202011: the Ministry
  of Internal Affairs and Communications' official list of
  prefectural and municipal codes (Excel edition of
  1 January 2024, 97,186 bytes, SHA-256:
  7d04c8a7f6a6e76a7823a0414a8422bf2b26bb6070766971df76eab58ea6ff78)
  prints ('202011', '長野県', '長野市'); the check digit
  computed from the five-digit area code 20201 is 1; the
  corporate number printed on the city's official site is
  3000020202011; and the prefecture's own municipal-code
  list and e-Stat agree. This stage corrects every record
  that carried the wrong code: the reviewed package
  (municipality, fiscal records, settlement records, both
  evidence-packet files, plan review), the Phase 14 source
  inventory, the Phase 15 candidate staging file, and the
  Nagano catalog files (finance sources, phase 15 sources,
  completion, policy structure, progress summary, and the
  phase 14/15 shared registries' Nagano entries). The
  stage-0 inventory documents are historical records of the
  discrepancy and are not rewritten. A "202010" string in
  the Hamamatsu package is part of a PDF file name and is
  not a Nagano reference; it is untouched.
- FY2026 initial budget: general account 1,065,851,898
  thousand yen and prefectural tax revenue 267,255,646
  thousand yen. The exact thousand-yen values are printed
  in the prefecture's official budget outline of
  5 February 2026; the sixteen revenue items sum to the
  printed total. Bill No. 1 of the February 2026 regular
  session, "FY2026 Nagano Prefecture General Account
  Budget", passed on 2026-03-12 with the official outcome
  wording "可決" in the assembly's bill list (the assembly
  does not print "原案可決" for this session). The enacted
  values are cross-confirmed by the "pre-supplement amount"
  column of the June 2026 supplementary-budget outline
  (published 12 June 2026), which prints the same figures.
  The budget was compiled by Governor Abe in his fourth
  term, before the August 2026 election; it is not a
  successor-compiled budget.
- FY2022-FY2024 settlements (stage-1 extension): 51
  ordinary-account records (17 metrics x 3 years), each
  cross-checked between the Ministry of Internal Affairs and
  Communications' prefectural settlement cards (Nagano
  sheet) and the prefecture's own fiscal situation
  collections as published on the ministry's site; every
  metric agreed across both systems for all three years, and
  the arithmetic checks (revenue minus expenditure equals
  the formal balance, the formal balance minus carryover
  resources equals the real balance, and both breakdowns
  summing to total expenditure) all pass. Both systems rest
  on the same national settlement statistics, so the
  cross-check detects transcription and aggregation errors
  but is not an independent verification of the statistics
  themselves; this limitation is recorded in every
  settlement evidence packet. The population figures are
  the Basic Resident Register population as of 1 January of
  the year following each settlement year, as printed in
  both systems.
- Governor's current term: 2026-09-01 to 2030-08-31
  (fifth term). Governor Abe was re-elected on 2026-08-09
  with 573,742 votes in a term-expiry election; the two
  candidates in the prefectural election commission's
  ballot-count report sum to the valid-vote total 666,108
  (5,932 invalid votes; electorate 1,658,282; turnout
  40.53 percent). The start is printed directly in the
  prefecture's official list of past governors (the fourth
  term is shown as ending 2026-08-31 and the fifth as
  starting 2026-09-01), and the governor stated at his
  1 September 2026 press conference that his fifth term
  started that day; the expiry 2030-08-31 is stated
  directly in the prefectural election commission's
  term-expiry list and in the federation of prefectural
  election commissions' governor list.
- Nagano City: the FY2026 city tax (63,693,000 thousand
  yen) is printed in Table 1 of Bill No. 1 in the city's
  official FY2026 budget book; its seven tax items sum to
  the same figure, and the twenty-one revenue items sum to
  the already-registered general account total of
  195,220,000 thousand yen. Mayor Ogiwara Kenji's current
  term runs 2025-11-11 to 2029-11-10: both dates are
  printed directly in the city's official list of past
  mayors (second term "2025-11-11 – in office (term until
  2029-11-10)"), and the expiry is also stated in the
  prefectural election commission's term-expiry list. The
  mayor's 78,076 votes are from the city election
  commission's official ballot-count result (the five
  candidates sum to the valid-vote total 112,328); the
  live page has been removed, so the figure rests on the
  Wayback Machine capture of the official URL, following
  the Kofu precedent.
- The 2026 governor election bulletin is published as a
  single two-page PDF on the prefectural election
  commission's special election site and was located at
  stage 1, so the governor's manifesto source search is
  source_registered (promise extraction is stage 3; the
  PDF is an image PDF with no text layer). The publication
  format of the 2025 mayoral election bulletin could not
  be confirmed from the city's current official site, the
  search engines, or the Wayback CDX index of the city's
  election document folders (which hold only turnout and
  ballot-count files), so the mayor's search stays
  no_stable_primary_source_found with no nonexistence
  claim; stage 3 re-checks the city election commission's
  pages.
