"""Protective-put portfolio risk simulation.

The model uses Black-Scholes-Merton for a European put premium and a seeded
geometric-Brownian-motion simulation for terminal portfolio outcomes. It is a
research scenario tool, not an execution or investment-advice system.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from math import erf, exp, floor, log, sqrt
from typing import Any

import numpy as np


@dataclass(frozen=True)
class ProtectivePutInputs:
    spot: float = 100.0
    strike: float = 90.0
    maturity_years: float = 1.0
    risk_free_rate: float = 0.03
    dividend_yield: float = 0.0
    volatility: float = 0.25
    expected_return: float = 0.07
    portfolio_value: float = 1_000_000.0
    hedge_ratio: float = 0.5
    contract_multiplier: int = 100
    trading_cost_bps: float = 5.0
    paths: int = 50_000
    seed: int = 20270101


def _validate(inputs: ProtectivePutInputs) -> None:
    positive = {
        "spot": inputs.spot,
        "strike": inputs.strike,
        "maturity_years": inputs.maturity_years,
        "volatility": inputs.volatility,
        "portfolio_value": inputs.portfolio_value,
        "contract_multiplier": inputs.contract_multiplier,
    }
    for name, value in positive.items():
        if not np.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite positive number")
    for name, value in {
        "hedge_ratio": inputs.hedge_ratio,
        "trading_cost_bps": inputs.trading_cost_bps,
    }.items():
        if not np.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and non-negative")
    if inputs.hedge_ratio > 1:
        raise ValueError("hedge_ratio must be between 0 and 1")
    if inputs.trading_cost_bps > 10_000:
        raise ValueError("trading_cost_bps cannot exceed 10000")
    if not np.isfinite(inputs.risk_free_rate) or not np.isfinite(inputs.dividend_yield):
        raise ValueError("rates must be finite")
    if not np.isfinite(inputs.expected_return):
        raise ValueError("expected_return must be finite")
    if not isinstance(inputs.contract_multiplier, int):
        raise ValueError("contract_multiplier must be an integer")
    if not isinstance(inputs.paths, int) or inputs.paths < 1_000 or inputs.paths > 1_000_000:
        raise ValueError("paths must be an integer between 1000 and 1000000")
    if not isinstance(inputs.seed, int) or inputs.seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if not -1 <= inputs.risk_free_rate <= 1 or not -1 <= inputs.dividend_yield <= 1:
        raise ValueError("risk_free_rate and dividend_yield must be between -1 and 1")
    if not -1 <= inputs.expected_return <= 5:
        raise ValueError("expected_return must be between -1 and 5")
    if inputs.maturity_years > 10 or inputs.volatility > 5:
        raise ValueError("maturity_years and volatility must not exceed 10 and 5 respectively")


def _normal_cdf(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def black_scholes_put(spot: float, strike: float, maturity: float,
                      risk_free_rate: float, dividend_yield: float,
                      volatility: float) -> float:
    """Return a European put price under Black-Scholes-Merton assumptions."""
    if min(spot, strike, maturity, volatility) <= 0:
        raise ValueError("spot, strike, maturity and volatility must be positive")
    root_t = sqrt(maturity)
    d1 = (log(spot / strike) + (risk_free_rate - dividend_yield + 0.5 * volatility**2) * maturity) / (volatility * root_t)
    d2 = d1 - volatility * root_t
    return strike * exp(-risk_free_rate * maturity) * _normal_cdf(-d2) - spot * exp(-dividend_yield * maturity) * _normal_cdf(-d1)


def _tail_metrics(returns: np.ndarray) -> dict[str, float]:
    q05 = float(np.quantile(returns, 0.05))
    tail = returns[returns <= q05]
    return {
        "mean_return": float(np.mean(returns)),
        "volatility": float(np.std(returns, ddof=1)),
        "var_95_loss": max(0.0, -q05),
        "cvar_95_loss": max(0.0, -float(np.mean(tail))) if tail.size else 0.0,
        "probability_of_loss": float(np.mean(returns < 0.0)),
        "worst_return": float(np.min(returns)),
        "best_return": float(np.max(returns)),
    }


def evaluate_protective_put(inputs: ProtectivePutInputs) -> dict[str, Any]:
    """Compare unhedged and protective-put portfolios under seeded GBM paths."""
    _validate(inputs)
    put_price = black_scholes_put(
        inputs.spot, inputs.strike, inputs.maturity_years,
        inputs.risk_free_rate, inputs.dividend_yield, inputs.volatility,
    )
    shares = inputs.portfolio_value / inputs.spot
    hedged_shares = shares * inputs.hedge_ratio
    contracts = floor(hedged_shares / inputs.contract_multiplier)
    hedged_shares = contracts * inputs.contract_multiplier
    actual_hedge_ratio = hedged_shares / shares
    premium = contracts * inputs.contract_multiplier * put_price
    transaction_cost = premium * inputs.trading_cost_bps / 10_000.0
    total_hedge_cost = premium + transaction_cost

    rng = np.random.default_rng(inputs.seed)
    z = rng.standard_normal(inputs.paths)
    terminal_spot = inputs.spot * np.exp(
        (inputs.expected_return - 0.5 * inputs.volatility**2)
        * inputs.maturity_years
        + inputs.volatility * sqrt(inputs.maturity_years) * z
    )
    underlying_value = shares * terminal_spot
    put_payoff = hedged_shares * np.maximum(inputs.strike - terminal_spot, 0.0)
    unhedged_returns = underlying_value / inputs.portfolio_value - 1.0
    hedged_returns = (underlying_value + put_payoff - total_hedge_cost) / inputs.portfolio_value - 1.0

    scenarios = []
    for shock in (-0.30, -0.20, -0.10, 0.0, 0.10, 0.20, 0.30):
        terminal = inputs.spot * (1.0 + shock)
        base_value = shares * terminal
        payoff = hedged_shares * max(inputs.strike - terminal, 0.0)
        scenarios.append({
            "underlying_shock": shock,
            "unhedged_return": base_value / inputs.portfolio_value - 1.0,
            "hedged_return": (base_value + payoff - total_hedge_cost) / inputs.portfolio_value - 1.0,
        })

    vol_sensitivity = []
    for multiplier in (0.8, 1.0, 1.2):
        vol = inputs.volatility * multiplier
        vol_sensitivity.append({
            "volatility": vol,
            "put_premium_per_share": black_scholes_put(
                inputs.spot, inputs.strike, inputs.maturity_years,
                inputs.risk_free_rate, inputs.dividend_yield, vol,
            ),
        })

    hedge_sensitivity = []
    for ratio in (0.0, 0.25, 0.5, 0.75, 1.0):
        ratio_shares = shares * ratio
        ratio_contracts = floor(ratio_shares / inputs.contract_multiplier)
        ratio_hedged_shares = ratio_contracts * inputs.contract_multiplier
        ratio_premium = ratio_contracts * inputs.contract_multiplier * put_price
        ratio_cost = ratio_premium * (1.0 + inputs.trading_cost_bps / 10_000.0)
        ratio_returns = (
            underlying_value + ratio_hedged_shares * np.maximum(inputs.strike - terminal_spot, 0.0)
            - ratio_cost
        ) / inputs.portfolio_value - 1.0
        hedge_sensitivity.append({
            "target_hedge_ratio": ratio,
            "actual_hedge_ratio": ratio_hedged_shares / shares,
            "contracts": ratio_contracts,
            "total_hedge_cost": ratio_cost,
            "cvar_95_loss": _tail_metrics(ratio_returns)["cvar_95_loss"],
            "mean_return": float(np.mean(ratio_returns)),
        })

    holdout_rng = np.random.default_rng(inputs.seed + 1)
    holdout_z = holdout_rng.standard_normal(inputs.paths)
    holdout_terminal = inputs.spot * np.exp(
        (inputs.expected_return - 0.5 * inputs.volatility**2) * inputs.maturity_years
        + inputs.volatility * sqrt(inputs.maturity_years) * holdout_z
    )
    holdout_underlying = shares * holdout_terminal
    holdout_put_payoff = hedged_shares * np.maximum(inputs.strike - holdout_terminal, 0.0)
    holdout_unhedged = holdout_underlying / inputs.portfolio_value - 1.0
    holdout_hedged = (
        holdout_underlying + holdout_put_payoff - total_hedge_cost
    ) / inputs.portfolio_value - 1.0

    unhedged_metrics = _tail_metrics(unhedged_returns)
    hedged_metrics = _tail_metrics(hedged_returns)
    return {
        "model": "Black-Scholes-Merton put premium + seeded GBM terminal simulation",
        "assumptions": asdict(inputs),
        "option": {
            "kind": "European put",
            "premium_per_share": put_price,
            "shares_exposed": shares,
            "hedged_shares": hedged_shares,
            "contracts": contracts,
            "actual_hedge_ratio": actual_hedge_ratio,
            "premium_total": premium,
            "transaction_cost": transaction_cost,
            "total_hedge_cost": total_hedge_cost,
            "premium_pct_portfolio": premium / inputs.portfolio_value,
        },
        "comparison": {
            "unhedged": unhedged_metrics,
            "hedged": hedged_metrics,
            "cvar_improvement": unhedged_metrics["cvar_95_loss"] - hedged_metrics["cvar_95_loss"],
            "var_improvement": unhedged_metrics["var_95_loss"] - hedged_metrics["var_95_loss"],
            "mean_return_drag": unhedged_metrics["mean_return"] - hedged_metrics["mean_return"],
        },
        "stress_scenarios": scenarios,
        "volatility_sensitivity": vol_sensitivity,
        "hedge_ratio_sensitivity": hedge_sensitivity,
        "holdout_comparison": {
            "seed": inputs.seed + 1,
            "unhedged": _tail_metrics(holdout_unhedged),
            "hedged": _tail_metrics(holdout_hedged),
        },
        "simulation": {"paths": inputs.paths, "seed": inputs.seed},
        "disclaimer": "Research simulation only. Assumes European exercise, continuous GBM, constant volatility and frictionless underlying exposure apart from stated option costs. Not a trading instruction.",
    }
