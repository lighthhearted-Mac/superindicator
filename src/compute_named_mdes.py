"""Outcome-blind named-contrast MDEs from the 84,864-row feature design matrix X (NO y touched)."""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTIAL_DAYS = {
    "2022-01-17", "2022-02-21", "2022-05-30", "2022-06-20", "2022-07-04", "2022-09-05", "2022-11-24", "2022-11-25",
    "2023-01-16", "2023-02-20", "2023-05-29", "2023-06-19", "2023-07-03", "2023-07-04", "2023-09-04", "2023-11-23",
    "2023-11-24", "2024-01-15", "2024-02-19", "2024-05-27", "2024-06-19",
}
STD_RAW_R = 2.4623  # Trial #1 IS pooled raw_R dispersion


def load_design_features() -> pd.DataFrame:
    # Load IS state sample features ONLY (never touch forward outcome columns!)
    cols = ["session_date", "asset", "decision_time", "er", "signed_stretch", "abs_stretch", "atr", "next_open", "fwd_close_30"]
    st = pd.read_parquet(ROOT / "reports" / "trial001_state_sample_is.parquet", columns=cols)
    full = st[~st["session_date"].isin(PARTIAL_DAYS)]
    elig = full[full["next_open"].notna() & full["fwd_close_30"].notna()].copy()
    first_20 = set(sorted(elig["session_date"].unique())[:20])
    df = elig[~elig["session_date"].isin(first_20)].copy()
    df.drop(columns=["next_open", "fwd_close_30"], inplace=True)

    ts_ny = pd.to_datetime(df["decision_time"], utc=True).dt.tz_convert("America/New_York")
    mins = ts_ny.dt.hour * 60 + ts_ny.dt.minute
    df["tod_30m"] = ((mins - 570) // 30).astype(int)  # 0..11 (13 RTH half-hour slots; 09:50..15:25 covers 12 active slots)

    # Prior-20-session same-5m-slot volatility quintile bin (causal)
    df["slot_5m"] = mins
    df["vol_bin_5"] = 2
    df = df.sort_values(["asset", "slot_5m", "session_date"]).reset_index(drop=True)
    # Use rolling 20-session rank per (asset, slot_5m)
    prev_atr = df.groupby(["asset", "slot_5m"])["atr"]
    # Approximate exact 5-bin rank from prior 20 sessions
    ranks = []
    for (_, _), grp in prev_atr:
        vals = grp.to_numpy()
        r_arr = np.full(len(vals), 2, dtype=int)
        for i in range(15, len(vals)):
            win = vals[max(0, i - 20):i]
            pct = float((win <= vals[i]).mean())
            r_arr[i] = min(4, int(pct * 5))
        ranks.append(pd.Series(r_arr, index=grp.index))
    df["vol_bin_5"] = pd.concat(ranks).sort_index()
    return df


def cluster_cov(X: np.ndarray, days: np.ndarray, sigma: float, rho: float) -> tuple[np.ndarray, np.ndarray]:
    XtX_inv = np.linalg.inv(X.T @ X)
    # Sum over day clusters: X_d' ((1 - rho) I + rho 1 1') X_d = (1 - rho) X'X + rho * sum_d (s_d s_d')
    S = np.zeros((X.shape[1], X.shape[1]), dtype=float)
    order = np.argsort(days)
    X_s = X[order]
    d_s = days[order]
    splits = np.flatnonzero(d_s[1:] != d_s[:-1]) + 1
    starts = np.concatenate(([0], splits))
    ends = np.concatenate((splits, [len(d_s)]))
    for a, b in zip(starts, ends):
        s_d = X_s[a:b].sum(axis=0)
        S += np.outer(s_d, s_d)
    meat = (1.0 - rho) * (X.T @ X) + rho * S
    V_naive = (sigma ** 2) * XtX_inv
    V_clust = (sigma ** 2) * (XtX_inv @ meat @ XtX_inv)
    return V_naive, V_clust


def eval_contrast(name: str, unit: str, c: np.ndarray, V_naive: np.ndarray, V_clust: np.ndarray, n_rows: int) -> dict:
    var_n = float(c @ V_naive @ c)
    var_c = float(c @ V_clust @ c)
    se_n = math.sqrt(var_n)
    se_c = math.sqrt(var_c)
    deff = var_c / var_n
    n_eff = n_rows / deff
    return {
        "contrast": name,
        "unit": unit,
        "se_naive_R": round(se_n, 4),
        "se_clustered_R": round(se_c, 4),
        "derived_deff": round(deff, 2),
        "n_eff": round(n_eff, 1),
        "mde_80_alpha05_unadj_R": round(2.802 * se_c, 4),
        "mde_80_holm_rank1_R": round(3.235 * se_c, 4),
        "mde_80_holm_rank2_R": round(3.083 * se_c, 4),
    }


def main():
    df = load_design_features()
    n = len(df)
    days = df["session_date"].to_numpy()

    # Extreme-cell row shares from 84,864
    is_tr = df["er"] >= 0.45
    is_bal = df["er"] < 0.30
    st = df["abs_stretch"]
    row_shares = {
        "C1_trend_ge2_vs_lt05_pct": round(float(((is_tr & (st >= 2.0)) | (is_tr & (st < 0.5))).mean()) * 100, 2),
        "C2_high_stretch_tr_vs_bal_pct": round(float(((is_tr & (st >= 1.5)) | (is_bal & (st >= 1.5))).mean()) * 100, 2),
        "C3_four_corner_cells_pct": round(float(((is_tr & ((st >= 2.0) | (st < 0.5))) | (is_bal & ((st >= 2.0) | (st < 0.5)))).mean()) * 100, 2),
    }

    # Controls matrix (tod dummies + asset + vol_bin_5 dummies)
    tod_d = pd.get_dummies(df["tod_30m"], prefix="tod", drop_first=True, dtype=float)
    vol_d = pd.get_dummies(df["vol_bin_5"], prefix="vol", drop_first=True, dtype=float)
    asset_nq = (df["asset"] == "NQ").astype(float).to_numpy()[:, None]

    # Primary model terms: stretch_c * C(ER strata), centered at 1.0 sigma
    stretch_c = (df["abs_stretch"] - 1.0).to_numpy()
    d_trend = is_tr.astype(float).to_numpy()
    d_trans = ((df["er"] >= 0.30) & (df["er"] < 0.45)).astype(float).to_numpy()
    # Reference ER stratum = balance (<0.30)
    # Terms: [intercept, stretch_c (balance slope), d_trend, d_trans, stretch_c*d_trend (slope diff), stretch_c*d_trans]
    X_core = np.column_stack([
        np.ones(n),
        stretch_c,
        d_trend,
        d_trans,
        stretch_c * d_trend,
        stretch_c * d_trans,
        asset_nq,
        tod_d.to_numpy(),
        vol_d.to_numpy(),
    ])
    names_core = ["intercept", "stretch_c_bal", "d_trend", "d_trans", "stretch_c_x_trend", "stretch_c_x_trans"]

    # Continuous interaction sensitivity model: z_stretch * z_er
    z_st = ((df["abs_stretch"] - df["abs_stretch"].mean()) / df["abs_stretch"].std()).to_numpy()
    z_er = ((df["er"] - df["er"].mean()) / df["er"].std()).to_numpy()
    X_cont = np.column_stack([
        np.ones(n),
        z_st,
        z_er,
        z_st * z_er,
        asset_nq,
        tod_d.to_numpy(),
        vol_d.to_numpy(),
    ])

    out_by_rho = {}
    for rho in (0.05, 0.075, 0.10):
        Vn, Vc = cluster_cov(X_core, days, STD_RAW_R, rho)
        c_bal = np.zeros(X_core.shape[1]); c_bal[1] = 1.0
        c_tr = np.zeros(X_core.shape[1]); c_tr[1] = 1.0; c_tr[4] = 1.0
        c_diff = np.zeros(X_core.shape[1]); c_diff[4] = 1.0
        c_er_lvl = np.zeros(X_core.shape[1]); c_er_lvl[2] = 1.0

        Vn_c, Vc_c = cluster_cov(X_cont, days, STD_RAW_R, rho)
        c_int = np.zeros(X_cont.shape[1]); c_int[3] = 1.0

        out_by_rho[f"rho_{rho}"] = [
            eval_contrast("balance_stretch_slope", "R per 1 sigma |stretch|", c_bal, Vn, Vc, n),
            eval_contrast("trend_stretch_slope", "R per 1 sigma |stretch|", c_tr, Vn, Vc, n),
            eval_contrast("trend_minus_balance_slope_diff (PRIMARY)", "R per 1 sigma |stretch|", c_diff, Vn, Vc, n),
            eval_contrast("er_level_diff_at_stretch_1.0 (SECONDARY)", "R", c_er_lvl, Vn, Vc, n),
            eval_contrast("continuous_z_stretch_x_z_er (SENSITIVITY)", "R per (1 SD |stretch| * 1 SD ER)", c_int, Vn_c, Vc_c, n),
        ]

    print(json.dumps({
        "n_rows": n,
        "n_days": int(df["session_date"].nunique()),
        "std_raw_R_assumption": STD_RAW_R,
        "extreme_cell_row_shares_pct": row_shares,
        "named_contrast_mdes_without_roc": out_by_rho,
    }, indent=2))


if __name__ == "__main__":
    main()
