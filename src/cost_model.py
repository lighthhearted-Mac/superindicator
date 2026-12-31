"""Execution cost model in R for ES, NQ, and MNQ (Charter Sections 3.6, 13.6)."""
from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ContractSpec:
    symbol: str
    tick_size: float
    point_value: float
    rt_commission: float
    rth_spread_ticks: float
    eth_spread_ticks: float
    rt_slippage_ticks: float


# ES spread empirically anchored to GLBX_ES_v0_bbo1m_2021_2026.parquet:
# RTH mean = 0.2594 pts (1.04 ticks), ETH mean = 0.2795 pts (1.12 ticks).
# NQ/MNQ use conservative 2-tick spread + 2-tick/side (4 ticks RT) slippage.
CONTRACTS: Dict[str, ContractSpec] = {
    "ES": ContractSpec(
        symbol="ES",
        tick_size=0.25,
        point_value=50.0,
        rt_commission=4.50,
        rth_spread_ticks=1.04,
        eth_spread_ticks=1.12,
        rt_slippage_ticks=2.0,
    ),
    "NQ": ContractSpec(
        symbol="NQ",
        tick_size=0.25,
        point_value=20.0,
        rt_commission=4.50,
        rth_spread_ticks=2.0,
        eth_spread_ticks=3.0,
        rt_slippage_ticks=4.0,
    ),
    "MNQ": ContractSpec(
        symbol="MNQ",
        tick_size=0.25,
        point_value=2.0,
        rt_commission=1.50,
        rth_spread_ticks=2.0,
        eth_spread_ticks=3.0,
        rt_slippage_ticks=4.0,
    ),
}


def compute_cost_in_r(symbol: str, stop_points: float, session: str = "RTH") -> Dict[str, float]:
    """Return all-in round-trip execution cost in dollars and in R units."""
    spec = CONTRACTS[symbol.upper()]
    if stop_points <= 0:
        raise ValueError("stop_points must be positive")
    tick_dollars = spec.tick_size * spec.point_value
    spread_ticks = spec.rth_spread_ticks if session.upper() == "RTH" else spec.eth_spread_ticks
    spread_dollars = spread_ticks * tick_dollars
    slippage_dollars = spec.rt_slippage_ticks * tick_dollars
    total_cost_dollars = spread_dollars + slippage_dollars + spec.rt_commission
    risk_dollars = stop_points * spec.point_value
    return {
        "symbol": spec.symbol,
        "session": session.upper(),
        "stop_points": float(stop_points),
        "risk_dollars": round(risk_dollars, 2),
        "spread_dollars": round(spread_dollars, 2),
        "slippage_dollars": round(slippage_dollars, 2),
        "commission_dollars": round(spec.rt_commission, 2),
        "total_cost_dollars": round(total_cost_dollars, 2),
        "cost_R": round(total_cost_dollars / risk_dollars, 6),
    }
