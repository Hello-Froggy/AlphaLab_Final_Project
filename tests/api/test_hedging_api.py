from fastapi.testclient import TestClient

from apps.api.main import app


def test_protective_put_endpoint_returns_reproducible_comparison():
    client = TestClient(app)
    payload = {"paths": 2_000, "seed": 17, "hedge_ratio": 0.75}
    first = client.post("/api/hedging/protective-put", json=payload)
    second = client.post("/api/hedging/protective-put", json=payload)
    assert first.status_code == 200, first.text
    assert first.json() == second.json()
    result = first.json()
    assert result["option"]["premium_total"] > 0
    assert len(result["stress_scenarios"]) == 7
    assert result["simulation"] == {"paths": 2_000, "seed": 17}


def test_protective_put_endpoint_rejects_invalid_hedge_ratio():
    response = TestClient(app).post(
        "/api/hedging/protective-put",
        json={"hedge_ratio": 1.5, "paths": 2_000},
    )
    assert response.status_code == 422
