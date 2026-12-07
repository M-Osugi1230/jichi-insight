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
