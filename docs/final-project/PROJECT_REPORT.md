# Protective-Put Risk-Control Module for AlphaLab

**Course:** Artificial Intelligence in Finance  
**Project type:** Individual final project  
**Implementation:** AlphaLab Python risk module, FastAPI endpoint, React/TypeScript workbench

## Abstract

This project adds a protective-put risk-control feature to AlphaLab. It compares an unhedged long underlying portfolio with the same portfolio overlaid by European protective puts. The put premium is calculated using the Black-Scholes-Merton (BSM) model. Terminal underlying prices are simulated with a seeded geometric Brownian motion (GBM) process. The application reports premium and transaction costs, simulated return distributions, 95% Value-at-Risk (VaR), 95% Conditional Value-at-Risk (CVaR), probability of loss, deterministic price-shock scenarios, volatility sensitivity, hedge-ratio sensitivity, and an independent-seed simulation holdout.

The baseline experiment uses a portfolio value of 1,000,000, spot 100, strike 90, one-year maturity, risk-free rate 3%, dividend yield 0%, volatility 25%, expected underlying price return 7%, hedge ratio 50%, contract multiplier 100, transaction cost 5 basis points of premium, 50,000 paths, and seed 20,270,101. Under these assumptions, the put premium is 4.31197 per share and 50 contracts cost 21,559.87 before transaction costs. Simulated CVaR(95%) falls from 37.81% unhedged to 26.06% hedged, an 11.75 percentage-point reduction, while mean simulated return falls by 0.39 percentage points. A second sample using seed 20,270,102 shows a similar CVaR reduction, from 37.52% to 25.92%.

These results are conditional on a simplified model and are not evidence that the hedge will improve realised returns in live markets.

## 1. Financial objective and scope

### 1.1 Problem and decision-maker

A portfolio manager with a long equity or ETF exposure may want to reduce losses in adverse market states without liquidating the underlying position. A protective put purchases downside convexity: the option payoff offsets part of the underlying loss below the strike, but the premium and transaction costs reduce portfolio return in benign or rising markets.

The decision supported by this feature is: **what hedge ratio and strike/maturity assumptions produce a defensible trade-off between downside-risk reduction and hedging cost?** The intended user is a portfolio researcher or risk analyst using AlphaLab for scenario analysis, not an execution trader.

### 1.2 Success measures

The feature is evaluated on:

- Correct European put pricing against an independent implementation of the BSM formula.
- Correct contract sizing, premium and transaction-cost arithmetic.
- Change in simulated 95% VaR and CVaR after hedging.
- Mean-return drag and probability of loss.
- Outcomes under deterministic underlying shocks from -30% to +30%.
- Sensitivity to volatility and hedge ratio.
- Reproducibility under a fixed seed and consistency under a separate seed.
- Rejection of invalid input values.

## 2. Architecture and design

```text
React ProtectivePutWorkbench
        |
        | POST /api/hedging/protective-put
        v
FastAPI hedging router (Pydantic input validation)
        |
        v
alphalab.risk.protective_put
   |                     |
   | BSM put pricing     | seeded GBM terminal scenarios
   v                     v
Premium / contract       Hedged and unhedged returns
sizing / costs           VaR, CVaR, scenarios, sensitivities
        \                 /
         v               v
          JSON result to workbench
```

The numerical engine is isolated in `alphalab/risk/protective_put.py`, so it can be called independently of the user interface. The FastAPI router exposes a typed request contract and maps invalid inputs to HTTP 422. The React workbench provides editable assumptions and renders the comparison tables. A command-line script writes a reproducible JSON result for audit and report preparation.

The option contract count is rounded down to a whole number. The actual hedge ratio can therefore be below the requested target when the portfolio share count is not divisible by the contract multiplier. The simulation does not submit orders and does not connect to a broker.

## 3. Model and implementation

### 3.1 BSM European put

For spot \(S_0\), strike \(K\), maturity \(T\), continuously compounded risk-free rate \(r\), dividend yield \(q\), and volatility \(\sigma\):

\[
d_1 = \frac{\ln(S_0/K)+(r-q+\sigma^2/2)T}{\sigma\sqrt{T}},\qquad d_2=d_1-\sigma\sqrt{T}
\]

\[
P=Ke^{-rT}\Phi(-d_2)-S_0e^{-qT}\Phi(-d_1)
\]

The normal CDF is evaluated with the error function. Portfolio shares equal portfolio value divided by spot. The target number of contracts is floored to a whole contract; the option premium equals contracts multiplied by multiplier and premium per share. Transaction cost is applied to the premium in basis points.

### 3.2 Terminal-price simulation

The physical-measure price process is:

\[
S_T=S_0\exp\left[(\mu-\tfrac12\sigma^2)T+\sigma\sqrt{T}Z\right],\quad Z\sim N(0,1)
\]

where \(\mu\) is the user-supplied expected underlying price return. The same terminal price draws are used for hedged and unhedged portfolios, so the comparison is paired and isolates the option overlay under the same market scenarios.

For \(N\) underlying shares and \(N_h\) hedged shares, terminal values are:

\[
V_T^{U}=NS_T,\qquad V_T^{H}=NS_T+N_h\max(K-S_T,0)-C_H
\]

where \(C_H\) is the premium plus stated transaction cost. Returns are measured against initial portfolio value. VaR(95%) is the negative fifth percentile of returns, floored at zero loss; CVaR(95%) is the negative average return in the worst five percent of outcomes, also floored at zero loss.

### 3.3 Sensitivity and holdout

The engine varies volatility to 80%, 100%, and 120% of the baseline and reports the resulting BSM premium. It evaluates target hedge ratios of 0%, 25%, 50%, 75%, and 100% using the same baseline simulated price paths. A separate seeded sample (`seed + 1`) provides a simulation holdout check. This is a Monte Carlo reproducibility/generalisation check under the same assumed distribution, not a historical out-of-sample test.

## 4. Baseline experiment

| Input | Value |
|---|---:|
| Portfolio value | 1,000,000 |
| Spot / strike | 100 / 90 |
| Maturity | 1 year |
| Risk-free rate / dividend yield | 3% / 0% |
| Volatility / expected price return | 25% / 7% |
| Hedge ratio / contract multiplier | 50% / 100 |
| Transaction cost | 5 bps of premium |
| Paths / seed | 50,000 / 20,270,101 |

### 4.1 Baseline results

| Metric | Unhedged | Protective put |
|---|---:|---:|
| Mean simulated return | 7.20% | 6.81% |
| Simulated return standard deviation | 27.30% | 25.11% |
| VaR 95% loss | 31.25% | 22.78% |
| CVaR 95% loss | 37.81% | 26.06% |
| Probability of loss | 43.99% | 47.24% |
| Worst simulated return | -63.41% | -38.86% |

The 50% hedge reduces CVaR by 11.75 percentage points and VaR by 8.47 percentage points in the baseline sample. Mean return is lower by 0.39 percentage points, and the probability of a small loss increases because the premium is paid upfront. This illustrates the intended trade-off: protection in the left tail is purchased at a cost that can make modestly negative outcomes more frequent.

### 4.2 Cost and contract sizing

The BSM premium is 4.31197 per share. A 1,000,000 portfolio at spot 100 represents 10,000 shares. A 50% target hedge therefore covers 5,000 shares, or 50 contracts at a 100-share multiplier. Premium cost is 21,559.87; the 5 bps transaction cost is 10.78; total hedge cost is 21,570.65, or approximately 2.16% of portfolio value.

### 4.3 Deterministic stress scenarios

| Underlying shock | Unhedged return | Hedged return |
|---:|---:|---:|
| -30% | -30.00% | -22.16% |
| -20% | -20.00% | -17.16% |
| -10% | -10.00% | -12.16% |
| 0% | 0.00% | -2.16% |
| +10% | +10.00% | +7.84% |
| +20% | +20.00% | +17.84% |
| +30% | +30.00% | +27.84% |

The put improves outcomes below the strike, but the portfolio still loses money in a -30% shock because only half of the exposure is hedged and the premium is paid. In flat and rising scenarios, the premium creates a return drag.

### 4.4 Hedge-ratio sensitivity

| Target hedge ratio | Contracts | Hedge cost | CVaR 95% |
|---:|---:|---:|---:|
| 0% | 0 | 0.00 | 37.81% |
| 25% | 25 | 10,785.32 | 31.93% |
| 50% | 50 | 21,570.65 | 26.06% |
| 75% | 75 | 32,355.97 | 20.19% |
| 100% | 100 | 43,141.30 | 14.31% |

Increasing the hedge ratio reduces simulated CVaR in this model, but increases premium outlay and reduces mean return. The table does not establish an optimal hedge ratio: an actual choice requires a risk budget, liquidity constraints, option bid-ask spreads, and a realistic volatility surface.

### 4.5 Volatility sensitivity

| Volatility | Put premium per share |
|---:|---:|
| 20% | 2.76933 |
| 25% | 4.31197 |
| 30% | 5.94635 |

Higher implied/model volatility increases the put premium, making protection more expensive.

### 4.6 Independent-seed holdout

Using seed 20,270,102 with another 50,000 paths, unhedged CVaR(95%) is 37.52%, compared with 25.92% for the hedged portfolio. The direction and approximate magnitude of the baseline effect persist in this second simulated sample. Because both samples use the same GBM assumptions, this does not test model risk or historical regime changes.

## 5. Validation and test plan

Automated tests are included in `tests/risk/test_protective_put.py` and `tests/api/test_hedging_api.py`.

- Independent BSM formula check using `scipy.stats.norm.cdf`.
- Intrinsic lower-bound and positive premium checks.
- Fixed-seed reproducibility.
- Deep-downside stress test showing the put overlay improves the terminal outcome.
- Zero-hedge equivalence to the unhedged portfolio.
- Whole-contract sizing and no-overhedge check.
- Hedge-ratio and independent-seed holdout output checks.
- Invalid-input rejection for spot, strike, hedge ratio, and path count.
- API response shape, reproducibility, and HTTP 422 validation.

The same random terminal prices are used for the paired hedged/unhedged comparison. No future historical observations are used: this project uses synthetic draws, not historical data. The independent-seed sample is kept separate from the baseline sample. This avoids historical look-ahead in the simulation experiment, but does not validate the assumed return distribution.

**Execution status:** all 12 numerical-engine pytest cases passed using an isolated package-loading harness. A separate isolated FastAPI-router smoke test passed for a valid request, deterministic response, seven stress scenarios, and HTTP 422 on an invalid hedge ratio. The core smoke log also confirms reproducibility and an independent SciPy BSM calculation. The full AlphaLab application test suite and React production build could not be executed in this environment because the uploaded repository dependencies were not installed (`pyarrow` is missing and package network access was unavailable; frontend `node_modules` is also absent). Run the full commands in the run guide on a machine with the declared dependencies before submission. Do not describe the full suite as passed until that run succeeds.

## 6. Interpretation, benefits, costs and risks

The results support the narrow claim that, under the specified BSM premium and GBM terminal-price assumptions, a 50% protective-put overlay reduces simulated left-tail loss measures. The benefit is not free: the premium and transaction costs reduce mean return, and the probability of a negative return can rise because the premium is incurred even when the put expires out of the money.

The principal limitations are:

1. Constant-volatility GBM understates jumps, volatility clustering, stochastic volatility, and fat tails.
2. BSM assumes a European option and a constant volatility/rate/dividend yield; actual option prices have skew, term structure, and early-exercise features where applicable.
3. The model does not use live option quotes, bid-ask spreads, market impact, taxes, funding costs, or liquidity constraints. Transaction costs are a simple premium-based bps assumption.
4. Fractional underlying shares are allowed in the portfolio exposure calculation; option contracts are integer-sized by flooring. Actual share lots and contract specifications may differ.
5. The model is terminal-only. It does not model path-dependent drawdown, interim margin/collateral, rebalancing, rolling, or early close-out.
6. The assumed expected return and volatility are inputs, not forecasts. Small changes can materially change results.
7. No historical dataset or real portfolio is used, so the findings cannot be generalised directly to a live strategy.

## 7. Conclusion

The AlphaLab extension provides a reproducible protective-put research workflow: typed assumptions enter through a FastAPI endpoint, a standalone Python engine prices and simulates the hedge, and a React workbench displays costs, risk measures, deterministic stresses, and sensitivities. The baseline and independent-seed simulation show meaningful model-conditional tail-risk reduction at a measurable premium cost. The tool is useful for comparing hedge structures and making assumptions explicit, but it should not be treated as an automated trading recommendation or evidence of live-market profitability.
