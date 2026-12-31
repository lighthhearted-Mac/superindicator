# Hashed Data Provenance Manifest (`DATA_PROVENANCE.md`)

**Governing Rules:** Charter Sections 2.5, 6.10, 6.11, 13.1  
**Timezone & Session Standard:** All raw timestamps are UTC (`+00:00`), converted to `America/New_York` for RTH (`09:30–16:00 ET`, `[570, 960)` minutes).

---

## 1. Primary Pooled Datasets (ES & NQ)

| Logical Dataset ID | Bytes | SHA-256 | Rows | Columns | Span (UTC) | Notes & Known Limits |
| --- | ---: | --- | ---: | --- | --- | --- |
| `GLBX_ES_v0_ohlcv1m_2021_2026.parquet` | 28,019,123 | `4ebedbe39fe4d9ac9187f068164ae53a86bb3660d224dc61e4f2e6fbac83569d` | 1,769,636 | `ts_event` (idx), `open, high, low, close, volume` | 2021-12 – 2026-11 | Databento GLBX `v0` continuous ES 1m OHLCV; roll rule & bar-open vs bar-close convention pending formal Databento metadata check |
| `GLBX_ES_v0_bbo1m_2021_2026.parquet` | 23,018,549 | `34566874927f422ad567c094f2848e4a4b1acadda5525d78c62fe4968fd3d894` | 1,782,321 | `ts_recv` (idx), `bid_px_00, ask_px_00, bid_sz_00, ask_sz_00` | 2021-12 – 2026-11 | Valid quote filter: `0 <= (ask_px_00 - bid_px_00) <= 5.0` (`1,774,193` valid of `1,782,321`, excluding crossed/wide quotes > 5 pts) |
| `GLBX_ES_v0_M5_bbo_flow_2021_2026.csv` | 33,099,623 | `d59d3ae2c25258e2943d21c4a205f853a4b79532e572a28f9b88a633f06ccf17` | 356,988 | `timestamp, open, high, low, close, bid_sz, ask_sz, book_imb` | `2021-12-01 00:00Z` – `2026-11-30 23:55Z` | `book_imb = (bid_sz - ask_sz) / (bid_sz + ask_sz)` (BBO resting size imbalance, **NOT** executed trade delta) |
| `GLBX_NQ_v0_ohlcv1m_2021_2026.parquet` | 30,877,508 | `8b0fe5a5dfa46d3e170e369537d76b9bef0561ae6e8f4469400b266fd0f4e584` | 1,769,898 | `ts_event` (idx), `open, high, low, close, volume` | 2021-12 – 2026-11 | Databento GLBX `v0` continuous NQ 1m OHLCV; **no NQ BBO file present** (NQ spread is modeled conservatively, not measured) |
| `CME_ES_PIT_OI_2016_2026.csv` | 308,151 | `c1705bfa603910c825ba1fca0a26c0fd7a7dae88553ead74cb7e43905567c969` | 3,337 | `pub_date, pub_ts, total_oi, contracts, oi_chg_1d_pct` | `2016-01-03` – `2026-11-30` | Must gate on `decision_time >= pub_ts` |
| `CME_NQ_PIT_OI_2016_2026.csv` | 303,750 | `2616214259f1532d1240532c471eeb8d362dbf7bb78d8ef44c41b1b1e68b25f5` | — | Point-in-time NQ OI | 2016 – 2026 | Must gate on `decision_time >= pub_ts` |
| `CME_NQ_OPT_PIT_GEX_Skew_2024_2026.csv` | 56,269 | `100b603f8b58dcf6c62482f8dcbeb849352029983c8dfc4da46c620bd5444493` | 606 | `pub_date, pub_ts, total_call_oi, total_put_oi, put_call_oi_ratio, call_wall_strike, put_wall_strike, atm_iv_cme, rr_25d_cme, net_oi_balance` | `2024-12-01` – `2026-11-30` | Must gate on `decision_time >= pub_ts` (`atm_iv_cme` sparse) |

## 2. Released IS Microdata Artifacts (Trial #1, IS Only: `2021-12` – `2024-06-30`)

| Artifact | Bytes | SHA-256 | Rows | Description |
| --- | ---: | --- | ---: | --- |
| `reports/trial001_trades_is.parquet` | 1,508,190 | `91f0e4a2ddc8cfc7145684919ae23277ebb0e7389cb165938d2b35dd1874ca40` | 9,198 | Eventized IS trades (`ES` + `NQ`), `cluster_day`, `stop_exit_enabled=False`, 4 timestamps, cost decomposition, `overlap_group_id` |
| `reports/trial001_state_sample_is.parquet` | 7,060,855 | `b299c6f5e2b85f00df48d95c6432338d5fd0efaeb3c2efd65d21e556bfcb48f6` | 96,926 | Untruncated eligible RTH 5m states (`bar_in_session >= 15`, including `transition`) + `fwd_ret_30m_pts` / `fwd_ret_30m_atr` |

## 3. Verified Metadata Locks, Calendar & Custody Status
1. **Databento Metadata & Timestamp Proof (`GLBX.MDP3`):** Verified from `GLBX_MNQ_v0_ohlcv1m_2019_2026.dbn.zst`: `dataset=GLBX.MDP3`, `schema=ohlcv-1m`, `stype_in=continuous` (`.v.0` = unadjusted front-month continuous by volume). `ts_event` is the 1-minute bar-open UTC timestamp. Example full session (`2022-01-06`, ES):
   - First valid 1m decision bar on 5m grid: `ts_event = 2022-01-06 14:50:00+00:00` (`09:50:00-05:00 ET`), completed bar close `decision_time = 14:51:00+00:00`, `entry_time = next_bar_open = 14:51:00+00:00`, `exit_time = 15:21:00+00:00`.
   - Last eligible 1m decision bar on 5m grid: `15:25:00-05:00 ET` (`20:25:00+00:00`), `decision_time = entry_time = 20:26:00+00:00`, `exit_time = 20:56:00+00:00` (`15:56:00 ET`).
2. **IS RTH Session Calendar (`2021-12-01` – `2024-06-30`):** Both ES and NQ contain **665** common RTH days (**644** full 390-minute sessions + **21** partial/holiday sessions).
3. **Controlled-Dataset December 2026 Custody:** Both `GLBX_ES_v0_ohlcv1m_2021_2026.parquet` and `GLBX_NQ_v0_ohlcv1m_2021_2026.parquet` span `2021-12-01 00:00:00+00:00` to `2026-11-30 23:59:00+00:00` (`has_dec_2026 = False`). Zero `2026-12-01+` data exists in or was touched from the controlled dataset (this attests the controlled dataset only).
4. **Licence Exposure Status:** **Exposure removed from controlled surfaces** (`113f813` purged `.parquet` from Git history; `0` releases; `0` CI artifacts); CME redistribution rights and any external copies remain unresolved; code-to-data model active.
5. **P005 Power / MDE Note:** At `~380` trend trades (`std ~= 2.56`), naive 80%-power detectable `raw_R ~= 2.8 * 2.56 / sqrt(380) ~= 0.37 R` before clustering. `P005` is retained as a scored forecast only, with no keep/kill decision attached.

## 4. Explicit Scope & Blocker Decisions
1. **Flow (Trade Delta) Blocker Accepted for Phase 0:** No executed aggressor-side `trades` feed exists for ES or NQ. Phase 0 covers **State, Location, and Context** only; no executed-delta claims are permitted until a Databento `trades` feed is acquired.
2. **Trial #1 Split Deviation Logged:** `2021-12..2024-06` vs. `2024-07-02..2026-11` is ~52/48 (calendar midpoint of the 5-year span rather than 60/40). Because Trial #1 evaluated `2024-07-02..2026-11`, that window is now **Validation**, not sealed OOS.

## 5. Pre-Trial #2 Audit Closures (Partial Sessions, State Eligibility & MDE)
1. **Partial-Session Rule (Frozen):** Exclude all **21** CME holiday/early-close IS sessions (`< 390` 1m RTH bars: 18 `210`-bar 13:00 ET closes and 3 `225`-bar 13:15 ET closes) from state sampling and Trial #2, leaving **644** full 390m IS RTH days.
   - Partial IS dates: `2022-01-17, 2022-02-21, 2022-05-30, 2022-06-20, 2022-07-04, 2022-09-05, 2022-11-24, 2022-11-25, 2023-01-16, 2023-02-20, 2023-05-29, 2023-06-19, 2023-07-03, 2023-07-04, 2023-09-04, 2023-11-23, 2023-11-24, 2024-01-15, 2024-02-19, 2024-05-27, 2024-06-19`.
2. **Exact Sample Exclusion Waterfall (Pooled ES + NQ; exact 50/50 split per asset):**
   - Raw 5m grid rows (`665` IS days): `102,246` (`51,123` ES + `51,123` NQ)
   - Exclude `21` partial CME sessions (`< 390` 1m bars -> `644` full days): `100,464` (`50,232` ES + `50,232` NQ)
   - Exclude warmup `bar_in_session < 15` (`09:30, 09:35, 09:40 ET`): `96,600` (`48,300` ES + `48,300` NQ)
   - Exclude `er.isna()` (`09:45 ET`, `diff(20)` requires bar index `>= 20` -> `74` rows/asset-day `09:50..15:55`): `95,312` (`47,656` ES + `47,656` NQ)
   - Exclude `fwd_30m_label.isna()` (`15:30..15:55 ET`, 30m exit past `15:59 ET` -> `68` rows/asset-day `09:50..15:25`): `87,584` (`43,792` ES + `43,792` NQ)
   - Exclude first `20` full sessions for prior-20-session `vol_bin_5` warmup (`624` days): **`84,864`** (`42,432` ES + `42,432` NQ)
3. **Full-Day `ER x abs_stretch` Cell Counts (No Outcomes Inspected):** Minimum cell size is **`1,417`** rows (`[0.5,1.0) x trend(>=0.45)`).
4. **Minimum Detectable Effect (MDE):** At 80% power (`alpha=0.05`, day-clustered pooled IS `SE ~= 0.0318 R`), **`MDE = 0.0890 R`** (> `0.05 R` distinctness threshold).
5. **Public Repo Redistribution Rule:** `reports/*.parquet` are gitignored and excluded from Git history; only hashes, schemas, manifests, ledgers, and code are hosted publicly.
