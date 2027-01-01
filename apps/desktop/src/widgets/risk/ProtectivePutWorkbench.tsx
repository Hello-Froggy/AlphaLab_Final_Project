import { useState } from "react"
import { Activity, Calculator, ShieldCheck } from "lucide-react"

import { api } from "@/lib/api"

type Inputs = {
  spot: number
  strike: number
  maturity_years: number
  risk_free_rate: number
  dividend_yield: number
  volatility: number
  expected_return: number
  portfolio_value: number
  hedge_ratio: number
  contract_multiplier: number
  trading_cost_bps: number
  paths: number
  seed: number
}

type Metrics = {
  mean_return: number
  volatility: number
  var_95_loss: number
  cvar_95_loss: number
  probability_of_loss: number
  worst_return: number
  best_return: number
}

type Result = {
  model: string
  option: {
    premium_per_share: number
    contracts_equivalent: number
    premium_total: number
    transaction_cost: number
    total_hedge_cost: number
    premium_pct_portfolio: number
  }
  comparison: {
    unhedged: Metrics
    hedged: Metrics
    cvar_improvement: number
    var_improvement: number
    mean_return_drag: number
  }
  stress_scenarios: Array<{
    underlying_shock: number
    unhedged_return: number
    hedged_return: number
  }>
  volatility_sensitivity: Array<{ volatility: number; put_premium_per_share: number }>
  hedge_ratio_sensitivity: Array<{
    target_hedge_ratio: number
    actual_hedge_ratio: number
    contracts: number
    total_hedge_cost: number
    cvar_95_loss: number
    mean_return: number
  }>
  holdout_comparison: { seed: number; unhedged: Metrics; hedged: Metrics }
  simulation: { paths: number; seed: number }
  disclaimer: string
}

const initial: Inputs = {
  spot: 100,
  strike: 90,
  maturity_years: 1,
  risk_free_rate: 0.03,
  dividend_yield: 0,
  volatility: 0.25,
  expected_return: 0.07,
  portfolio_value: 1_000_000,
  hedge_ratio: 0.5,
  contract_multiplier: 100,
  trading_cost_bps: 5,
  paths: 50_000,
  seed: 20270101,
}

const money = (value: number) => value.toLocaleString(undefined, { maximumFractionDigits: 2 })
const pct = (value: number) => `${(value * 100).toFixed(2)}%`

export function ProtectivePutWorkbench() {
  const [inputs, setInputs] = useState<Inputs>(initial)
  const [result, setResult] = useState<Result | null>(null)
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  function update<K extends keyof Inputs>(key: K, value: number) {
    setInputs((current) => ({ ...current, [key]: value }))
  }

  async function run() {
    setLoading(true)
    setError("")
    try {
      setResult(await api.post<Result>("/hedging/protective-put", inputs))
    } catch (cause) {
      setResult(null)
      setError(cause instanceof Error ? cause.message : String(cause))
    } finally {
      setLoading(false)
    }
  }

  const fields: Array<{ key: keyof Inputs; label: string; step?: number; min?: number; max?: number }> = [
    { key: "spot", label: "Underlying spot", step: 0.01, min: 0.01 },
    { key: "strike", label: "Put strike", step: 0.01, min: 0.01 },
    { key: "maturity_years", label: "Maturity (years)", step: 0.01, min: 0.01, max: 10 },
    { key: "risk_free_rate", label: "Risk-free rate", step: 0.001, min: -1, max: 1 },
    { key: "dividend_yield", label: "Dividend yield", step: 0.001, min: -1, max: 1 },
    { key: "volatility", label: "Volatility", step: 0.01, min: 0.001, max: 5 },
    { key: "expected_return", label: "Expected return", step: 0.01, min: -1, max: 5 },
    { key: "portfolio_value", label: "Portfolio value", step: 1000, min: 1 },
    { key: "hedge_ratio", label: "Hedge ratio", step: 0.05, min: 0, max: 1 },
    { key: "contract_multiplier", label: "Contract multiplier", step: 1, min: 1, max: 1000000 },
    { key: "trading_cost_bps", label: "Trading cost (bps)", step: 1, min: 0, max: 10000 },
    { key: "paths", label: "Simulation paths", step: 1000, min: 1000, max: 1000000 },
    { key: "seed", label: "Random seed", step: 1, min: 0 },
  ]

  return (
    <div className="flex h-full min-h-[32rem] min-w-0 flex-col gap-4 overflow-auto p-4">
      <header className="flex items-start justify-between gap-3">
        <div>
          <h2 className="flex items-center gap-2 text-base font-semibold"><ShieldCheck size={18} /> Protective Put Risk-Control Workbench</h2>
          <p className="mt-1 max-w-3xl text-xs text-muted-foreground">Compare an unhedged portfolio with a protective-put overlay using Black-Scholes-Merton pricing and seeded GBM terminal scenarios.</p>
        </div>
        <Activity className="shrink-0 text-muted-foreground" size={20} />
      </header>

      <section className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {fields.map(({ key, label, ...limits }) => (
          <label className="flex flex-col gap-1 text-xs text-muted-foreground" key={key}>
            {label}
            <input
              aria-label={label}
              className="h-9 rounded border border-border bg-background px-2 text-sm text-foreground"
              type="number"
              value={inputs[key]}
              step={limits.step}
              min={limits.min}
              max={limits.max}
              onChange={(event) => update(key, Number(event.target.value))}
            />
          </label>
        ))}
      </section>

      <div className="flex items-center gap-3">
        <button type="button" onClick={() => void run()} disabled={loading} className="inline-flex h-9 items-center gap-2 rounded bg-primary px-4 text-sm font-medium text-primary-foreground disabled:opacity-50">
          <Calculator size={15} /> {loading ? "Calculating..." : "Run hedge evaluation"}
        </button>
        <span className="text-xs text-muted-foreground">Deterministic run: same inputs and seed produce the same result.</span>
      </div>
      {error && <p role="alert" className="rounded border border-destructive/40 p-3 text-sm text-destructive">{error}</p>}

      {result && <>
        <section className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          <Metric label="Put premium / share" value={money(result.option.premium_per_share)} />
          <Metric label="Total hedge cost" value={money(result.option.total_hedge_cost)} />
          <Metric label="95% CVaR improvement" value={pct(result.comparison.cvar_improvement)} />
          <Metric label="Mean return drag" value={pct(result.comparison.mean_return_drag)} />
        </section>
        <section className="overflow-x-auto rounded border border-border">
          <h3 className="border-b border-border p-3 text-sm font-semibold">Portfolio outcome comparison</h3>
          <table className="w-full text-left text-xs">
            <thead className="bg-muted/50"><tr>{["Metric", "Unhedged", "Protective put"].map((name) => <th className="p-2" key={name}>{name}</th>)}</tr></thead>
            <tbody>
              {([
                ["Mean return", "mean_return", true],
                ["Simulated return volatility", "volatility", true],
                ["VaR (95%) loss", "var_95_loss", true],
                ["CVaR (95%) loss", "cvar_95_loss", true],
                ["Probability of loss", "probability_of_loss", true],
                ["Worst simulated return", "worst_return", true],
              ] as const).map(([label, key]) => <tr className="border-t border-border" key={key}>
                <td className="p-2">{label}</td>
                <td className="p-2 tabular-nums">{pct(result.comparison.unhedged[key])}</td>
                <td className="p-2 tabular-nums">{pct(result.comparison.hedged[key])}</td>
              </tr>)}
            </tbody>
          </table>
        </section>
        <section className="grid grid-cols-1 gap-3 lg:grid-cols-2">
          <div className="overflow-x-auto rounded border border-border">
            <h3 className="border-b border-border p-3 text-sm font-semibold">Deterministic stress scenarios</h3>
            <table className="w-full text-xs"><thead className="bg-muted/50"><tr><th className="p-2">Underlying move</th><th className="p-2">Unhedged</th><th className="p-2">Hedged</th></tr></thead><tbody>
              {result.stress_scenarios.map((row) => <tr className="border-t border-border" key={row.underlying_shock}><td className="p-2">{pct(row.underlying_shock)}</td><td className="p-2">{pct(row.unhedged_return)}</td><td className="p-2">{pct(row.hedged_return)}</td></tr>)}
            </tbody></table>
          </div>
          <div className="overflow-x-auto rounded border border-border">
            <h3 className="border-b border-border p-3 text-sm font-semibold">Volatility / premium sensitivity</h3>
            <table className="w-full text-xs"><thead className="bg-muted/50"><tr><th className="p-2">Volatility</th><th className="p-2">Put premium / share</th></tr></thead><tbody>
              {result.volatility_sensitivity.map((row) => <tr className="border-t border-border" key={row.volatility}><td className="p-2">{pct(row.volatility)}</td><td className="p-2">{money(row.put_premium_per_share)}</td></tr>)}
            </tbody></table>
          </div>
        </section>
        <section className="overflow-x-auto rounded border border-border">
          <h3 className="border-b border-border p-3 text-sm font-semibold">Hedge-ratio sensitivity</h3>
          <table className="w-full text-xs"><thead className="bg-muted/50"><tr><th className="p-2">Target ratio</th><th className="p-2">Actual ratio</th><th className="p-2">Contracts</th><th className="p-2">Hedge cost</th><th className="p-2">CVaR 95%</th></tr></thead><tbody>
            {result.hedge_ratio_sensitivity.map((row) => <tr className="border-t border-border" key={row.target_hedge_ratio}><td className="p-2">{pct(row.target_hedge_ratio)}</td><td className="p-2">{pct(row.actual_hedge_ratio)}</td><td className="p-2">{row.contracts}</td><td className="p-2">{money(row.total_hedge_cost)}</td><td className="p-2">{pct(row.cvar_95_loss)}</td></tr>)}
          </tbody></table>
        </section>
        <section className="rounded border border-border p-3">
          <h3 className="text-sm font-semibold">Independent-seed holdout check</h3>
          <p className="mt-1 text-xs text-muted-foreground">A second Monte Carlo sample uses seed {result.holdout_comparison.seed}; it is a simulation holdout, not historical out-of-sample market evidence.</p>
          <div className="mt-2 grid grid-cols-2 gap-3 text-xs"><div>Unhedged CVaR 95%: <strong>{pct(result.holdout_comparison.unhedged.cvar_95_loss)}</strong></div><div>Hedged CVaR 95%: <strong>{pct(result.holdout_comparison.hedged.cvar_95_loss)}</strong></div></div>
        </section>
        <p className="text-xs text-muted-foreground">{result.model}. {result.simulation.paths.toLocaleString()} paths; seed {result.simulation.seed}. {result.disclaimer}</p>
      </>}
    </div>
  )
}

function Metric({ label, value }: { label: string; value: string }) {
  return <div className="rounded border border-border bg-card p-3"><div className="text-xs text-muted-foreground">{label}</div><div className="mt-1 text-lg font-semibold tabular-nums">{value}</div></div>
}
