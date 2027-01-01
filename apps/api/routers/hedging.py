"""Protective-put risk-control research endpoint."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from alphalab.risk.protective_put import ProtectivePutInputs, evaluate_protective_put

router = APIRouter(prefix="/api/hedging", tags=["hedging"])


class ProtectivePutRequest(BaseModel):
    spot: float = Field(default=100.0, gt=0)
    strike: float = Field(default=90.0, gt=0)
    maturity_years: float = Field(default=1.0, gt=0, le=10)
    risk_free_rate: float = Field(default=0.03, ge=-1, le=1)
    dividend_yield: float = Field(default=0.0, ge=-1, le=1)
    volatility: float = Field(default=0.25, gt=0, le=5)
    expected_return: float = Field(default=0.07, ge=-1, le=5)
    portfolio_value: float = Field(default=1_000_000.0, gt=0)
    hedge_ratio: float = Field(default=0.5, ge=0, le=1)
    contract_multiplier: int = Field(default=100, ge=1, le=1_000_000)
    trading_cost_bps: float = Field(default=5.0, ge=0, le=10_000)
    paths: int = Field(default=50_000, ge=1_000, le=1_000_000)
    seed: int = Field(default=20270101, ge=0)


@router.post("/protective-put")
def protective_put(request: ProtectivePutRequest) -> dict:
    try:
        return evaluate_protective_put(ProtectivePutInputs(**request.model_dump()))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
