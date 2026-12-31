# Roles, Access Matrix & Custody (`ROLES.md`)

**Governing Charter:** [CHARTER.md](CHARTER.md) (Sections 4, 5, 6)  
**Model:** 5 External Collaborators + 1 Internal Runner/Statistician (`Antigravity`)

## 1. Standing Role Assignments

| Seat | Assignee | Standing Role(s) | Admission Ticket | Decision Rights & Mandate |
| --- | --- | --- | --- | --- |
| Internal | Antigravity | **Statistician** (+ Local Runner) | Protocol + Baseline + Cost Audit | Guards trial count, leakage, purge/embargo, calibration, and ledger schema; executes local tests; **vetoes** leakage/cost/design defects. |
| External 1 | **GLM (via z.ai)** | **Integrator** | Charter Alignment & Decision Custody | Owns hypothesis, `DECISION_LOG.md` tradeoffs, and final merge/park calls (not a vote counter). |
| External 2 | **Plex** | **Redundancy Prosecutor** & **Executioner** | **Executioner** (Trial #1 audit) | Attacks arithmetic, denominators, cost models, and redundancy; runs boring controls and kills redundant sensors. |
| External 3 | `[PENDING_USER_ASSIGNMENT]` | **Blind Designer** *(then Sensor Builder)* | **Blind Designer** (pre-charter packet) | Must submit blind design packet (`blind_design/`) **before** reading `CHARTER.md` or `src/baseline.py`. |
| External 4 | `[PENDING_USER_ASSIGNMENT]` | **Execution Skeptic** & **Market Adversary** | **Executioner** | Produces NQ BBO/cost proof; attacks fills, spread, slippage, and trend/liquidation regimes. |
| External 5 | `[PENDING_USER_ASSIGNMENT]` | **Archivist** (+ Sensor Builder) | **Replicator** / **Builder** | Maintains decision/trial/prediction ledgers, commit SHA provenance, and minority reports. |

## 2. Information & OOS Custody Matrix

| Role | Charter & Architecture | Data Provenance & Schema | IS (`2021-12..2024-06`) | Validation (`2024-07-02..2026-11`) | Sealed Holdout (`2026-12-01+`) |
| --- | --- | --- | --- | --- | --- |
| **Blind Designer (pre-submission)** | **NO** | Problem statement only | **NO** | **NO** | **NO** |
| **Sensor Builders / Redundancy / Adversary / Skeptic** | YES | YES | YES (`trial001_*_is.parquet`) | Registered analysis plan required | **NO** |
| **Statistician / Archivist / Integrator** | YES | YES | YES | YES (Audit & Scoring) | **Frozen until final single-shot test** |

## 3. Append-Only & Blindness Rules
1. **Blind Designer Isolation:** External 3's blind packet must be timestamped and archived before External 3 is granted repo/charter access.
2. **Pre-Test Predictions Required:** Before **Trial #2** runs, all 5 external collaborators must record timestamped predictions in `PREDICTION_LEDGER.csv`.
3. **Ledger Integrity:** `TRIAL_LEDGER.csv`, `PREDICTION_LEDGER.csv`, and `DECISION_LOG.md` are strictly append-only (no row deletions or silent edits; corrections append a new superseding row).
