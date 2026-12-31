"""Export Trial #1 IS microdata (trades + 5m state sample) and day-clustered uncertainty."""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from baseline import (
    BALANCE_ER_MAX,
    COOLDOWN_BARS,
    HORIZON_BARS,
    STOP_ATR_MULT,
    STRETCH_ENTRY_MIN,
    TREND_ER_MIN,
    compute_causal_features,
    load_rth_1m,
)
from cost_model import CONTRACTS, compute_cost_in_r


def build_is_trades(df: pd.DataFrame, is_cut: pd.Timestamp) -> pd.DataFrame:
    sub_all = df[df["ts_utc"] <= is_cut].reset_index(drop=True)
    symbol = str(sub_all["symbol"].iloc[0])
    spec = CONTRACTS[symbol]
    tick = spec.tick_size

    sig_mask = (
        ((sub_all["market_state"] == "balance") & (sub_all["vwap_stretch"].abs() >= STRETCH_ENTRY_MIN))
        | (sub_all["market_state"].isin(["trend_up", "trend_down"]))
    ) & sub_all["next_open"].notna() & sub_all["fwd_close_30"].notna()

    idxs = np.flatnonzero(sig_mask.to_numpy())
    selected = []
    last_idx = -COOLDOWN_BARS - 1
    sess_arr = sub_all["session_date"].to_numpy()
    last_sess = None
    for idx in idxs:
        if sess_arr[idx] == last_sess and (idx - last_idx) < COOLDOWN_BARS:
            continue
        selected.append(int(idx))
        last_idx = int(idx)
        last_sess = sess_arr[idx]

    sub = sub_all.iloc[selected].copy()
    grp = sub_all.groupby("session_date", sort=False)
    exit_ts = grp["ts_utc"].shift(-1 - HORIZON_BARS).iloc[selected]

    direction_num = np.where(sub["directional_pressure"] >= 0, 1.0, -1.0)
    stop_pts = np.maximum(sub["atr"] * STOP_ATR_MULT, tick * 4.0)
    raw_pts = direction_num * (sub["fwd_close_30"] - sub["next_open"])
    raw_r = raw_pts / stop_pts

    spread_pts = spec.rth_spread_ticks * tick
    slippage_pts = spec.rt_slippage_ticks * tick
    commission_pts = spec.rt_commission / spec.point_value
    cost_pts = spread_pts + slippage_pts + commission_pts
    cost_r = np.array([compute_cost_in_r(symbol, float(sp), "RTH")["cost_R"] for sp in stop_pts])

    out = pd.DataFrame({
        "event_id": [f"{symbol}-{i:06d}" for i in range(len(sub))],
        "cluster_day": sub["session_date"].astype(str).to_numpy(),
        "session_date": sub["session_date"].astype(str).to_numpy(),
        "asset": symbol,
        "signal_time": sub["ts_utc"].to_numpy(),
        "confirmation_time": sub["ts_utc"].to_numpy(),
        "decision_time": sub["ts_utc"].to_numpy(),
        "earliest_executable_time": sub["next_ts"].to_numpy(),
        "direction": np.where(direction_num > 0, "long", "short"),
        "regime": sub["market_state"].to_numpy(),
        "er": sub["er"].to_numpy(),
        "signed_stretch": sub["vwap_stretch"].to_numpy(),
        "abs_stretch": sub["vwap_stretch"].abs().to_numpy(),
        "vwap": sub["vwap"].to_numpy(),
        "sigma": sub["vwap_sigma"].to_numpy(),
        "atr": sub["atr"].to_numpy(),
        "stop_exit_enabled": False,
        "stop_points": stop_pts.to_numpy(),
        "entry_time": sub["next_ts"].to_numpy(),
        "entry_price": sub["next_open"].to_numpy(),
        "exit_time": exit_ts.to_numpy(),
        "exit_price": sub["fwd_close_30"].to_numpy(),
        "exit_reason": "horizon_30m",
        "raw_points": raw_pts.to_numpy(),
        "raw_R": raw_r.to_numpy(),
        "spread_points": spread_pts,
        "commission_points": commission_pts,
        "slippage_points": slippage_pts,
        "cost_R": cost_r,
        "net_R": raw_r.to_numpy() - cost_r,
        "confidence": sub["confidence"].to_numpy(),
    })
    # Overlap group ID: 30-minute UTC bucket so contemporaneous ES/NQ trades share a cluster
    bucket_ns = (pd.to_datetime(out["entry_time"], utc=True).astype("int64") // (30 * 60 * 10**9))
    out["overlap_group_id"] = out["session_date"] + "_" + bucket_ns.astype(str)
    return out


def build_is_state_sample(df: pd.DataFrame, is_cut: pd.Timestamp) -> pd.DataFrame:
    # Include all eligible post-warmup RTH 5m states (including 'transition') so ER is untruncated.
    eligible = (
        (df["ts_utc"] <= is_cut)
        & (df["bar_in_session"] >= 15)
        & df["vwap_stretch"].notna()
        & df["er"].notna()
        & df["atr"].notna()
        & (df["ts_ny"].dt.minute % 5 == 0)
    )
    sub = df[eligible].copy()
    fwd_pts = sub["fwd_close_30"] - sub["next_open"]
    return pd.DataFrame({
        "cluster_day": sub["session_date"].astype(str).to_numpy(),
        "session_date": sub["session_date"].astype(str).to_numpy(),
        "asset": sub["symbol"].to_numpy(),
        "decision_time": sub["ts_utc"].to_numpy(),
        "hour_et": sub["ts_ny"].dt.hour.to_numpy(),
        "regime": sub["market_state"].to_numpy(),
        "er": sub["er"].to_numpy(),
        "signed_stretch": sub["vwap_stretch"].to_numpy(),
        "abs_stretch": sub["vwap_stretch"].abs().to_numpy(),
        "vwap": sub["vwap"].to_numpy(),
        "sigma": sub["vwap_sigma"].to_numpy(),
        "atr": sub["atr"].to_numpy(),
        "confidence": sub["confidence"].to_numpy(),
        "next_open": sub["next_open"].to_numpy(),
        "fwd_close_30": sub["fwd_close_30"].to_numpy(),
        "fwd_ret_30m_pts": fwd_pts.to_numpy(),
        "fwd_ret_30m_atr": (fwd_pts / sub["atr"]).to_numpy(),
    })


def day_clustered_ci(trades: pd.DataFrame, col: str = "net_R", n_boot: int = 1000, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    day_groups = [g[col].to_numpy() for _, g in trades.groupby("session_date")]
    n_days = len(day_groups)
    means = np.empty(n_boot, dtype=float)
    for b in range(n_boot):
        idx = rng.integers(0, n_days, size=n_days)
        sample = np.concatenate([day_groups[i] for i in idx])
        means[b] = float(sample.mean())
    return {
        "n_trades": int(len(trades)),
        "n_days": n_days,
        "n_overlap_groups": int(trades["overlap_group_id"].nunique()),
        "mean": round(float(trades[col].mean()), 4),
        "std": round(float(trades[col].std(ddof=1)), 4),
        "ci95_low": round(float(np.quantile(means, 0.025)), 4),
        "ci95_high": round(float(np.quantile(means, 0.975)), 4),
    }


def main():
    is_cut = pd.Timestamp("2024-06-30 23:59:59+00:00")
    es = compute_causal_features(load_rth_1m(pathlib.Path(r"C:\Users\Michelle\CSV\GLBX_ES_v0_ohlcv1m_2021_2026.parquet"), "ES"))
    nq = compute_causal_features(load_rth_1m(pathlib.Path(r"C:\Users\Michelle\CSV\GLBX_NQ_v0_ohlcv1m_2021_2026.parquet"), "NQ"))

    trades_is = pd.concat([build_is_trades(es, is_cut), build_is_trades(nq, is_cut)], ignore_index=True)
    state_is = pd.concat([build_is_state_sample(es, is_cut), build_is_state_sample(nq, is_cut)], ignore_index=True)

    reports_dir = ROOT / "reports"
    reports_dir.mkdir(exist_ok=True)
    trades_path = reports_dir / "trial001_trades_is.parquet"
    state_path = reports_dir / "trial001_state_sample_is.parquet"
    trades_is.to_parquet(trades_path, index=False)
    state_is.to_parquet(state_path, index=False)

    total_eligible_days = int(pd.concat([es[es["ts_utc"] <= is_cut]["session_date"], nq[nq["ts_utc"] <= is_cut]["session_date"]]).nunique())
    cost_stats = {}
    for asset in ("ES", "NQ"):
        sub = trades_is[trades_is["asset"] == asset]
        cost_pts = sub["spread_points"] + sub["commission_points"] + sub["slippage_points"]
        cost_stats[asset] = {
            "n": int(len(sub)),
            "trades_per_common_day": round(len(sub) / total_eligible_days, 3),
            "median_stop_points": round(float(sub["stop_points"].median()), 4),
            "median_cost_R": round(float(sub["cost_R"].median()), 4),
            "p75_cost_R": round(float(sub["cost_R"].quantile(0.75)), 4),
            "p90_cost_R": round(float(sub["cost_R"].quantile(0.90)), 4),
            "agg_cost_pts_over_agg_stop_pts": round(float(cost_pts.sum() / sub["stop_points"].sum()), 4),
            "spread_points": round(float(sub["spread_points"].iloc[0]), 4),
            "slippage_points": round(float(sub["slippage_points"].iloc[0]), 4),
            "commission_points": round(float(sub["commission_points"].iloc[0]), 4),
        }

    summary = {
        "common_eligible_is_days": total_eligible_days,
        "state_sample_is_rows": int(len(state_is)),
        "clustered_uncertainty_net_R": {
            "pooled": day_clustered_ci(trades_is, "net_R"),
            "trend": day_clustered_ci(trades_is[trades_is["regime"].isin(["trend_up", "trend_down"])], "net_R"),
            "balance": day_clustered_ci(trades_is[trades_is["regime"] == "balance"], "net_R"),
        },
        "clustered_uncertainty_raw_R": {
            "pooled": day_clustered_ci(trades_is, "raw_R"),
            "trend": day_clustered_ci(trades_is[trades_is["regime"].isin(["trend_up", "trend_down"])], "raw_R"),
            "balance": day_clustered_ci(trades_is[trades_is["regime"] == "balance"], "raw_R"),
        },
        "cost_decomposition": cost_stats,
    }
    (reports_dir / "trial_001_is_uncertainty.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
