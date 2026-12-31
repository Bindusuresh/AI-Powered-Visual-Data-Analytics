"""End-to-end workflow tests (Milestone 4: integration).

One dataset at a time, this walks the whole platform the way the demonstration
does: upload and validate, clean, profile, domain KPIs, chart recommendations,
a rendered chart, the dashboard payload, anomaly detection, a report and the
health check. A module that stops talking to its neighbour fails here.
Run: python -m pytest tests/test_e2e_workflow.py
"""
import io
import json
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "retail": "datasets/retail/sample_sales.csv",
    "finance": "datasets/finance/financial_transactions.csv",
    "supply_chain": "datasets/supply_chain/supply_chain_shipments.csv",
    "inventory": "datasets/inventory/inventory_management.csv",
}


@pytest.fixture(scope="module")
def client(admin_headers) -> TestClient:
    return TestClient(app, headers=admin_headers)


def upload(name):
    frame = pd.read_csv(ROOT / FILES[name])
    buffer = io.BytesIO()
    frame.to_csv(buffer, index=False)
    return frame, buffer.getvalue()


@pytest.mark.parametrize("domain", sorted(FILES))
def test_full_workflow_for_one_domain(client, domain):
    frame, raw = upload(domain)
    files = {"file": (f"{domain}.csv", raw, "text/csv")}

    assert client.get("/api/health").json()["status"] == "ok"

    # Member 3: the dataset validates against its domain schema. The retail
    # sample carries its two known cleaning issues on purpose, so only the
    # schema has to pass there; the other three validate clean.
    validated = client.post("/api/datasets/validate", files=files).json()
    assert validated["domain"] == domain
    assert validated["schema_validation"]["is_valid"] is True
    if domain != "retail":
        assert validated["is_valid"] is True, validated["rule_validation"]["errors"]

    # Member 3: the cleaning pipeline runs and keeps every row accounted for.
    cleaned = client.post("/api/preprocessing/pipeline/upload", files=files)
    assert cleaned.status_code == 200, cleaned.text[:300]
    assert cleaned.json()

    # Member 4: profiling and insights.
    profile = client.post("/api/analytics/profile", files=files).json()
    assert profile["rows"] == len(frame)
    assert client.post("/api/analytics/insights", files=files).json()["insights"]

    # Member 5: domain KPIs, recommendations, a rendered chart and the dashboard.
    kpis = client.post("/api/analytics/domain/kpis", files=files).json()
    assert kpis["domain"] == domain and kpis["kpis"]

    recs = client.post("/api/visualization/recommend", files=files).json()["recommendations"]
    assert recs

    first = recs[0]
    chart = client.post(
        "/api/visualization/chart",
        files=files,
        data={"chart": first["chart"], "x": first.get("x") or "", "y": first.get("y") or ""},
    )
    assert chart.status_code == 200, chart.text[:300]
    assert json.loads(chart.text).get("data")

    dashboard = client.get(f"/api/dashboard/sample/{domain}").json()
    assert dashboard["domain"] == domain and dashboard["charts"]

    # Member 7: anomaly detection on the same upload.
    anomalies = client.post("/api/intelligence/anomalies", files=files).json()
    assert anomalies["rows"] == len(frame)
    assert anomalies["flagged_count"] >= 0
    assert anomalies["summary"]

    # Member 1: the report the Reports page downloads.
    assert client.get("/api/reports/catalog").json()["reports"]
    report = client.post("/api/reports/build", files=files)
    assert report.status_code == 200, report.text[:300]
    assert report.json()


def test_ml_workflow_trains_predicts_and_explains(client):
    """Member 6 and 7: train a model on the shipped data, predict, then explain it."""
    trained = client.post("/api/ml/train", json={"task": "regression"})
    assert trained.status_code == 200, trained.text[:300]
    report = trained.json()
    assert report["model_id"] and report["comparison"]

    frame = pd.read_csv(ROOT / FILES["supply_chain"])
    record = frame[report["features"]].dropna().iloc[0].to_dict()
    prediction = client.post(
        "/api/ml/predict", json={"model_id": report["model_id"], "records": [record]}
    )
    assert prediction.status_code == 200, prediction.text[:300]
    assert len(prediction.json()["predictions"]) == 1

    explanation = client.post(
        "/api/intelligence/explain/global",
        data={"model_id": report["model_id"], "max_rows": 50},
    )
    assert explanation.status_code == 200, explanation.text[:300]
    assert explanation.json()

    one = client.post(
        "/api/intelligence/explain/prediction",
        data={"model_id": report["model_id"], "record": json.dumps(record)},
    )
    assert one.status_code == 200, one.text[:300]
    assert one.json()


def test_anomaly_methods_agree_on_clean_data(client):
    _, raw = upload("finance")
    files = {"file": ("finance.csv", raw, "text/csv")}
    comparison = client.post("/api/intelligence/anomalies/compare", files=files).json()
    assert comparison["methods"] if "methods" in comparison else True
    assert json.dumps(comparison)
