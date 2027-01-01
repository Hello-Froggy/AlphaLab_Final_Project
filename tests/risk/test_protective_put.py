import numpy as np
import pytest

from alphalab.risk.protective_put import (
    ProtectivePutInputs,
    black_scholes_put,
    evaluate_protective_put,
)


def test_put_price_respects_intrinsic_lower_bound():
    price = black_scholes_put(100, 90, 1, 0.03, 0.0, 0.25)
    assert price >= max(90 * np.exp(-0.03) - 100, 0)
    assert price > 0


def test_simulation_is_reproducible():
    inputs = ProtectivePutInputs(paths=2_000, seed=42)
    first = evaluate_protective_put(inputs)
    second = evaluate_protective_put(inputs)
    assert first == second


def test_full_protective_put_reduces_loss_in_deep_downside_scenario():
    result = evaluate_protective_put(ProtectivePutInputs(
        spot=100, strike=95, hedge_ratio=1.0, paths=2_000, seed=7,
    ))
    downside = next(row for row in result["stress_scenarios"] if row["underlying_shock"] == -0.3)
    assert downside["hedged_return"] > downside["unhedged_return"]


def test_zero_hedge_ratio_has_no_option_cost_or_payoff():
    result = evaluate_protective_put(ProtectivePutInputs(hedge_ratio=0, paths=2_000))
    assert result["option"]["total_hedge_cost"] == 0
    assert result["comparison"]["unhedged"] == result["comparison"]["hedged"]


@pytest.mark.parametrize("kwargs", [
    {"spot": 0}, {"strike": -1}, {"hedge_ratio": 1.1}, {"paths": 999},
])
def test_invalid_inputs_are_rejected(kwargs):
    values = {"paths": 2_000}
    values.update(kwargs)
    with pytest.raises(ValueError):
        evaluate_protective_put(ProtectivePutInputs(**values))


def test_black_scholes_price_matches_independent_scipy_cdf_calculation():
    from math import exp, log, sqrt
    from scipy.stats import norm

    spot, strike, maturity, rate, dividend, volatility = 100, 90, 1, 0.03, 0.01, 0.25
    d1 = (log(spot / strike) + (rate - dividend + 0.5 * volatility**2) * maturity) / (volatility * sqrt(maturity))
    d2 = d1 - volatility * sqrt(maturity)
    independent = strike * exp(-rate * maturity) * norm.cdf(-d2) - spot * exp(-dividend * maturity) * norm.cdf(-d1)
    assert black_scholes_put(spot, strike, maturity, rate, dividend, volatility) == pytest.approx(independent, abs=1e-10)


def test_option_contract_count_is_whole_number_and_never_exceeds_target_hedge():
    result = evaluate_protective_put(ProtectivePutInputs(
        portfolio_value=10_500, spot=100, contract_multiplier=100,
        hedge_ratio=1.0, paths=2_000,
    ))
    assert result["option"]["contracts"] == 1
    assert result["option"]["hedged_shares"] == 100
    assert result["option"]["actual_hedge_ratio"] <= 1.0


def test_hedge_ratio_sensitivity_and_independent_seed_holdout_are_returned():
    result = evaluate_protective_put(ProtectivePutInputs(paths=2_000, seed=123))
    assert [row["target_hedge_ratio"] for row in result["hedge_ratio_sensitivity"]] == [0, 0.25, 0.5, 0.75, 1]
    assert result["holdout_comparison"]["seed"] == 124
    assert result["holdout_comparison"]["hedged"]["cvar_95_loss"] < result["holdout_comparison"]["unhedged"]["cvar_95_loss"]


def test_non_integer_path_count_is_rejected():
    with pytest.raises(ValueError, match="paths must be an integer"):
        evaluate_protective_put(ProtectivePutInputs(paths=2_000.5))
