# Architecture Note

```mermaid
flowchart TD
    A[React ProtectivePutWorkbench] -->|POST inputs| B[FastAPI /api/hedging/protective-put]
    B --> C[Pydantic request validation]
    C --> D[alphalab.risk.protective_put]
    D --> E[BSM European put pricing]
    D --> F[Seeded GBM terminal price paths]
    E --> G[Premium and contract sizing]
    F --> H[Hedged and unhedged returns]
    G --> H
    H --> I[VaR / CVaR / stress / sensitivities]
    I -->|JSON| A
    D --> J[CLI JSON reproducibility script]
```

## Main files

- `alphalab/risk/protective_put.py`: deterministic pricing, sizing, seeded simulation and metrics.
- `apps/api/routers/hedging.py`: request schema, validation and HTTP endpoint.
- `apps/api/main.py`: registers the router.
- `apps/desktop/src/widgets/risk/ProtectivePutWorkbench.tsx`: interactive workbench.
- `apps/desktop/src/widgets/registry/catalog.ts`: registers and activates the widget.
- `apps/desktop/src/widgets/registry/components.tsx`: maps the widget ID to the React component.
- `scripts/run_protective_put_demo.py`: reproducible JSON output.
- `tests/risk/test_protective_put.py`: numerical and model tests.
- `tests/api/test_hedging_api.py`: API contract tests.
