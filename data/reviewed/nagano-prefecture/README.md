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

## Stage 2 (Issue #1265): the plan's measures and KPIs

Stage 2 registers the current plan's policy structure as
projects: the thirty-four measures of Part 4, "Comprehensive
Development of Measures", of the Shiawase Shinshu Sozo Plan
3.0 (FY2023-FY2027), grouped under the five policy pillars
and twenty measure groups, each with the KPIs printed in its
achievement-target table — 128 KPIs in total, matching the
prefecture's own published count (40 major targets and 128
measure achievement targets). The count of 128 is the
listing-based count of the plan appendix's target list: 127
unique indicators plus the renewable-energy output indicator
that the plan lists under two measures (registered under
both). The digital-training enrolment indicator re-listed
under measure 3-1-2 is marked as a re-listing in the
evaluation materials and is registered only under its primary
measure (2-1-3). The eight New-Era Creation Projects are
cross-measure projects with no achievement-target tables of
their own and are not registration units; the plan's basic
goal is a plan-wide goal, not a measure KPI. Composite
indicators printed as one indicator (bridge/tunnel repair
rates, healthy life expectancy, child cafes, and similar) are
registered as printed, not split. The Phase 9 target
statements (336) are a separate layer and are untouched.

FY2025 actual values and the prefecture's own progress
categories are registered from the FY2026 policy evaluation
(published September 2026), whose summary table prints, per
indicator, the baseline, the latest value, the target and a
progress category (A: progress rate at least 100 percent;
B: 80 to under 100 percent; C: under 80 percent; D: below the
baseline; no judgement where no value exists). Across the
table's 136 sub-units the official aggregate is A58, B12,
C34, D28 and 4 without judgement; the extraction used here
reproduces that aggregate exactly, including for the 44
major-target sub-units (A20, B4, C13, D7). The categories are
converted as A=mostly_achieved, B=in_progress,
C=partially_achieved, D=not_achieved and
no-judgement=not_assessable, documented in each KPI
definition; they are not the site's own evaluation. For the
three composite indicators whose components fall in
different categories, the slowest component's category is
adopted and documented. Three indicators have no published
actual value and are registered as not_published.

On 27 March 2026 the prefecture revised seven targets in
line with individual plans (per-capita waste output, the
specific health-check uptake rate, the general-waste
recycling rate, tourism consumption, inbound tourism
consumption, foreign guest nights, and the male childcare
leave rate at prefectural businesses). The revised values
are registered as the targets, with the originally printed
values and the revision documented in each KPI definition;
the FY2026 evaluation categories already rest on the revised
targets. Where the evaluation's retroactively revised
baselines differ from the plan book (greenhouse-gas
emissions, final energy consumption, labour productivity,
per-capita household disposable income, the Arts Council
support count, and four survey-based indicators whose
judgement baselines were reset to later actuals), the plan
book values are registered and the differences are
documented in the KPI definitions. Five indicators print no
baseline in the plan and are registered with the baseline
marked not_published, with the evaluation's judgement
baseline recorded in the definition. Measure-level budgets
and responsible departments are not published per measure
and are left unregistered rather than apportioned.

## Stage 3 (Issue #1265): governor's promises

Stage 3 registers Governor Abe Shuichi's promises from the
2026 election bulletin: seven records, one for each numbered
item of the "Seven Futures — Shinshu 2030 Vision" section of
his panel (a heading plus its body text, following the Miyagi
and Fukui heading-plus-body precedents). The panel's headline,
subtitle, vertical slogan and closing statement are statements
of intent, not itemised promises, and are not registered; nor
are the candidate name, photograph or website notice. No item
states a numeric target, a deadline or a funding method, so
all seven are directional commitments, and no official
per-item progress evaluation has been published (the
prefecture's policy evaluation grades the plan's achievement
targets, not the bulletin items), so all seven are
not_assessable.

The bulletin is a single two-page PDF published on the
prefectural election commission's special election site (both
candidates' panels on page 1; page 2 is voting information).
The PDF is the visual (printed) version itself — the
bulletin prints the candidates' submitted manuscripts as-is —
but it is an image PDF with no text layer, so the texts were
transcribed from rendered images with the bodies' line wraps
joined. At stage 3 the file was retrieved again and matched
the stage-1 record exactly (1,870,217 bytes, SHA-256:
5c737f1726053e75ca36b4f0d27dbc23b48c26e7bb41eb862a61d7722f41840d).

All seven promises are linked bidirectionally to nineteen of
the stage-2 plan measures (twenty-one link pairs), inferred
from the item and measure wording; no official
promise-to-measure mapping has been published. Item 5
(investment in the region) is linked for its agriculture /
forestry, nature and farming-village aspects, but its
culture-and-landscape wording has no corresponding measure
and stays unlinked in that part; fifteen measures have no
bulletin counterpart.

## Stage 4 (Issue #1265): prefectural assembly

The assembly package registers the Nagano Prefectural Assembly
(57 statutory seats, 57 current members; term 2023-04-30 to
2027-04-29 as printed on the assembly's own district roster;
six roster groups of 24/13/7/6/5/2 members including the two
unaffiliated members; nine committees — six standing, the
steering committee and two special committees) and two regular
sessions of 2026.

The February 2026 regular session (443rd, 2026-02-13 to
2026-03-16) is registered in full: 97 items — 79 governor
bills (the sixteen FY2026 initial budgets including Bill
No. 1, the general account budget passed with the official
wording "可決" on 2026-03-12; 26 ordinance bills; 21 other
items; the school-consolidation consent; twelve FY2025
supplementary budgets; and the audit-commissioner consent),
eleven member bills (one resolution and ten opinion bills,
all passed on 2026-03-02), one committee bill (the assembly
rules amendment) and six petitions (陳情）, all adopted.
The session's official page states there were no petitions
（請願）. The nine reports on executive decisions （報第）
require no vote and are out of scope.

The September 2026 regular session (445th, 2026-09-24 to
2026-10-14) is registered in full: 88 items — sixteen
governor bills (one supplementary budget, four ordinance
bills, eight other items, the two FY2025 settlement
certifications and one personnel consent), sixteen member
opinion bills, three committee opinion bills, one adopted
petition （請願第18号）, forty newly received petitions
（陳情， 25 adopted and 15 continued) and twelve petitions
referred by earlier sessions whose withdrawal was permitted
on 2026-10-06. The twelve reports （報第） are out of scope
for the same reason as in February.

The two FY2025 settlement certifications (September session
Bills No. 14 and No. 15) were continued for further review
on 2026-10-14, so they are registered as pending with no
decision date and no vote record; they are not recorded as
certified. The fifteen continued petitions are likewise
pending. Both groups are tracked for a status update under
Issue #706 once their conclusions are published.

Nagano publishes only the outcome of each vote. The
assembly's bill pages and the minutes (the "議案等の部"
volumes of the 443rd and 445th sessions, full-text searched)
contain no per-member or per-faction vote table and no
record of the voting method, so votes are registered in the
explicit not-published form (Toyama model): one plenary vote
record per decided item, method unknown, totals null, member
votes empty. 168 vote records cover the 168 decided items.

FY2025 political activity expenses are registered for the
seven factions that published reports (grants are made to
factions, including one-member factions, at 310,000 yen per
member per month under Article 3 of the prefectural
ordinance). Every report reconciles: the nine-category
breakdown sums to the amount charged to the grant, and
granted minus spent equals the printed remainder, for all
seven factions (totals: granted 208,320,000 yen, spent
200,426,218 yen, returned 7,893,782 yen). The registered
spent figure is the amount charged to the grant; for two
factions the reports print a higher total cost, the excess
being self-funded, as documented in their evidence packets.
Receipts are attached to the reports submitted to the chair
but are not published online, so receipt access is recorded
as in-person only. Committee inspections are mentioned in
the assembly's PR magazine and committee chair reports, but
no per-committee inspection report list is published, so no
inspection trips are registered.
