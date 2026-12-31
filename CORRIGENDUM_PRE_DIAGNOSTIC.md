# Pre-Diagnostic Corrigendum & Consolidated Z Packet

**Status:** Supersedes prior freeze summaries. Freeze contents are **AG-reported until Z verifies this commit**.  
**Holding Rule:** Both the **pre-Trial #2 IS diagnostic** and **Trial #2** remain **HELD** pending Z's verification and explicit separate authorizations.

---

## 1. Governance Packet

- **`I-1` to `I-4` Verbatim:** **NOT AVAILABLE IN WORKSPACE.** Claude's `I-1` to `I-4` rulings have not been supplied verbatim to this repository; Owner or Claude must paste `I-1..I-4` verbatim for Z to ratify or reject. (Integrator's `R-1..R-5` and `INT-R1` are recorded from `INTEGRATOR_REVIEW_2026-12-31.md`.)
- **Claude Handover Status:** **NOT EFFECTIVE.** Z (`GLM via z.ai`) remains **Integrator of record**. Claude is recorded in `ROLES.md` as **Reviewer / Alternate**, not a simultaneous second integrator.
- **Roster (`ROLES.md`):**
  - **Integrator:** Z (`GLM via z.ai`)
  - **Alternate / Reviewer:** Claude
  - **Statistician & Local Runner:** Antigravity
  - **Archivist / Custody:** Project Owner
  - **Redundancy Prosecutor & Executioner:** Plex
  - **Sensor Builder (`Builder`):** Deep
  - **Market Adversary:** Market Adversary
- **Prediction Ledger Snapshot (`PREDICTION_LEDGER.csv` at `e77e6af`):**
  - Verified lodged IDs: `P001` (0.80), `P002` (0.75, `PARTIAL`, score `0.50`), `P003` (0.70) — Statistician (`b6fa55f`); `P004` (0.60), `P005` (0.45), `P006` (0.95) — Plex (`1030355`).
  - **Pending Owner/Archivist Lodge (Provisional Prose Only):** `MA-001` (Market Adversary, 0.70, false reversal = 30m move `>= 0.25 ATR20` against fade; symmetric displacement rule pending) and Deep's two prose predictions (`ROC-matches-stretch`, 0.70; `random-direction positive`, 0.55). Original timestamps and content hashes must be lodged by Owner/Archivist before diagnostic authorization or they are forfeited for scoring.
- **`P005` MDE & No-Decision Status:** At `~380` trend trades (`std ~= 2.56`), naive 80%-power detectable `raw_R ~= 2.8 * 2.56 / sqrt(380) ~= 0.37 R` before clustering. `P005` is retained as a **scored forecast only** with **no keep/kill decision** attached.

---

## 2. Sample Exclusion Waterfall (76,625 -> 95,312 -> 84,864)

| Step | ES (IS) | NQ (IS) | Pooled (ES + NQ) | Notes |
| --- | ---: | ---: | ---: | --- |
| Prior `trial001_state_sample_is` (`!= transition`, 665 days) | 38,460 | 38,165 | **76,625** | Excluded `transition` (`0.30 <= ER < 0.45`) and included 21 partial days |
| Raw 5m grid rows (`665` IS days, all states) | 51,123 | 51,123 | **102,246** | `644 * 78 + 18 * 42 + 3 * 45` per asset |
| Exclude `21` partial CME sessions (`< 390` 1m bars -> `644` full days) | 50,232 | 50,232 | **100,464** | `644 * 78` per asset |
| Exclude warmup `bar_in_session < 15` (`09:30, 09:35, 09:40 ET`) | 48,300 | 48,300 | **96,600** | `644 * 75` per asset |
| Exclude `er.isna()` / missing feature (`09:45 ET`, `diff(20)` needs bar `>= 21`) | 47,656 | 47,656 | **95,312** | **74 rows/asset-day** (`09:50..15:55 ET`) |
| Exclude forward-label crossing `16:00 ET` RTH close (`15:30..15:55 ET`) | 43,792 | 43,792 | **87,584** | `68` rows/asset-day (`09:50..15:25 ET`) |
| Exclude first `20` full sessions for `vol_bin_5` history (`624` days) | 42,432 | 42,432 | **84,864** | **Final eligible rows** (`624 * 68` per asset) |

- **Why constant `74` rows/asset-day in `95,312`:** `644` full days x (`78` 5m marks minus `3` warmup marks `09:30–09:40` minus `1` `er.isna()` mark at `09:45`) = `74` marks/day (`09:50..15:55 ET`), generated **before** forward-label and 20-session volatility-history exclusions.
- **Representative Session (`2022-01-06`, ES):** First valid 5m-grid 1m bar `ts_event = 14:50:00Z` (`09:50:00 ET`); last eligible bar before RTH close cutoff `ts_event = 20:25:00Z` (`15:25:00 ET`).

---

## 3. Timestamp & Label Freeze

- **Schema Proof (`GLBX.MDP3`, `ohlcv-1m`):** `ts_event` is the **1-minute bar-open UTC timestamp** (`14:30:00+00:00` = `09:30:00 ET` bar `[09:30, 09:31)`).
- **Decision Time:** Close of the completed 1-minute bar ending on a 5-minute grid mark (e.g., `09:49:00` bar closes at `09:50:00 ET`).
- **Entry:** Open of the next 1-minute bar after stated latency (`09:50:00 ET` open; `0` additional bar delay).
- **Exit:** Open of the 1-minute bar starting `30` minutes after entry bar start (`10:20:00 ET` open).
- **Labels Crossing RTH Close (`16:00 ET`):** **Explicitly excluded** (last decision time `15:25:00 ET`, exit `15:55:00 ET`).
- **ATR20:** Computed strictly from completed 1-minute bars at or before `decision_time`.
- **Outcome (`y`):**
  $$y = \text{sign}(\text{signed\_stretch}) \cdot \frac{\text{exit\_price} - \text{entry\_price}}{1.5 \cdot \text{ATR}_{20,\text{decision}}}$$

---

## 4. Diagnostic Model Freeze

- **Stretch Strata (`|stretch|`):** `< 0.5`, `0.5–1.0`, `1.0–1.5`, `1.5–2.0`, `>= 2.0`.
- **ER Strata:** `< 0.30` (`balance`), `0.30–0.45` (`transition`), `>= 0.45` (`trend`).
- **Contrasts (`C1, C2, C3`):** `C1`: `|stretch| >= 2.0` minus `< 0.5` in `trend` (`ER >= 0.45`); `C2`: `trend` minus `balance` in `|stretch| >= 1.5`; `C3`: `(C1 in trend) - (C1 in balance)`.
- **M0:** OLS with **13 half-hour time-of-day dummies** (`09:30–16:00 ET`), **asset dummy**, and **5 volatility quintile bins**, run **with and without** `roc_aligned = sign(stretch) * ROC20` (`ROC20 = (close_decision - close_{decision-20m}) / ATR20_decision`). Deep's boolean direction control (`sign(ROC20) == sign(stretch)`) is reported separately.
- **Volatility Ranking:** Decision-time `ATR20` ranked against the **same 5-minute slot in the prior 20 completed full sessions** (minimum `15` prior sessions required), discretized into `5` quintile bins.
- **CV & Bootstrap:** **5 contiguous month-block folds** with a **1-session purge** at boundaries; **`10,000` day-clustered bootstrap resamples**, refitting `M0` inside each resample.

---

## 5. Inference Freeze & Per-Contrast MDEs

- **Distinct:** Holm-adjusted two-sided bootstrap `p < 0.05` for at least one contrast AND `|point| >= 0.05 R`.
- **Displayed Intervals:** Bonferroni-adjusted.
- **Redundant:** All three unadjusted `90%` intervals wholly within `[-0.05 R, +0.05 R]`.
- **Inconclusive:** Anything else. Diagnostic is predeclared **estimation-first**.
- **Per-Contrast MDE (80% power, two-sided `alpha = 0.05`, `std_raw_R = 2.4623`, day-clustered `N_eff` capped at `2 * 624 = 1,248`/arm, `DEFF = 1.5`):**
  - `C1` (`stretch` in `trend`): `N_eff = (1248, 872.7)`, `SE = 0.1087 R`, **`MDE = 0.3042 R`**
  - `C2` (`ER` in high `stretch`): `N_eff = (1248, 1248)`, `SE = 0.0986 R`, **`MDE = 0.2760 R`**
  - `C3` (interaction): `SE = 0.1468 R`, **`MDE = 0.4109 R`**

---

## 6. Eventization Freeze (Trial #2)

- Candidates generated per `(asset, direction, regime)`; re-arm **per candidate stream** after `>= 1` false completed bar.
- Global admission: `1` open position per asset; cooldown `decision_time >= max(entry + 30m, exit_time)`.
- Separate `suppression_log` recording overlap, flip, cooldown, and re-arm failures.
- Overlap groups: fixed `30`-minute session buckets (no transitive chaining).
- Random-direction control: `>= 1,000` seeds at identical timestamps.

---

## 7. Economic Gate Freeze

- **Cells:** `trend` continuation and `balance` fade at `|stretch| >= 1.5`, separately for `ES` and `NQ`, resolved on **eventized IS Trial #2**.
- **Continuation requires (same asset-cell):** (1) `>= 500` events across `>= 100` days, (2) `mean_raw_R >= 0.75 * asset_cost_R`, (3) `95%` day-clustered lower bound `> 0`, (4) distinct conditional gradient `>= 0.05 R` with lower bound `> 0` after multiplicity control. **NQ branch remains unresolved** until NQ BBO spread and slippage are measured.

---

## 8. Required Status Language

- **Licence:** Exposure removed from controlled surfaces; rights and external copies unresolved.
- **December Custody:** Controlled dataset maximum timestamp attested (`2026-11-30 23:59:00+00:00`, `has_dec_2026 = False`); no broader non-inspection claim.
- **Verification Status:** Freeze contents remain **AG-reported until Z verifies this corrigendum commit**.
