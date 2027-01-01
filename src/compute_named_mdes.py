"""Outcome-blind overlap-aware named-contrast MDEs on the 84,864-row feature matrix X (NO y touched)."""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from baseline import ER_WINDOW, compute_causal_features, load_rth_1m

PARTIAL_DAYS = {
    "2022-01-17", "2022-02-21", "2022-05-30", "2022-06-20", "2022-07-04", "2022-09-05", "2022-11-24", "2022-11-25",
    "2023-01-16", "2023-02-20", "2023-05-29", "2023-06-19", "2023-07-03", "2023-07-04", "2023-09-04", "2023-11-23",
    "2023-11-24", "2024-01-15", "2024-02-19", "2024-05-27", "2024-06-19",
}
STD_RAW_R = 2.4623  # Trial #1 IS pooled raw_R dispersion
ES_1M_PATH = pathlib.Path(r"C:\Users\Michelle\CSV\GLBX_ES_v0_ohlcv1m_2021_2026.parquet")
NQ_1M_PATH = pathlib.Path(r"C:\Users\Michelle\CSV\GLBX_NQ_v0_ohlcv1m_2021_2026.parquet")


def load_design_features() -> pd.DataFrame:
    """Load IS state sample features + causal ROC20 from 1m OHLCV (never touch forward outcomes)."""
    cols = ["session_date", "asset", "decision_time", "er", "signed_stretch", "abs_stretch", "atr", "next_open", "fwd_close_30"]
    st = pd.read_parquet(ROOT / "reports" / "trial001_state_sample_is.parquet", columns=cols)
    full = st[~st["session_date"].isin(PARTIAL_DAYS)]
    elig = full[full["next_open"].notna() & full["fwd_close_30"].notna()].copy()
    first_20 = set(sorted(elig["session_date"].unique())[:20])
    df = elig[~elig["session_date"].isin(first_20)].copy()
    df.drop(columns=["next_open", "fwd_close_30"], inplace=True)

    # Compute causal ROC20 = (close_t - close_{t-20}) / atr_t from 1m RTH bars (outcome-blind feature)
    roc_frames = []
    for sym, path in (("ES", ES_1M_PATH), ("NQ", NQ_1M_PATH)):
        d1m = compute_causal_features(load_rth_1m(path, sym))
        grp = d1m.groupby("session_date", sort=False)
        d1m["roc_20m"] = grp["close"].diff(ER_WINDOW) / d1m["atr"]
        d1m["decision_time"] = d1m["ts_utc"]
        roc_frames.append(d1m[["symbol", "decision_time", "bar_in_session", "roc_20m"]].rename(columns={"symbol": "asset"}))
    roc_df = pd.concat(roc_frames, ignore_index=True)
    df = df.merge(roc_df, on=["asset", "decision_time"], how="left")
    if df["roc_20m"].isna().any():
        raise RuntimeError(f"Unexpected NaN roc_20m count: {int(df['roc_20m'].isna().sum())}")
    df["roc_aligned"] = np.sign(df["signed_stretch"]).astype(float) * df["roc_20m"].astype(float)

    ts_ny = pd.to_datetime(df["decision_time"], utc=True).dt.tz_convert("America/New_York")
    mins = ts_ny.dt.hour * 60 + ts_ny.dt.minute
    df["tod_30m"] = ((mins - 570) // 30).astype(int)
    df["slot_5m"] = mins.astype(int)

    # Causal prior-20-session same-5m-slot volatility quintile bin
    df = df.sort_values(["asset", "slot_5m", "session_date"]).reset_index(drop=True)
    ranks = []
    for (_, _), grp in df.groupby(["asset", "slot_5m"])["atr"]:
        vals = grp.to_numpy()
        r_arr = np.full(len(vals), 2, dtype=int)
        for i in range(15, len(vals)):
            win = vals[max(0, i - 20):i]
            pct = float((win <= vals[i]).mean())
            r_arr[i] = min(4, int(pct * 5))
        ranks.append(pd.Series(r_arr, index=grp.index))
    df["vol_bin_5"] = pd.concat(ranks).sort_index()
    return df


def build_day_overlap_kernel(slots_5m: np.ndarray, is_nq: np.ndarray, c_cross: float, rho_day: float) -> np.ndarray:
    """Build exact 136x136 PSD day correlation matrix Omega_d for 30m overlapping labels at 5m spacing."""
    k = np.abs(slots_5m[:, None] - slots_5m[None, :]) / 5.0
    k_time = np.maximum(0.0, 1.0 - k / 6.0)
    same_asset = (is_nq[:, None] == is_nq[None, :])
    a_mat = np.where(same_asset, 1.0, c_cross)
    omega = rho_day + (1.0 - rho_day) * (a_mat * k_time)
    np.fill_diagonal(omega, 1.0)
    return omega


def overlap_cluster_cov(
    X: np.ndarray,
    days: np.ndarray,
    slots_5m: np.ndarray,
    is_nq: np.ndarray,
    sigma: float,
    c_cross: float,
    rho_day: float,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Compute naive and day-clustered overlap-aware sandwich covariance matrices."""
    XtX_inv = np.linalg.inv(X.T @ X)
    order = np.lexsort((slots_5m, is_nq, days))
    X_s = X[order]
    d_s = days[order]
    sl_s = slots_5m[order]
    nq_s = is_nq[order]

    splits = np.flatnonzero(d_s[1:] != d_s[:-1]) + 1
    starts = np.concatenate(([0], splits))
    ends = np.concatenate((splits, [len(d_s)]))

    meat = np.zeros((X.shape[1], X.shape[1]), dtype=float)
    min_eig = float("inf")
    omega_cache: dict[bytes, np.ndarray] = {}
    for a, b in zip(starts, ends):
        key = sl_s[a:b].tobytes() + nq_s[a:b].tobytes()
        omega_d = omega_cache.get(key)
        if omega_d is None:
            omega_d = build_day_overlap_kernel(sl_s[a:b], nq_s[a:b], c_cross, rho_day)
            omega_cache[key] = omega_d
            min_eig = min(min_eig, float(np.linalg.eigvalsh(omega_d).min()))
        Xd = X_s[a:b]
        meat += Xd.T @ omega_d @ Xd

    V_naive = (sigma ** 2) * XtX_inv
    V_clust = (sigma ** 2) * (XtX_inv @ meat @ XtX_inv)
    return V_naive, V_clust, min_eig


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
        "se_overlap_R": round(se_c, 4),
        "derived_deff": round(deff, 2),
        "n_eff": round(n_eff, 1),
        "ci90_half_width_R": round(1.6449 * se_c, 4),
        "holm_rank1_sig_threshold_R": round(2.3940 * se_c, 4),
        "mde_80_alpha05_unadj_R": round(2.802 * se_c, 4),
        "mde_80_holm_rank1_R": round(3.235 * se_c, 4),
        "mde_80_holm_rank2_R": round(3.083 * se_c, 4),
    }


def run_suite(df: pd.DataFrame, include_roc: bool) -> dict:
    n = len(df)
    days = df["session_date"].to_numpy()
    slots_5m = df["slot_5m"].to_numpy()
    is_nq = (df["asset"] == "NQ").to_numpy()

    is_tr = (df["er"] >= 0.45).to_numpy()
    is_trans = ((df["er"] >= 0.30) & (df["er"] < 0.45)).to_numpy()
    stretch_c = (df["abs_stretch"] - 1.0).to_numpy()
    d_trend = is_tr.astype(float)
    d_trans = is_trans.astype(float)

    tod_d = pd.get_dummies(df["tod_30m"], prefix="tod", drop_first=True, dtype=float).to_numpy()
    vol_d = pd.get_dummies(df["vol_bin_5"], prefix="vol", drop_first=True, dtype=float).to_numpy()
    asset_nq = is_nq.astype(float)[:, None]
    roc_col = df["roc_aligned"].to_numpy()[:, None] if include_roc else np.empty((n, 0), dtype=float)

    # Primary model: stretch_c * C(ER strata) + controls
    X_core = np.column_stack([
        np.ones(n),
        stretch_c,
        d_trend,
        d_trans,
        stretch_c * d_trend,
        stretch_c * d_trans,
        asset_nq,
        tod_d,
        vol_d,
        roc_col,
    ])

    # Continuous interaction sensitivity: z_stretch * z_er + controls
    z_st = ((df["abs_stretch"] - df["abs_stretch"].mean()) / df["abs_stretch"].std()).to_numpy()
    z_er = ((df["er"] - df["er"].mean()) / df["er"].std()).to_numpy()
    X_cont = np.column_stack([
        np.ones(n),
        z_st,
        z_er,
        z_st * z_er,
        asset_nq,
        tod_d,
        vol_d,
        roc_col,
    ])

    c_bal = np.zeros(X_core.shape[1]); c_bal[1] = 1.0
    c_tr = np.zeros(X_core.shape[1]); c_tr[1] = 1.0; c_tr[4] = 1.0
    c_diff = np.zeros(X_core.shape[1]); c_diff[4] = 1.0
    c_er_lvl = np.zeros(X_core.shape[1]); c_er_lvl[2] = 1.0  # trend - balance at |stretch|=1.0 (transition modeled via d_trans)
    c_int = np.zeros(X_cont.shape[1]); c_int[3] = 1.0

    regimes = [
        ("overlap_low", 0.50, 0.00),
        ("overlap_primary", 0.75, 0.02),
        ("overlap_high", 0.90, 0.05),
    ]
    out = {}
    for label, c_cross, rho_day in regimes:
        Vn, Vc, min_eig = overlap_cluster_cov(X_core, days, slots_5m, is_nq, STD_RAW_R, c_cross, rho_day)
        Vn_c, Vc_c, _ = overlap_cluster_cov(X_cont, days, slots_5m, is_nq, STD_RAW_R, c_cross, rho_day)
        out[label] = {
            "c_cross": c_cross,
            "rho_day": rho_day,
            "omega_d_min_eigenvalue": round(min_eig, 6),
            "contrasts": [
                eval_contrast("balance_stretch_slope", "R per 1 sigma |stretch|", c_bal, Vn, Vc, n),
                eval_contrast("trend_stretch_slope", "R per 1 sigma |stretch|", c_tr, Vn, Vc, n),
                eval_contrast("trend_minus_balance_slope_diff (PRIMARY)", "R per 1 sigma |stretch|", c_diff, Vn, Vc, n),
                eval_contrast("er_level_diff_trend_minus_balance_at_stretch_1.0 (SECONDARY)", "R", c_er_lvl, Vn, Vc, n),
                eval_contrast("continuous_z_stretch_x_z_er (SENSITIVITY)", "R per (1 SD |stretch| * 1 SD ER)", c_int, Vn_c, Vc_c, n),
            ],
        }
    return out


def main():
    df = load_design_features()
    n = len(df)
    is_tr = df["er"] >= 0.45
    is_bal = df["er"] < 0.30
    st = df["abs_stretch"]

    c1_n = int((is_tr & ((st >= 2.0) | (st < 0.5))).sum())
    c2_n = int(((is_tr | is_bal) & (st >= 1.5)).sum())
    c3_n = int(((is_tr | is_bal) & ((st >= 2.0) | (st < 0.5))).sum())

    sd_st = float(st.std())
    sd_er = float(df["er"].std())
    mean_er_tr = float(df.loc[is_tr, "er"].mean())
    mean_er_bal = float(df.loc[is_bal, "er"].mean())
    scale_factor = (mean_er_tr - mean_er_bal) / (sd_er * sd_st)

    payload = {
        "n_rows": n,
        "n_days": int(df["session_date"].nunique()),
        "bar_in_session_range": [int(df["bar_in_session"].min()), int(df["bar_in_session"].max())],
        "std_raw_R_assumption": STD_RAW_R,
        "extreme_cell_row_shares": {
            "C1": {"count": c1_n, "pct": round(c1_n / n * 100, 2), "definition": "(er >= 0.45) & ((abs_stretch >= 2.0) | (abs_stretch < 0.5))"},
            "C2": {"count": c2_n, "pct": round(c2_n / n * 100, 2), "definition": "((er >= 0.45) | (er < 0.30)) & (abs_stretch >= 1.5)"},
            "C3": {"count": c3_n, "pct": round(c3_n / n * 100, 2), "definition": "((er >= 0.45) | (er < 0.30)) & ((abs_stretch >= 2.0) | (abs_stretch < 0.5))"},
        },
        "continuous_interaction_reconciliation": {
            "sd_abs_stretch": round(sd_st, 4),
            "sd_er": round(sd_er, 4),
            "mean_er_trend": round(mean_er_tr, 4),
            "mean_er_balance": round(mean_er_bal, 4),
            "er_separation": round(mean_er_tr - mean_er_bal, 4),
            "implied_slope_diff_per_unit_cont_interaction": round(scale_factor, 4),
        },
        "without_roc": run_suite(df, include_roc=False),
        "with_roc": run_suite(df, include_roc=True),
    }

    out_path = ROOT / "reports" / "named_contrast_mdes.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
