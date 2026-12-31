# Statistician Protocol (Walk-Forward, Leakage, Calibration & Trial Control)

**Owner:** Statistician (`Antigravity`)  
**Governing Charter:** [CHARTER.md](CHARTER.md) (Sections 6, 9, 10, 11)  
**Superseding Freeze:** [CORRIGENDUM_PRE_DIAGNOSTIC.md](CORRIGENDUM_PRE_DIAGNOSTIC.md)

## 1. Four-Timestamp, Completed-Bar & Exit Conventions (Section 6.11)
Proven on `GLBX_ES_v0_ohlcv1m` / `GLBX_NQ_v0_ohlcv1m` (`GLBX.MDP3`, `ohlcv-1m`): `ts_event` is the **1-minute bar-open UTC timestamp** (`14:30:00+00:00` = `09:30:00 ET` 1m bar):
1. `decision_time`: Close of the completed 1-minute bar ending on a 5-minute grid mark (e.g. `09:49:00` 1m bar closes at `09:50:00 ET`).
2. `signal_time <= decision_time`, `confirmation_time <= decision_time`.
3. `earliest_executable_time = entry_time`: Open of the next 1-minute bar after stated latency (`09:50:00 ET` open).
4. `exit_time = entry_time + 30m`: Open of the 1-minute bar starting `30` minutes after entry bar start (`10:20:00 ET` open). Labels crossing `16:00 ET` RTH close are excluded.
5. `ATR20`: Computed strictly from completed 1-minute bars at or before `decision_time`.

- **Leakage veto:** Any feature window ending after `decision_time`, any `pub_ts`-gated data used before `decision_time >= pub_ts`, or any execution simulated before `earliest_executable_time` triggers an immediate **leakage veto**.

## 2. Split Custody, Validation vs. Sealed Holdout & Purge Formula
- **IS:** `2021-12-01` – `2024-06-30` (~52%; `665` RTH days, `644` full 390m days after excluding 21 partial CME sessions).
- **Validation (Touched in Trial #1):** `2024-07-02` – `2026-11-30` (~48%; no longer sealed OOS).
- **Purge Formula:** $\text{purge} \ge \text{label\_horizon} + \text{max\_feature\_lag} + \text{pub\_ts\_lag}$ (minimum `24 hours` / 1 full session).

## 3. Pre-Trial #2 Diagnostic Freeze (Plex IS Redundancy Specification)
- **Sample:** Full IS RTH days only (`644` days minus `20` prior-session volatility warmup days = **`624` days**, **`84,864` rows** = `42,432` ES + `42,432` NQ).
- **Outcome (`y`):** Continuation-positive forward return in `1.5 * ATR20` risk units:
  $$y = \text{sign}(\text{signed\_stretch}) \cdot \frac{\text{exit\_price} - \text{entry\_price}}{1.5 \cdot \text{ATR}_{20,\text{decision}}}$$
- **ROC Covariate vs. Direction Control (Named Separately):**
  - `ROC20 = (close_decision - close_{decision-20m}) / ATR20_at_decision`
  - **M0 covariate (`roc_aligned`):** `sign(signed_stretch) * ROC20` (continuous, ATR-normalized).
  - **Deep direction control (Trial #2):** `sign(ROC20) == sign(signed_stretch)` (boolean match).
- **M0 Control Models (Linear OLS, Refit Per Fold & Bootstrap):**
  - With ROC: `y ~ C(tod_30m_13) + C(asset) + C(vol_bin_5) + roc_aligned`
  - Without ROC: `y ~ C(tod_30m_13) + C(asset) + C(vol_bin_5)`
  - `C(tod_30m_13)`: 13 half-hour RTH session dummies (`09:30–16:00 ET`).
  - `C(vol_bin_5)`: decision-time `ATR20` ranked against the **same 5-minute slot in the prior 20 completed full sessions** (minimum `15` prior sessions), discretized into `5` quintile bins.
- **5-Fold Purged CV & Bootstrap:** **5 contiguous month-block folds** inside IS with a **1-session purge** at boundaries. **`B = 10,000`** day-clustered bootstrap resamples (`M0` refit inside each resample).
- **Primary Contrasts & Inference Mapping (C1, C2, C3):**
  - `C1`: `|stretch| >= 2.0` minus `< 0.5` in `trend` (`ER >= 0.45`); `C2`: `trend` minus `balance` (`< 0.30`) in `|stretch| >= 1.5`; `C3`: `(C1 in trend) - (C1 in balance)`.
  - **Distinct:** Holm-adjusted two-sided bootstrap `p < 0.05` for `>= 1` contrast AND `|point| >= 0.05 R` (displayed intervals Bonferroni-adjusted).
  - **Redundant:** All three unadjusted `90%` intervals wholly within `[-0.05 R, +0.05 R]`.
  - **Inconclusive:** Anything else (predeclared estimation-first).
  - **Per-Contrast MDE (80% power, `alpha=0.05`, `std_raw_R=2.4623`, day-clustered):** `C1 = 0.3042 R`, `C2 = 0.2760 R`, `C3 = 0.4109 R`.

## 4. Trial #2 Eventization, Controls & Economic Continuation Gate
- **Eventization (Deep Freeze):** Generate candidates per `(asset, direction, regime)` stream; re-arm **per stream** (`C_{a,d,r}` must become false on `>=1` completed bar before re-triggering that stream); admit **globally per asset** (`1` open position per asset, cooldown `decision_time >= max(entry + 30m, exit_time)`), logging overlap, flip, cooldown, and re-arm failures to `suppression_log`.
- **Overlap Grouping:** Fixed `30`-minute session buckets (`floor(entry_epoch / 1800s)`), no transitive chaining.
- **5 Boring Controls (Identical Timestamps):** (1) `ER` trend state alone, (2) `VWAP` side + `ER` (no stretch), (3) `sign(ROC20) == sign(stretch)` direction control, (4) `|stretch|` alone, (5) `>= 1,000`-seed random direction distribution (`mean`, `p5`, `p95` of `raw_R` and `net_R`).
- **Economic Continuation Gate (Adopted Plex + Z + Statistician Rule):**
  - **Cells:** `trend` continuation and `balance` fade at `|stretch| >= 1.5`, separately for `ES` and `NQ`, resolved on **eventized IS Trial #2**.
  - **Continuation Criteria (all required in >= 1 asset-cell):** (1) `>= 500` events across `>= 100` days, (2) `mean_raw_R >= 0.75 * asset_cost_R`, (3) `95%` day-clustered lower bound `> 0`, (4) distinct conditional gradient `>= 0.05 R` with lower bound `> 0` after multiplicity control. **NQ branch remains unresolved** until NQ BBO spread and slippage are measured.
- **Ledger Deduplication:** Deduplicate relayed submissions by `(contributor, timestamp_utc, sha256(content))`.
