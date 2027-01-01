# Pre-Diagnostic Corrigendum & Consolidated Z Packet

**Status:** Supersedes `61576b4` (ancestry: `HEAD -> 61576b4 -> e77e6af -> 1141146 -> 6ae603e -> 113f813`). Freeze contents remain **AG-reported until Z verifies this commit**.  
**Holding Rule:** Both the **pre-Trial #2 IS diagnostic** and **Trial #2** remain **HELD** pending Z's verification, power-design decision, and separate authorizations.

---

## 1. Governance Packet

- **`I-1` to `I-4` Verbatim:** **NOT AVAILABLE IN WORKSPACE.** Claude's `I-1` to `I-4` rulings have not been supplied verbatim; Owner or Claude must paste `I-1..I-4` verbatim for Z to ratify or reject.
- **Claude Handover Status:** **NOT EFFECTIVE.** Z (`GLM via z.ai`) remains **Integrator of record**. Claude is recorded in `ROLES.md` as **Reviewer / Alternate**.
- **Roster (`ROLES.md`):** Integrator = **Z (GLM via z.ai)**; Alternate/Reviewer = **Claude**; Statistician & Runner = **Antigravity**; Archivist/Custody = **Project Owner**; Redundancy Prosecutor & Executioner = **Plex**; Sensor Builder (`Builder`) = **Deep**; Market Adversary = **Market Adversary**.
- **Prediction Ledger Snapshot (`PREDICTION_LEDGER.csv`):**
  - Lodged IDs: `P001` (0.80), `P002` (0.75, `PARTIAL`, score `0.50`), `P003` (0.70) — Statistician (`b6fa55f`); `P004` (0.60), `P005` (0.45), `P006` (0.95) — Plex (`1030355`).
  - Pending Owner/Archivist Lodge: `MA-001` (0.70, false reversal = 30m move `>= 0.25 ATR20` against fade; symmetric displacement rule pending) and Deep's two prose predictions (`0.70`, `0.55`). Original timestamps/hashes must be lodged by Owner/Archivist before diagnostic authorization or forfeited.
- **`P005` MDE & No-Decision Status:** At `~380` trend trades (`std ~= 2.56`), naive 80%-power detectable `raw_R ~= 0.37 R` before clustering. `P005` is retained as a **scored forecast only** with **no keep/kill decision** attached.

---

## 2. Sample Waterfall & `76,625` Old-Sample Bridge

### 2.1 Old-Sample Bridge (`76,625` Asymmetric Counts Explained)
| Step | ES | NQ | Pooled | Notes |
| --- | ---: | ---: | ---: | --- |
| Raw 5m grid (`665` IS days, incl. 21 partial) | 51,123 | 51,123 | **102,246** | Identical session calendar |
| Exclude `bar_in_session < 15` warmup (`09:30–09:40 ET`) | 49,128 | 49,128 | **98,256** | `-1,995` per asset |
| Exclude `er.isna()` (`09:45 ET`) | 48,463 | 48,463 | **96,926** | `-665` per asset |
| Exclude `market_state == 'transition'` (`0.30 <= ER < 0.45`) | -10,003 | -10,298 | **-20,301** | **Asymmetric because ES & NQ have different ER distributions** |
| **Old `trial001_state_sample_is` rows** | **38,460** | **38,165** | **76,625** | Reconciled to exact row |

### 2.2 New Diagnostic Waterfall (`84,864` Rows, `2021-12-30` – `2024-06-28`)
| Step | ES | NQ | Pooled | Notes |
| --- | ---: | ---: | ---: | --- |
| Raw 5m grid (`665` IS days) | 51,123 | 51,123 | **102,246** | `644*78 + 18*42 + 3*45` per asset |
| Exclude `21` partial CME sessions (`< 390` 1m bars -> `644` days) | 50,232 | 50,232 | **100,464** | `78` rows/asset-day |
| Exclude `bar_in_session < 15` (`09:30, 09:35, 09:40 ET`) | 48,300 | 48,300 | **96,600** | `75` rows/asset-day |
| Exclude `er.isna()` (`09:45 ET`) | 47,656 | 47,656 | **95,312** | **74 rows/asset-day** (`09:50..15:55 ET`) |
| Exclude exit-bar start `> 15:55:00 ET` (`15:30..15:55 ET` decisions) | 43,792 | 43,792 | **87,584** | `68` rows/asset-day (`09:50..15:25 ET`) |
| Exclude first `20` full sessions (`2021-12-01..2021-12-29`) for `vol_bin_5` | **42,432** | **42,432** | **84,864** | **624 full days** (`2021-12-30` – `2024-06-28`) |

- **Statistician Amendment on Volatility Warmup:** Exact `20` prior full sessions excluded (instead of `min 15`) so every retained day has a complete 20-session same-slot distribution.
- **Final `84,864`-Row `ER x abs_stretch` Cell Counts (Minimum cell = `1,227`):**
  - `[0, 0.5)`: `13,476` balance | `2,945` transition | `1,302` trend
  - `[0.5, 1.0)`: `15,271` balance | `3,137` transition | `1,227` trend
  - `[1.0, 1.5)`: `17,011` balance | `3,422` transition | `1,410` trend
  - `[1.5, 2.0)`: `10,786` balance | `3,570` transition | `2,145` trend
  - `>= 2.0`: `3,333` balance | `2,903` transition | `2,926` trend

---

## 3. Timestamp, Feature Granularity & Label Freeze

- **Schema Proof (`GLBX.MDP3`, `ohlcv-1m`):** `ts_event` is 1m bar-open UTC (`14:30:00Z` = `09:30:00 ET`).
- **Bar Granularity & Session Reset:** `ATR20`, `ER20`, `displacement20`, and `ROC20` are computed on **1-minute RTH bars (`09:30–15:59 ET`)**, **resetting at each RTH session open (`09:30:00 ET`)** (no overnight carryover).
- **Decision, Entry & Exit:** `decision_time` = close of completed 1m bar ending on a 5m grid mark; **`entry_latency = 0` additional bars** (`entry = next 1m bar open`); `exit = open of 1m bar starting 30m after entry bar start`. **Exit-bar start must be `<= 15:55:00 ET`** (15:30 decision would require 16:00 bar open outside RTH and is excluded).
- **Outcome:** $y = \text{sign}(\text{signed\_stretch}) \cdot (\text{exit\_price} - \text{entry\_price}) / (1.5 \cdot \text{ATR}_{20,\text{decision}})$.

---

## 4. Diagnostic Model, Inference & Power-Design Decision

- **M0 & Bootstrap:** OLS with `13` half-hour TOD dummies, `asset` dummy, `vol_bin_5` (same 5m slot in prior 20 sessions, `5` quintile bins), with and without `roc_aligned = sign(stretch) * ROC20` (`sign(ROC20) == sign(stretch)` reported separately); `5` contiguous month-block folds + 1-session purge; `B = 10,000` day-clustered bootstrap resamples (`M0` refit inside each).
- **MDE Withdrawal & Per-Contrast MDEs:**
  - **Explicitly withdrawn:** Prior `0.0890 R` figure (was a 1-arm pooled mean MDE, not applicable to 2-arm contrasts).
  - **Extreme-cell `C1–C3` MDEs (80% power, `alpha=0.05` two-sided before Holm, `std_raw_R=2.4623`, day-clustered `DEFF=1.5`, `N_eff <= 1,248`/arm):**
    - `C1`: `SE = 0.1087 R`, **`MDE = 0.3042 R`** (`N_eff = 1248, 872.7`)
    - `C2`: `SE = 0.0986 R`, **`MDE = 0.2760 R`** (`N_eff = 1248, 1248`)
    - `C3`: `SE = 0.1468 R`, **`MDE = 0.4109 R`**
  - **Outcome-Blind Alternative Estimands (80% power, `alpha=0.05`, `std_raw_R=2.4623`, `N_eff = 84,864 / 11.0 = 7,715`):**
    - **Continuous standardized (`z_stretch`, `z_er`, `z_stretch*z_er`):** **`MDE = 0.0785 R`** per 1 SD.
    - **Ordinal slope across 5 stretch strata (`0..4`):** **`MDE = 0.0614 R`** per stratum.
  - **Decision Gate for Z & Plex:** Either retain `C1–C3` explicitly as low-information estimation (cannot support sensor promotion, removal, or economic continuation) OR adopt the **ordinal/continuous** estimand before authorizing the run.

---

## 5. Eventization, Economic Gate & Required Status Language

- **Eventization (Trial #2):** Per `(asset, direction, regime)` candidate generation; per-stream re-arm (`>= 1` false completed bar); global 1-position-per-asset admission; cooldown `decision_time >= max(entry + 30m, exit_time)`; `suppression_log` (overlap, flip, cooldown, re-arm); fixed `30m` overlap buckets; `>= 1,000` random-direction seeds.
- **Economic Gate:** `trend` continuation & `balance` fade at `|stretch| >= 1.5`, separately for ES & NQ on eventized IS Trial #2: `>= 500` events across `>= 100` days per asset-cell, `mean_raw_R >= 0.75 * asset_cost_R`, `95%` day-clustered LB `> 0`, distinct conditional gradient `>= 0.05 R` with LB `> 0` after multiplicity control; NQ unresolved until NQ BBO measured.
- **Status Language:**
  - **Licence:** Exposure removed from controlled surfaces; rights and external copies unresolved.
  - **December Custody:** Controlled dataset maximum timestamp attested (`2026-11-30 23:59:00+00:00`, `has_dec_2026 = False`); no broader non-inspection claim.
  - **Verification Status:** Freeze contents **AG-reported until Z verifies this corrigendum commit**.

---

## 6. Named-Contrast MDEs, Endpoint Timestamps & One-Bar Latency Sensitivity (Corrigendum Addendum)

- **Primary Estimand Redesign (Adopted Subject to Plex Ratification):**
  - Primary model: `y ~ controls + stretch_c * C(ER strata)`, where `stretch_c = |stretch| - 1.0`.
  - Holm family: `{trend_stretch_slope, balance_stretch_slope, trend_minus_balance_slope_diff}` (`alpha = 0.05` FWER), with verdict keyed to `trend_minus_balance_slope_diff` (`|point| >= 0.05 R/sigma` + Holm `p < 0.05` for `Distinct`; unadjusted 90% CI within `±0.05 R/sigma` for `Redundant`). `C1–C3` (`4.98%`, `22.61%`, `24.79%` of rows) are descriptive only.
- **Outcome-Blind Named-Contrast MDEs (`reports/named_contrast_mdes.json`, `N=84,864`, `624` days, `std_raw_R=2.4623`, cluster-cov `R_d(rho=0.075)`, 80% power):**
  1. `balance_stretch_slope` (`R per 1σ |stretch|`): `se_clust=0.0243`, `DEFF=2.07`, `N_eff=41,048.3`, `MDE_unadj=0.0681 R/σ`, `MDE_holm_rank1=0.0787 R/σ`.
  2. `trend_stretch_slope` (`R per 1σ |stretch|`): `se_clust=0.0355`, `DEFF=1.21`, `N_eff=70,199.6`, `MDE_unadj=0.0994 R/σ`, `MDE_holm_rank1=0.1147 R/σ`.
  3. `trend_minus_balance_slope_diff` (**PRIMARY**, `R per 1σ |stretch|`): `se_clust=0.0390`, `DEFF=1.15`, `N_eff=74,003.9`, `MDE_unadj=0.1094 R/σ`, `MDE_holm_rank1=0.1263 R/σ`.
  4. `er_level_diff_at_stretch_1.0` (**SECONDARY**, `R`): `se_clust=0.0357`, `DEFF=1.18`, `N_eff=71,630.6`, `MDE_unadj=0.1001 R`, `MDE_holm_rank1=0.1155 R`.
  5. `continuous_z_stretch_x_z_er` (**SENSITIVITY**, `R per 1 SD*1 SD`): `se_clust=0.0086`, `DEFF=1.19`, `N_eff=71,332.6`, `MDE_unadj=0.0240 R`, `MDE_holm_rank1=0.0277 R`.
  *(Sensitivity at `rho=0.05` and `rho=0.10` is recorded in `reports/named_contrast_mdes.json`; `with_roc` MDEs will be reported alongside `without_roc` in the diagnostic.)*
- **Exact Endpoint Timestamps (1m RTH Bars, Inclusive of Decision Bar):**
  - At `decision_time = 09:50:00 ET` (close of `ts_event = 09:49:00` bar), `ATR20`, `ER20`, `displacement20`, and `ROC20` use the 20 completed 1m bars `[09:30:00, 09:50:00)` (bar opens `09:30:00` through `09:49:00` inclusive), with zero post-`09:50:00` data.
- **One-Bar Latency Sensitivity Specification:**
  - Mandatory sensitivity arm before any economic claim: `entry_time = decision_time + 1m` (open of 1m bar starting 1m after `decision_time`), `exit_time = entry_time + 30m` (exit-bar start `<= 15:55:00 ET`).
