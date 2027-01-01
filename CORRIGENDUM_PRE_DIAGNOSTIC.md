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

## 6. Overlap-Aware Named-Contrast MDEs, Endpoint Formulas & Latency Sample (Corrigendum Addendum)

- **Primary Estimand Redesign & Unreachability Disclosure (Adopted Subject to Plex Ratification):**
  - Primary model: `y ~ controls + stretch_c * C(ER strata)`, where `stretch_c = |stretch| - 1.0`, `balance` (`ER < 0.30`) is the reference stratum, `transition` (`0.30 <= ER < 0.45`) is modeled via `d_trans` and `stretch_c * d_trans`, and `trend` (`ER >= 0.45`) is contrasted directly against `balance`.
  - Secondary contrast `er_level_diff_trend_minus_balance_at_stretch_1.0` explicitly tests `trend - balance` at `|stretch| = 1.0` (`stretch_c = 0`), with transition modeled separately.
  - Holm family (`alpha = 0.05` FWER): `{trend_stretch_slope, balance_stretch_slope, trend_minus_balance_slope_diff}`.
  - **Explicit Power Disclosure for Plex Ratification:** Even under overlap-aware `SE ≈ 0.059–0.060 R/σ`, the 90% CI half-width is `~0.097–0.099 R/σ`, so **`Redundant` (`90% CI wholly inside ±0.05 R/σ`) is unreachable**. This diagnostic can detect a large slope difference (`~0.19 R/σ` at 80% power; `~0.14 R/σ` Holm rank-1 significance threshold) or estimate it imprecisely; it cannot certify redundancy at `±0.05 R/σ`.
  - **Descriptive `C1–C3` Row Shares (`N = 84,864`):**
    - `C1`: `4,228` rows (**`4.98%`**) — `(er >= 0.45) & ((abs_stretch >= 2.0) | (abs_stretch < 0.5))`
    - `C2`: `19,190` rows (**`22.61%`**) — `((er >= 0.45) | (er < 0.30)) & (abs_stretch >= 1.5)`
    - `C3`: `21,037` rows (**`24.79%`**) — `((er >= 0.45) | (er < 0.30)) & ((abs_stretch >= 2.0) | (abs_stretch < 0.5))`

- **Overlap-Aware Cluster-Sandwich Methodology (`src/compute_named_mdes.py`, `reports/named_contrast_mdes.json`):**
  - **Cluster unit:** `session_date` (`624` full RTH days, pooling ES and NQ so same-asset overlap and cross-asset contemporaneous/lagged dependence are both captured).
  - **Sandwich formula:** $V_{\text{overlap}} = \sigma^2 (X^\top X)^{-1} \left(\sum_{d=1}^{624} X_d^\top \Omega_d X_d\right) (X^\top X)^{-1}$, where $\sigma = 2.4623$ (Trial #1 IS pooled `raw_R` SD) and for lag $k = |t_i - t_j| / 5\text{ min}$ within day $d$:
    - Same asset ($a_i = a_j, i \neq j$): $\Omega_d(i,j) = \rho_{\text{day}} + (1 - \rho_{\text{day}})\max(0, 1 - k/6)$ (gives `5/6 = 0.8333` at $k=1$ before $\rho_{\text{day}}$).
    - Cross asset ($a_i \neq a_j$): $\Omega_d(i,j) = \rho_{\text{day}} + (1 - \rho_{\text{day}})\,c_{\text{cross}}\max(0, 1 - k/6)$.
    - Primary kernel: `c_cross = 0.75, rho_day = 0.02` (`min_eig(Omega_d) = 0.000674 > 0`, guaranteed PSD). Sensitivities: `overlap_low` (`0.50, 0.00`) and `overlap_high` (`0.90, 0.05`) in `reports/named_contrast_mdes.json`.

- **Outcome-Blind Overlap-Aware MDEs (`overlap_primary`: `c_cross=0.75, rho_day=0.02`, 80% power):**
  - **Without `roc_aligned` (`without_roc`):**
    1. `balance_stretch_slope` (`R/σ`): `se_naive=0.0169`, `se_overlap=0.0390`, `DEFF=5.32`, `N_eff=15,957.3`, `90% CI hw=0.0642`, `Holm-1 sig=0.0934`, `MDE_unadj=0.1093`, `MDE_holm1=0.1262`.
    2. `trend_stretch_slope` (`R/σ`): `se_naive=0.0322`, `se_overlap=0.0562`, `DEFF=3.04`, `N_eff=27,938.9`, `90% CI hw=0.0925`, `Holm-1 sig=0.1346`, `MDE_unadj=0.1575`, `MDE_holm1=0.1818`.
    3. `trend_minus_balance_slope_diff` (**PRIMARY**, `R/σ`): `se_naive=0.0365`, `se_overlap=0.0599`, `DEFF=2.70`, `N_eff=31,380.9`, `90% CI hw=0.0986`, `Holm-1 sig=0.1435`, `MDE_unadj=0.1680`, `MDE_holm1=0.1939`.
    4. `er_level_diff_trend_minus_balance_at_stretch_1.0` (**SECONDARY**, `R`): `se_naive=0.0328`, `se_overlap=0.0546`, `DEFF=2.77`, `N_eff=30,688.8`, `90% CI hw=0.0898`, `Holm-1 sig=0.1306`, `MDE_unadj=0.1529`, `MDE_holm1=0.1765`.
    5. `continuous_z_stretch_x_z_er` (**SENSITIVITY**, `R per 1 SD*1 SD`): `se_naive=0.0079`, `se_overlap=0.0138`, `DEFF=3.10`, `N_eff=27,417.9`, `90% CI hw=0.0227`, `Holm-1 sig=0.0331`, `MDE_unadj=0.0387`, `MDE_holm1=0.0447`.
  - **With `roc_aligned = sign(signed_stretch) * ROC20` (`with_roc`, computed outcome-blind from 1m OHLCV):**
    1. `balance_stretch_slope` (`R/σ`): `se_naive=0.0173`, `se_overlap=0.0414`, `DEFF=5.71`, `N_eff=14,858.4`, `90% CI hw=0.0682`, `Holm-1 sig=0.0992`, `MDE_unadj=0.1161`, `MDE_holm1=0.1341`.
    2. `trend_stretch_slope` (`R/σ`): `se_naive=0.0336`, `se_overlap=0.0588`, `DEFF=3.06`, `N_eff=27,751.1`, `90% CI hw=0.0967`, `Holm-1 sig=0.1407`, `MDE_unadj=0.1647`, `MDE_holm1=0.1902`.
    3. `trend_minus_balance_slope_diff` (**PRIMARY**, `R/σ`): `se_naive=0.0369`, `se_overlap=0.0590`, `DEFF=2.56`, `N_eff=33,185.2`, `90% CI hw=0.0970`, `Holm-1 sig=0.1412`, `MDE_unadj=0.1653`, `MDE_holm1=0.1908`.
    4. `er_level_diff_trend_minus_balance_at_stretch_1.0` (**SECONDARY**, `R`): `se_naive=0.0347`, `se_overlap=0.0576`, `DEFF=2.76`, `N_eff=30,789.0`, `90% CI hw=0.0947`, `Holm-1 sig=0.1378`, `MDE_unadj=0.1613`, `MDE_holm1=0.1862`.
    5. `continuous_z_stretch_x_z_er` (**SENSITIVITY**, `R per 1 SD*1 SD`): `se_naive=0.0081`, `se_overlap=0.0136`, `DEFF=2.83`, `N_eff=29,993.3`, `90% CI hw=0.0224`, `Holm-1 sig=0.0326`, `MDE_unadj=0.0381`, `MDE_holm1=0.0440`.

- **Continuous Interaction Scale Reconciliation:**
  - On `84,864` rows: `SD(|stretch|) = 0.6692`, `SD(ER) = 0.1628`, `mean(ER | trend) = 0.5521`, `mean(ER | balance) = 0.1390`, `ER separation = 0.4131`.
  - Conversion factor: `0.4131 / (0.1628 * 0.6692) = 3.7925`. Thus `0.0447 R` (`without_roc` Holm-1 MDE) corresponds to `0.0447 * 3.7925 = 0.1695 R/σ` (vs `0.1939 R/σ` for `trend_minus_balance_slope_diff`; the `1.14x` ratio reflects pooling transition rows linearly vs contrasting outer strata).

- **Formula-Level Feature Endpoint Timestamps (`bar_in_session` 21..356, e.g., `ts_event = 09:50:00 ET` bar closing at `09:51:00 ET`):**
  - `displacement20`: `|close[09:50:00] - close[09:30:00]|` (`bar 21` minus `bar 1`).
  - `ER20`: `displacement20 / sum_{j=09:31:00}^{09:50:00} |close[j] - close[j-1m]|` (bars `09:30:00` through `09:50:00` inclusive; 20 1m returns).
  - `ATR20`: `mean_{j=09:31:00}^{09:50:00} TR[j]` (20 1m true ranges using `bar 2..21` so `prev_close` starts at `09:30:00`).
  - `ROC20`: `(close[09:50:00] - close[09:30:00]) / ATR20[09:50:00]`.

- **One-Bar Latency Sensitivity Sample:**
  - `entry = next_ts + 1m` and `exit = entry + 30m` with exit-bar start `<= 15:55:00 ET` drops `15:25` decision rows (`15:25` -> `entry 15:27` -> `exit 15:57 > 15:55`). The 1-bar latency sensitivity therefore uses the reduced **`83,616`-row sample** (`67` rows/asset-day, `09:50..15:20 ET`).
