# Statistician Protocol (Walk-Forward, Leakage, Calibration & Trial Control)

**Owner:** Statistician  
**Governing Charter:** [CHARTER.md](CHARTER.md) (Sections 6, 9, 10, 11)

## 1. Four-Timestamp & Completed-Bar Discipline (Section 6.11)
Every bar, event, and signal record separates four distinct timestamps:
1. `signal_time`: Completed bar/event close when raw sensor condition forms.
2. `confirmation_time`: Timestamp when acceptance/reclaim/multi-bar confirmation completes.
3. `decision_time`: Bar close when the superindicator outputs state, pressure, reversal risk, confidence, and invalidation.
4. `earliest_executable_time`: Strictly `>= decision_time + execution_latency` (next bar open or subsequent quote timestamp).

- **Completed-bar rule:** Using the completed decision bar (`signal_time == decision_time == bar_close`) is valid provided execution is simulated at `earliest_executable_time` (next bar `open` or later).
- **Leakage veto:** Any feature window ending after `decision_time`, any `pub_ts`-gated data (`OI`, `GEX`) used before `decision_time >= pub_ts`, or any execution simulated before `earliest_executable_time` triggers an immediate **leakage veto**.

## 2. Split Custody, Validation vs. Sealed Holdout & Purge Formula
- **Validation vs. Sealed Holdout:**
  - `2021-12-01` to `2024-06-30` is **In-Sample (IS)** (~52% of 2021–2026 span).
  - `2024-07-02` to `2026-11-30` (~48%) was touched in Trial #1 (`BASELINE_V1_KILLED`) and is therefore **Validation** (not sealed OOS).
  - Walk-forward folds sit strictly inside `IS + Validation` (`2021-12` – `2026-11`) for ablation and calibration. Any final **sealed holdout** must come from forward data or an untouched pre-registered holdout slice.
- **Purge Formula:**
  $$\text{purge} \ge \text{label\_horizon} + \text{max\_feature\_lag} + \text{pub\_ts\_lag}$$
  Minimum across session boundaries: `24 hours` (1 full session).

## 3. Trial-Count & Eventization Discipline
- Every variant, control, and informal look increments `TRIAL_LEDGER.csv` using the full schema (`trial_id`, `commit_sha`, `dataset_hash`, `parent_trial`, etc.).
- Entries must be **eventized** (first trigger with cooldown and no overlapping same-asset/same-direction position), with **day-clustered bootstrap intervals** reported alongside raw `n` so overlapping ES/NQ trades are not treated as independent observations.

## 4. Calibration & Permutation Standards
- **Fixed calibration buckets are primary** (e.g., `confidence` `[0,20), [20,40), [40,60), [60,80), [80,100]`); equal-count quintiles are diagnostic only.
- Report **points, ticks, and dollars per trade** alongside `R` (split into spread, slippage, and commission).
- **Permutation / Shuffle tests** must preserve session, time-of-day, and regime structure, and report **effect size** (mean R difference vs. shuffled null) alongside p-value.
