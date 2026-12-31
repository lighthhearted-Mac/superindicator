# Roles, Access Matrix & Custody (`ROLES.md`)

**Governing Charter:** [CHARTER.md](CHARTER.md) (Sections 4, 5, 6)  
**Model:** 5 External Collaborators + 1 Internal Runner/Statistician (`Antigravity`)

## 1. Standing Role Assignments

| Seat | Assignee | Standing Role(s) | Admission Ticket | Decision Rights & Mandate |
| --- | --- | --- | --- | --- |
| Internal | **Antigravity** | **Statistician** (+ Local Runner) | Protocol + Baseline + Cost Audit | Guards trial count, leakage, purge/embargo, calibration, and ledger schema; executes local tests; **vetoes** leakage/cost/design defects. |
| External 1 | **Z (GLM via z.ai)** | **Integrator** *(of record)* | Charter Alignment & Decision Custody | Owns hypothesis, `DECISION_LOG.md` tradeoffs, and final merge/park calls (ratifies/rejects `I-1..I-4`). |
| External 2 | **Claude** | **Reviewer / Alternate** | Audit & Design Review | Provisional reviewer (`I-1..I-4` pending Z ratification); not a simultaneous second integrator. |
| External 3 | **Plex** | **Redundancy Prosecutor** & **Executioner** | **Executioner** (Trial #1 audit) | Attacks arithmetic, denominators, cost models, and redundancy; runs IS redundancy diagnostic. |
| External 4 | **Deep** | **Sensor Builder** | **Builder** | Owns ROC alignment, per-stream re-arm / global admission eventization, and overlap grouping. |
| External 5 | **Market Adversary** | **Market Adversary** | **Executioner** (`MA-001`) | Owns trend/balance/liquidation regime stress tests and false-reversal predictions (`MA-001`). |
| Owner / Archivist | **Project Owner** | **Archivist / Custody** | Governance & Ledger Custody | Publishes verified roster & prediction schema; lodges `MA-001` & Deep's prose predictions (`P007`, `P008`) with original timestamps/hashes. |

## 2. Information & OOS Custody Matrix

| Role | Charter & Architecture | Data Provenance & Schema | IS (`2021-12..2024-06`) | Validation (`2024-07-02..2026-11`) | Sealed Holdout (`2026-12-01+`) |
| --- | --- | --- | --- | --- | --- |
| **Sensor Builders / Redundancy / Adversary** | YES | YES (Code-to-data; no parquet redistribution) | Aggregate/CI outputs via Runner | Registered analysis plan required | **NO** |
| **Statistician / Integrator / Archivist** | YES | YES | YES | YES (Audit & Scoring) | **Frozen until final single-shot test** |

## 3. Append-Only & Deduplication Rules
1. **Ledger Deduplication:** Relayed submissions are deduplicated by `(contributor, timestamp_utc, sha256(content))`.
2. **Pre-Diagnostic Prediction Fairness:** `MA-001` and Deep's two prose predictions must be lodged by Owner/Archivist before diagnostic authorization, preserving original submission timestamps and content hashes, or they are forfeited for scoring.
