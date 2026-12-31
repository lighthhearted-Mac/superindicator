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

## 5. Pre-Trial #2 Diagnostic Freeze (Plex Redundancy Specification)
- **Sample & Partial Sessions:** Full IS RTH days only (`2021-12-01` – `2024-06-30`, excluding 21 partial CME sessions = `644` common full 390m days, `95,312` 5m state rows; minimum `ER x abs_stretch` cell count is `1,417`, so no stratum merge is needed; fallback merges `>=1.5` only if any future cell `< 500`).
- **M0 Control Model (Linear OLS, Refit Per Fold & Bootstrap):**
  - With ROC: `fwd_ret_30m_atr ~ C(hour_et) + C(asset) + vol_pct_20d + roc_20m`
  - Without ROC: `fwd_ret_30m_atr ~ C(hour_et) + C(asset) + vol_pct_20d`
  - `vol_pct_20d`: causal percentile rank of current `ATR_20` within the prior 20 completed full sessions' 5m `ATR_20` distribution for that asset (`<= session_date - 1`).
  - `roc_20m`: `(close_t - close_{t-20}) / atr_20_t` at completed decision bar `t` (`decision_time = ts_event + 1m`).
- **5-Fold CV & Bootstrap:** 5 chronological day-grouped folds inside the `644` IS days with a `24h` (1 full session) purge gap at each boundary; `M0` is refit inside each fold and inside each day-clustered bootstrap resample (`B=1000`).
- **Entry/Exit Price Conventions:** `decision_time = ts_event + 1m`; `earliest_executable_time = next_bar_open` (`entry_price = next_open`); `exit_price = close_{t+30}` (30m horizon); `ATR_20` computed strictly on bars `<= t`.
- **Verdict Mapping (C1, C2, C3):**
  - `C1`: Stretch gradient (`>=2.0` minus `<0.5`) in `trend` (`ER >= 0.45`); `C2`: ER gradient (`trend` minus `balance`) in `abs_stretch >= 1.5`; `C3`: `(C1 in trend) - (C1 in balance)`.
  - **Distinct:** >= 1 primary contrast has `|point| >= 0.05 R` and Holm-adjusted 90% day-clustered CI excludes `0`. **Redundant:** All three 90% CIs lie wholly within `[-0.05 R, +0.05 R]`. **Inconclusive:** Anything else.

## 6. Trial #2 Eventization, Controls & Proposed Economic Continuation Gate
- **Eventization (Deep Corrections):** Generate candidates per `(asset, direction, regime)`, then enforce global per-asset re-arm (must be false on `>=1` completed bar before re-trigger) and one-position-per-asset admission (`cooldown = max(entry + 30m, exit_time)`), logging blocked same-asset/flip triggers to `suppression_log`.
- **Overlap Grouping:** Fixed 30-minute session buckets (`floor(entry_epoch / 1800s)`), no transitive chaining.
- **5 Boring Controls (Identical Timestamps):** (1) `ER` trend state alone, (2) `VWAP` side + `ER` (no stretch), (3) `roc_20m` direction, (4) `abs_stretch` alone, (5) `1,000`-seed random direction distribution (`mean` + `5th/95th` percentiles of `raw_R` and `net_R`).
- **Proposed Economic Continuation Gate (For Integrator Z Ratification):** Continue the 1m / 30m-horizon implementation family only if >= 1 pre-declared asset/cell satisfies all four: (1) 95% day-clustered lower bound of `raw_R > 0`, (2) `mean_raw_R >= 0.75 * asset_cost_R` (approaching asset cost: `0.214 R` ES / `0.097 R` NQ modeled), (3) frequency `>= 0.20` setups/day/asset, and (4) distinct conditional gradient (`>= 0.05 R` Holm-adjusted) over boring controls.
- **Ledger Deduplication:** Deduplicate relayed submissions by `(contributor, timestamp_utc, sha256(content))`.
