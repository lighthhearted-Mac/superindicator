# Statistician Protocol (Walk-Forward, Leakage, Calibration & Trial Control)

**Owner:** Statistician (`Antigravity`)  
**Governing Charter:** [CHARTER.md](CHARTER.md) (Sections 6, 9, 10, 11)

## 1. Four-Timestamp, Completed-Bar & Exit Conventions (Section 6.11)
Proven on `GLBX_ES_v0_ohlcv1m` / `GLBX_NQ_v0_ohlcv1m` (`GLBX.MDP3`, `ohlcv-1m`): `ts_event` is the **1-minute bar-open UTC timestamp** (e.g. `2022-01-06 14:50:00+00:00` = `09:50:00 ET` 1m bar `[09:50, 09:51)`):
1. `signal_time = ts_event + 1m` (completed 1m bar close on the 5m grid, e.g. `09:51:00 ET`).
2. `confirmation_time <= decision_time` (`= decision_time` when no multi-bar reclaim exists).
3. `decision_time = ts_event + 1m` (completed 1m bar close).
4. `earliest_executable_time = next_bar_open = decision_time` (`open` of the `09:51:00 ET` 1m bar).
5. `exit_time = entry_time + 30m` (`open` of the 1m bar 30 minutes after entry bar start, e.g. `10:21:00 ET`).

- **Leakage veto:** Any feature window ending after `decision_time`, any `pub_ts`-gated data used before `decision_time >= pub_ts`, or any execution simulated before `earliest_executable_time` triggers an immediate **leakage veto**.

## 2. Split Custody, Validation vs. Sealed Holdout & Purge Formula
- **IS:** `2021-12-01` – `2024-06-30` (~52%; `665` RTH days, `644` full 390m days after excluding 21 partial CME sessions).
- **Validation (Touched in Trial #1):** `2024-07-02` – `2026-11-30` (~48%; no longer sealed OOS).
- **Purge Formula:** $\text{purge} \ge \text{label\_horizon} + \text{max\_feature\_lag} + \text{pub\_ts\_lag}$ (minimum `24 hours` / 1 full session).

## 3. Pre-Trial #2 Diagnostic Freeze (Plex IS Redundancy Specification)
- **Sample:** Full IS RTH days only (`644` days minus `20` prior-session volatility warmup days = **`624` days**, **`84,864` rows** = `42,432` ES + `42,432` NQ across `68` eligible 5m grid marks `09:50..15:25 ET`).
- **Outcome (`y_cont_R`):** Continuation-positive forward return in `1.5 * ATR20` risk units:
  $$y_{\text{cont},R} = \text{sign}(\text{signed\_stretch}) \cdot \frac{\text{open}_{\text{entry}+30m} - \text{open}_{\text{entry}}}{1.5 \cdot \text{ATR}_{20,\text{decision}}}$$
- **ROC Covariate vs. Direction Control (Named Separately):**
  - `ROC20 = (close_decision - close_{decision-20m}) / ATR20_at_decision`
  - **M0 covariate (`roc_aligned`):** `sign(signed_stretch) * ROC20` (continuous, ATR-normalized).
  - **Deep direction control (Trial #2):** `sign(ROC20) == sign(signed_stretch)` (boolean match).
- **M0 Control Models (Linear OLS, Refit Per Fold & Bootstrap):**
  - With ROC: `y_cont_R ~ C(tod_30m) + C(asset) + C(vol_bin_5) + roc_aligned`
  - Without ROC: `y_cont_R ~ C(tod_30m) + C(asset) + C(vol_bin_5)`
  - `C(tod_30m)`: 30-minute RTH session buckets.
  - `C(vol_bin_5)`: 5 quantile bins of `ATR20` computed within the **same `tod_30m` bucket over the prior 20 completed full sessions** (`<= session_date - 1`).
- **5-Fold Purged CV & Bootstrap:** 5 chronological day-grouped folds inside the `624` IS days (`24h` purge at each boundary). **`B = 10,000`** day-clustered bootstrap resamples (refitting `M0` inside each fold/resample).
- **Primary Contrasts & Inference Mapping (C1, C2, C3):**
  - `C1`: Stretch gradient (`|stretch| >= 2.0` minus `< 0.5`) in `trend` (`ER >= 0.45`).
  - `C2`: ER gradient (`trend >= 0.45` minus `balance < 0.30`) in `|stretch| >= 1.5`.
  - `C3`: Interaction `(C1 in trend) - (C1 in balance)`.
  - **Distinct:** At least one of `C1–C3` has Holm-adjusted two-sided bootstrap `p < 0.05` AND `|point| >= 0.05 R` (displayed intervals Bonferroni-adjusted).
  - **Redundant (Intersection-Union Equivalence):** All three unadjusted `90%` day-clustered intervals lie wholly inside `[-0.05 R, +0.05 R]`.
  - **Inconclusive:** Anything else (estimation-first; `0.05 R` margin is not widened).

## 4. Trial #2 Eventization, Controls & Economic Continuation Gate
- **Eventization (Deep Freeze):** Generate candidates per `(asset, direction, regime)` stream; re-arm **per stream** (`C_{a,d,r}` must become false on `>=1` completed bar before re-triggering that stream); admit **globally per asset** (one open position per asset, cooldown `= max(entry + 30m, exit_time)`), logging blocked same-asset and flip triggers to `suppression_log`.
- **Overlap Grouping:** Explicitly frozen to **fixed 30-minute session buckets** (`floor(entry_epoch / 1800s)`), no transitive chaining.
- **5 Boring Controls (Identical Timestamps):** (1) `ER` trend state alone, (2) `VWAP` side + `ER` (no stretch), (3) `sign(ROC20) == sign(stretch)` direction control, (4) `|stretch|` alone, (5) `1,000`-seed random direction distribution (`mean`, `p5`, `p95` of `raw_R` and `net_R`).
- **Economic Continuation Gate (Adopted Plex + Z + Statistician Rule):**
  - **Cells:** `trend` continuation and `balance` fade, each at `|stretch| >= 1.5`, separately for `ES` and `NQ`.
  - **Resolution Sample:** Eventized IS **Trial #2** (`0.20`/day/asset remains a kill floor only).
  - **Continuation Criteria (all required in >= 1 asset-cell):** (1) `>= 500` events across `>= 100` days per asset-cell, (2) `mean_raw_R >= 0.75 * asset_cost_R`, (3) 95% day-clustered `raw_R` lower bound `> 0`, (4) distinct conditional gradient `>= 0.05 R` with lower bound `> 0` after multiplicity control. **NQ branch remains unresolved** until NQ BBO spread and slippage are measured.
- **Ledger Deduplication:** Deduplicate relayed submissions by `(contributor, timestamp_utc, sha256(content))`.
