# Final Demo / Defence Script

**Opening (30 seconds)**

“My project extends AlphaLab with a protective-put risk-control workbench. The financial question is whether a put overlay can reduce portfolio downside risk enough to justify its premium and transaction costs. I implemented the option-pricing and simulation engine in Python, exposed it through FastAPI, and connected it to the AlphaLab React workstation.”

**Architecture (45 seconds)**

“The user enters portfolio and option assumptions in the workbench. The API validates the inputs and calls a standalone numerical module. The module prices a European put using Black-Scholes-Merton, sizes whole option contracts, simulates terminal underlying prices using seeded geometric Brownian motion, and returns paired hedged and unhedged risk metrics. The CLI script independently reproduces the baseline JSON output.”

**Baseline results (60 seconds)**

“With a one-million portfolio, spot 100, strike 90, one-year maturity, 25% volatility and a 50% hedge ratio, the model prices the put at approximately 4.312 per share. Fifty contracts cost about 21,560 before transaction costs. In the baseline simulation, CVaR at 95% decreases from 37.81% unhedged to 26.06% hedged. The trade-off is that mean simulated return falls by about 0.39 percentage points, and the probability of a small loss rises because the premium is paid upfront.”

**Live interaction (60–90 seconds)**

“First I show the stress table. At a 30% underlying decline, the unhedged portfolio loses 30%, while the hedged portfolio loses about 22.16%. Next I increase the hedge ratio. Tail risk falls further, but the premium cost increases. Finally I increase volatility: the put becomes more expensive, which demonstrates why the price of insurance matters.”

**Validation (45 seconds)**

“The tests include an independent BSM pricing check using SciPy, fixed-seed reproducibility, whole-contract sizing, invalid-input rejection, zero-hedge equivalence, stress checks, and API validation. A second random seed provides a separate simulation holdout. This holdout uses the same assumed distribution, so it is not historical out-of-sample validation.”

**Limitations and close (45 seconds)**

“The results are conditional on constant-volatility GBM and BSM assumptions. The model does not include live option quotes, volatility skew, bid-ask spreads, taxes, liquidity, early close-out, or path-dependent drawdown. It is a research decision-support tool and does not execute trades. The evidence supports a clear cost-versus-tail-risk trade-off under the stated assumptions, not a guarantee of improved live performance.”

## Likely defence questions

**Why use CVaR as well as VaR?**  
VaR identifies a loss quantile, while CVaR measures the average loss in the tail beyond that quantile. The put is specifically intended to change the downside tail, so CVaR is a useful primary metric.

**Why use the same simulated paths for both strategies?**  
This creates a paired comparison. The hedged and unhedged portfolios experience identical simulated underlying outcomes, so the difference is attributable to the option overlay and its cost rather than different random samples.

**Why is the probability of loss higher after hedging?**  
The option premium is paid regardless of whether the put finishes in the money. It can turn otherwise small positive or near-zero outcomes into small losses, even while reducing severe downside outcomes.

**Why floor the contract count?**  
Exchange-traded options are generally traded in whole contracts. Flooring avoids exceeding the target hedge ratio. The reported actual hedge ratio can be below the target when the portfolio exposure is not an exact multiple of the contract multiplier.

**What would improve the model next?**  
Use timestamped option quotes and an implied-volatility surface, model jumps or stochastic volatility, include bid-ask and market impact, evaluate historical rolling hedges with point-in-time data, and include interim cash/margin and close-out mechanics.
