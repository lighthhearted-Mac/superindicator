"""Baseline superindicator: causal RTH VWAP stretch + Efficiency Ratio (Charter Section 13.3)."""
from __future__ import annotations

import json
import pathlib
from typing import Any, Dict, List

import numpy as np
import pandas as pd

from cost_model import CONTRACTS, compute_cost_in_r

# Frozen coarse baseline parameters (Trial #1 — no grid tuning)
ER_WINDOW = 20
ATR_WINDOW = 20
MIN_SESSION_BARS = 15
BALANCE_ER_MAX = 0.30
TREND_ER_MIN = 0.45
STRETCH_ENTRY_MIN = 1.50
TREND_STRETCH_MIN = 0.75
HORIZON_BARS = 30
COOLDOWN_BARS = 30
STOP_ATR_MULT = 1.5


def load_rth_1m(parquet_path: pathlib.Path, symbol: str) -> pd.DataFrame:
    df = pd.read_parquet(parquet_path).reset_index()
    ts_col = "ts_event" if "ts_event" in df.columns else df.columns[0]
    ts_utc = pd.to_datetime(df[ts_col], utc=True)
    ts_ny = ts_utc.dt.tz_convert("America/New_York")
    df["ts_utc"] = ts_utc
    df["ts_ny"] = ts_ny
    mins = ts_ny.dt.hour * 60 + ts_ny.dt.minute
    rth = df[(mins >= 570) & (mins < 960)].copy()
    rth["session_date"] = rth["ts_ny"].dt.date
    rth["symbol"] = symbol
    rth.sort_values("ts_utc", inplace=True)
    rth.reset_index(drop=True, inplace=True)
    return rth


def compute_causal_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    tp = (out["high"] + out["low"] + out["close"]) / 3.0
    vol = out["volume"].clip(lower=0.0)
    tp_v = tp * vol

    grp = out.groupby("session_date", sort=False)
    out["bar_in_session"] = grp.cumcount() + 1
    cum_vol = grp["volume"].cumsum().replace(0.0, np.nan)
    cum_tp_v = tp_v.groupby(out["session_date"], sort=False).cumsum()
    out["vwap"] = cum_tp_v / cum_vol

    # Causal volume-weighted variance within session: E[tp^2] - (E[tp])^2
    cum_tp2_v = ((tp ** 2) * vol).groupby(out["session_date"], sort=False).cumsum()
    var = (cum_tp2_v / cum_vol) - (out["vwap"] ** 2)
    out["vwap_sigma"] = np.sqrt(var.clip(lower=0.0))

    # Efficiency Ratio (causal rolling window within session)
    net_move = grp["close"].diff(ER_WINDOW).abs()
    abs_step = grp["close"].diff().abs()
    path_len = abs_step.groupby(out["session_date"], sort=False).rolling(ER_WINDOW).sum().reset_index(level=0, drop=True)
    out["er"] = (net_move / path_len.replace(0.0, np.nan)).clip(0.0, 1.0)

    # ATR within session
    prev_close = grp["close"].shift(1)
    tr = pd.concat(
        [
            out["high"] - out["low"],
            (out["high"] - prev_close).abs(),
            (out["low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    out["atr"] = tr.groupby(out["session_date"], sort=False).rolling(ATR_WINDOW).mean().reset_index(level=0, drop=True)

    valid_sigma = out["vwap_sigma"].where(out["vwap_sigma"] > (out["atr"] * 0.25))
    out["vwap_stretch"] = (out["close"] - out["vwap"]) / valid_sigma

    # Market state & superindicator outputs
    ready = (out["bar_in_session"] >= MIN_SESSION_BARS) & out["vwap_stretch"].notna() & out["er"].notna() & out["atr"].notna()
    is_balance = ready & (out["er"] < BALANCE_ER_MAX)
    is_trend_up = ready & (out["er"] >= TREND_ER_MIN) & (out["vwap_stretch"] >= TREND_STRETCH_MIN)
    is_trend_dn = ready & (out["er"] >= TREND_ER_MIN) & (out["vwap_stretch"] <= -TREND_STRETCH_MIN)

    state = np.full(len(out), "transition", dtype=object)
    state[is_balance] = "balance"
    state[is_trend_up] = "trend_up"
    state[is_trend_dn] = "trend_down"
    out["market_state"] = state

    # Directional pressure (-100 to +100)
    pressure = np.zeros(len(out), dtype=float)
    bal_press = -np.clip(out["vwap_stretch"] / 3.0, -1.0, 1.0) * 100.0
    pressure[is_balance] = bal_press[is_balance]
    pressure[is_trend_up] = np.clip(out["vwap_stretch"] / 3.0, 0.0, 1.0)[is_trend_up] * 100.0
    pressure[is_trend_dn] = np.clip(out["vwap_stretch"] / 3.0, -1.0, 0.0)[is_trend_dn] * 100.0
    out["directional_pressure"] = pressure

    # Confidence (0 to 100): 0 in transition; scales with regime separation & stretch
    conf = np.zeros(len(out), dtype=float)
    bal_conf = np.clip((BALANCE_ER_MAX - out["er"]) / BALANCE_ER_MAX, 0.0, 1.0) * 50.0 + np.clip(out["vwap_stretch"].abs() / 3.0, 0.0, 1.0) * 50.0
    tr_conf = np.clip((out["er"] - TREND_ER_MIN) / (1.0 - TREND_ER_MIN), 0.0, 1.0) * 50.0 + np.clip(out["vwap_stretch"].abs() / 3.0, 0.0, 1.0) * 50.0
    conf[is_balance] = bal_conf[is_balance]
    conf[is_trend_up | is_trend_dn] = tr_conf[is_trend_up | is_trend_dn]
    out["confidence"] = conf

    # Next-bar open (earliest executable price) & 30m forward outcomes within same session
    out["next_open"] = grp["open"].shift(-1)
    out["next_ts"] = grp["ts_utc"].shift(-1)
    out["fwd_close_30"] = grp["close"].shift(-1 - HORIZON_BARS)
    return out


def extract_non_overlapping_signals(df: pd.DataFrame) -> pd.DataFrame:
    symbol = str(df["symbol"].iloc[0])
    tick = CONTRACTS[symbol].tick_size
    sig_mask = (
        ((df["market_state"] == "balance") & (df["vwap_stretch"].abs() >= STRETCH_ENTRY_MIN))
        | (df["market_state"].isin(["trend_up", "trend_down"]))
    ) & df["next_open"].notna() & df["fwd_close_30"].notna()

    idxs = np.flatnonzero(sig_mask.to_numpy())
    selected: List[int] = []
    last_idx = -COOLDOWN_BARS - 1
    sess_arr = df["session_date"].to_numpy()
    last_sess = None
    for idx in idxs:
        if sess_arr[idx] == last_sess and (idx - last_idx) < COOLDOWN_BARS:
            continue
        selected.append(int(idx))
        last_idx = int(idx)
        last_sess = sess_arr[idx]

    sub = df.iloc[selected].copy()
    direction = np.where(sub["directional_pressure"] >= 0, 1.0, -1.0)
    stop_pts = np.maximum(sub["atr"] * STOP_ATR_MULT, tick * 4.0)
    raw_r = direction * (sub["fwd_close_30"] - sub["next_open"]) / stop_pts
    cost_r = np.array([compute_cost_in_r(symbol, float(sp), "RTH")["cost_R"] for sp in stop_pts])

    sub["direction"] = np.where(direction > 0, "long", "short")
    sub["stop_points"] = stop_pts
    sub["raw_R"] = raw_r
    sub["cost_R"] = cost_r
    sub["net_R"] = raw_r - cost_r
    return sub


def summarize_trades(trades: pd.DataFrame) -> Dict[str, Any]:
    if len(trades) == 0:
        return {"n": 0}
    days = max(1, int(trades["session_date"].nunique()))
    net = trades["net_R"]
    raw = trades["raw_R"]
    wins = net[net > 0].sum()
    losses = abs(net[net < 0].sum())
    pf = float(wins / losses) if losses > 0 else float("inf")
    return {
        "n": int(len(trades)),
        "trades_per_day": round(len(trades) / days, 3),
        "win_rate": round(float((net > 0).mean()), 4),
        "mean_raw_R": round(float(raw.mean()), 4),
        "mean_cost_R": round(float(trades["cost_R"].mean()), 4),
        "mean_net_R": round(float(net.mean()), 4),
        "profit_factor": round(pf, 4),
    }


def score_buckets(trades: pd.DataFrame) -> List[Dict[str, Any]]:
    if len(trades) < 25:
        return []
    df = trades.copy()
    df["bucket"] = pd.qcut(df["confidence"], q=5, labels=False, duplicates="drop")
    rows = []
    for b, grp in df.groupby("bucket"):
        s = summarize_trades(grp)
        s["conf_bucket"] = int(b)
        s["conf_min"] = round(float(grp["confidence"].min()), 2)
        s["conf_max"] = round(float(grp["confidence"].max()), 2)
        rows.append(s)
    return rows


def run_baseline() -> Dict[str, Any]:
    es = compute_causal_features(load_rth_1m(pathlib.Path(r"C:\Users\Michelle\CSV\GLBX_ES_v0_ohlcv1m_2021_2026.parquet"), "ES"))
    nq = compute_causal_features(load_rth_1m(pathlib.Path(r"C:\Users\Michelle\CSV\GLBX_NQ_v0_ohlcv1m_2021_2026.parquet"), "NQ"))

    pooled = pd.concat([extract_non_overlapping_signals(es), extract_non_overlapping_signals(nq)], ignore_index=True)
    is_cut = pd.Timestamp("2024-06-30 23:59:59+00:00")
    oos_start = pd.Timestamp("2024-07-02 00:00:00+00:00")  # 24h purge/embargo gap

    is_df = pooled[pooled["ts_utc"] <= is_cut]
    oos_df = pooled[pooled["ts_utc"] >= oos_start]

    report = {
        "trial_id": 1,
        "params": {
            "er_window": ER_WINDOW, "atr_window": ATR_WINDOW,
            "balance_er_max": BALANCE_ER_MAX, "trend_er_min": TREND_ER_MIN,
            "stretch_entry_min": STRETCH_ENTRY_MIN, "trend_stretch_min": TREND_STRETCH_MIN,
            "horizon_bars": HORIZON_BARS, "stop_atr_mult": STOP_ATR_MULT,
        },
        "in_sample": {
            "pooled": summarize_trades(is_df),
            "long": summarize_trades(is_df[is_df["direction"] == "long"]),
            "short": summarize_trades(is_df[is_df["direction"] == "short"]),
            "balance": summarize_trades(is_df[is_df["market_state"] == "balance"]),
            "trend": summarize_trades(is_df[is_df["market_state"].isin(["trend_up", "trend_down"])]),
            "confidence_quintiles": score_buckets(is_df),
        },
        "out_of_sample": {
            "pooled": summarize_trades(oos_df),
            "long": summarize_trades(oos_df[oos_df["direction"] == "long"]),
            "short": summarize_trades(oos_df[oos_df["direction"] == "short"]),
            "balance": summarize_trades(oos_df[oos_df["market_state"] == "balance"]),
            "trend": summarize_trades(oos_df[oos_df["market_state"].isin(["trend_up", "trend_down"])]),
            "es": summarize_trades(oos_df[oos_df["symbol"] == "ES"]),
            "nq": summarize_trades(oos_df[oos_df["symbol"] == "NQ"]),
            "confidence_quintiles": score_buckets(oos_df),
        },
    }
    return report


if __name__ == "__main__":
    print(json.dumps(run_baseline(), indent=2))
