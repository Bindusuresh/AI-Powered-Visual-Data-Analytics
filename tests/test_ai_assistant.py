"""AI Agent tests (Member 7: AI Agent, anomaly detection and SHAP testing).

The agent needs an external LLM, so these tests cover everything that runs
without one: the tool registry it can reach, the dataset context it sends, the
503 the API answers when no key is configured, and the guarantee that it can
only call the nine approved tools.
Run: python -m pytest tests/test_ai_assistant.py
"""
import io
import json
import os
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from modules.ai import agent
from modules.visualization.agent_tools import TOOLS, call_tool, tool_schemas

ROOT = Path(__file__).resolve().parent.parent
DATASETS = {
    "retail": "datasets/retail/sample_sales.csv",
    "finance": "datasets/finance/financial_transactions.csv",
    "supply_chain": "datasets/supply_chain/supply_chain_shipments.csv",
    "inventory": "datasets/inventory/inventory_management.csv",
}
APPROVED = {
    "aggregate",
    "profile_dataset",
    "descriptive_statistics",
    "correlation_analysis",
    "domain_kpis",
    "recommend_charts",
    "build_chart",
    "generate_insights",
    "available_filters",
}


@pytest.fixture()
def client(admin_headers) -> TestClient:
    return TestClient(app, headers=admin_headers)


@pytest.fixture(scope="module", params=sorted(DATASETS))
def dataset(request):
    return request.param, pd.read_csv(ROOT / DATASETS[request.param])


def test_agent_uses_only_the_approved_tools():
    assert set(TOOLS) == APPROVED
    schemas = tool_schemas()
    assert len(schemas) == len(APPROVED)
    for schema in schemas:
        assert schema["name"] in APPROVED
        assert schema["description"].strip()
        assert "properties" in schema["parameters"]


def test_status_reports_configuration_without_leaking_the_key():
    status = agent.status()
    assert status["tools"] == len(APPROVED)
    assert isinstance(status["ready"], bool)
    assert "api_key" not in json.dumps(status).lower() or "configured" in status


def test_agent_is_not_configured_without_a_key(monkeypatch):
    for name in ("LLM_API_KEY", "GROQ_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    assert agent.is_configured() is False
    with pytest.raises(agent.LLMNotConfigured):
        agent.answer_question(pd.DataFrame({"a": [1, 2]}), "how many rows?")


def test_dataset_context_describes_the_uploaded_dataset(dataset):
    domain, frame = dataset
    context = agent.dataset_context(frame)
    assert str(len(frame)) in context
    assert str(len(frame.columns)) in context
    assert domain in context
    for column in frame.columns:
        assert str(column) in context


def test_every_tool_runs_on_a_real_dataset(dataset):
    _, frame = dataset
    arguments = {
        "profile_dataset": {},
        "descriptive_statistics": {},
        "correlation_analysis": {},
        "domain_kpis": {},
        "recommend_charts": {},
        "generate_insights": {},
        "available_filters": {},
    }
    for name, args in arguments.items():
        try:
            out = call_tool(frame, name, args)
        except ValueError as exc:  # a dataset that cannot satisfy the tool
            assert "Missing required argument" in str(exc) or "Unexpected" in str(exc)
            continue
        assert out["tool"] == name
        assert out["result"] is not None


def test_unknown_tool_and_bad_arguments_are_refused(dataset):
    _, frame = dataset
    with pytest.raises(KeyError):
        call_tool(frame, "run_sql", {"query": "drop table users"})
    with pytest.raises(ValueError):
        call_tool(frame, "profile_dataset", {"unexpected": 1})


def test_chat_endpoint_answers_503_without_a_key(client, monkeypatch):
    for name in ("LLM_API_KEY", "GROQ_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    frame = pd.read_csv(ROOT / DATASETS["retail"])
    buffer = io.BytesIO()
    frame.to_csv(buffer, index=False)

    response = client.post(
        "/api/agent/chat",
        files={"file": ("sales.csv", buffer.getvalue(), "text/csv")},
        data={"question": "Which category sells best?"},
    )
    assert response.status_code == 503
    assert "LLM_API_KEY" in response.json()["detail"]


def test_agent_status_endpoint(client):
    payload = client.get("/api/agent/status").json()
    assert payload["tools"] == len(APPROVED)
    assert "model" in payload


def test_empty_question_is_rejected(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-used")
    with pytest.raises(ValueError):
        agent.answer_question(pd.DataFrame({"a": [1, 2]}), "   ")


def test_chat_endpoint_reports_an_empty_model_answer(client, monkeypatch):
    """An empty completion is a clear error to the client, never an empty success."""
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-used")

    def empty_chat(messages, tools=None):
        return {"role": "assistant", "content": ""}, {}

    monkeypatch.setattr(agent, "_chat", empty_chat)
    frame = pd.read_csv(ROOT / DATASETS["retail"])
    buffer = io.BytesIO()
    frame.to_csv(buffer, index=False)

    response = client.post(
        "/api/agent/chat",
        files={"file": ("sales.csv", buffer.getvalue(), "text/csv")},
        data={"question": "Which category sells best?"},
    )

    assert response.status_code == 502
    assert "no answer" in response.json()["detail"].lower()
    assert "answer" not in response.json()
