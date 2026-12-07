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
