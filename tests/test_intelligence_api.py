"""API tests for the Member 6 routes and the router wiring on main."""
import io

import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.app.api import agent_tools, ai_assistant, intelligence


@pytest.fixture()
def client() -> TestClient:
    app = FastAPI()
    app.include_router(ai_assistant.router)
    app.include_router(agent_tools.router)
    app.include_router(intelligence.router)
    return TestClient(app)


@pytest.fixture()
def csv_bytes() -> bytes:
    rng = pd.DataFrame(
        {
            "amount": [100.0, 102.0, 98.0, 101.0, 99.0, 900.0, 100.5, 99.5, 101.5, 98.5, 100.2, 99.8],
            "quantity": [5, 6, 5, 5, 4, 5, 6, 5, 5, 4, 5, 6],
        }
    )
    buffer = io.BytesIO()
    rng.to_csv(buffer, index=False)
    return buffer.getvalue()


def upload(csv_bytes: bytes):
    return {"file": ("data.csv", csv_bytes, "text/csv")}


def test_status_endpoints(client):
    agent_status = client.get("/api/agent/status").json()
    assert "configured" in agent_status
    assert agent_status["tools"] == 9
    intelligence_status = client.get("/api/intelligence/status").json()
    assert "isolation_forest" in intelligence_status["anomaly_methods"]
    assert isinstance(intelligence_status["shap_available"], bool)


def test_chat_without_key_is_503(client, csv_bytes, monkeypatch):
    for env in ("GROQ_API_KEY", "LLM_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(env, raising=False)
    response = client.post(
        "/api/agent/chat",
        files=upload(csv_bytes),
        data={"question": "Which row is unusual?"},
    )
    assert response.status_code == 503
    assert "LLM_API_KEY" in response.json()["detail"]


def test_anomalies_endpoint(client, csv_bytes):
    response = client.post(
        "/api/intelligence/anomalies",
        files=upload(csv_bytes),
        data={"method": "isolation_forest", "contamination": "0.1"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["flagged_count"] >= 1
    assert body["records"][0]["reasons"]


def test_anomalies_rejects_bad_method(client, csv_bytes):
    response = client.post(
        "/api/intelligence/anomalies",
        files=upload(csv_bytes),
        data={"method": "nope"},
    )
    assert response.status_code == 400


def test_compare_and_evaluate_endpoints(client, csv_bytes):
    compared = client.post("/api/intelligence/anomalies/compare", files=upload(csv_bytes))
    assert compared.status_code == 200
    assert "isolation_forest" in compared.json()["methods"]
    evaluated = client.post("/api/intelligence/anomalies/evaluate", files=upload(csv_bytes))
    assert evaluated.status_code == 200
    assert "lof" in evaluated.json()["methods"]


def test_explain_unknown_model_is_404(client):
    response = client.post(
        "/api/intelligence/explain/global",
        data={"model_id": "0" * 32},
    )
    assert response.status_code == 404


def test_main_registers_every_router():
    from backend.app.main import app

    paths = set(app.openapi()["paths"])
    for expected in (
        "/api/health",
        "/api/agent/tools",
        "/api/agent/tools/call",
        "/api/agent/chat",
        "/api/agent/status",
        "/api/intelligence/anomalies",
        "/api/intelligence/explain/global",
        "/api/ml/train",
        "/api/visualization/recommend",
        "/api/analytics/domain/kpis",
    ):
        assert expected in paths, f"{expected} is not registered"


def test_aggregate_tool_endpoint(client, csv_bytes):
    """A business question needs a real total, not just a description of the data."""
    response = client.post(
        "/api/agent/tools/call",
        files=upload(csv_bytes),
        data={"tool": "aggregate", "arguments": '{"metric": "sum", "column": "amount"}'},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["tool"] == "aggregate"
    assert body["result"]["value"] == pytest.approx(2000.0)
    assert body["result"]["matched_rows"] == 12
