"""Dashboard performance tests (Member 5: dashboard performance).

The dashboard used to make five upload calls for one screen. These tests time
the analytics routes and the single dashboard call on the largest sample
dataset and fail if a page load gets slow, so a performance regression shows up
in the suite instead of during the demonstration.
Run: python -m pytest tests/test_dashboard_performance.py
"""
import io
import statistics
import time
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

ROOT = Path(__file__).resolve().parent.parent
LARGEST = "datasets/finance/financial_transactions.csv"

# Generous ceilings: a slow shared CI machine should still pass, but a real
# regression (an unindexed scan, a re-read per chart) trips them.
BUDGET_MS = {
    "profile": 1500,
    "statistics": 1500,
    "insights": 1500,
    "domain_kpis": 1500,
    "recommend": 2500,
    "filters": 1500,
    "chart": 2500,
    "overview": 4000,
}
ROUNDS = 3


@pytest.fixture(scope="module")
def upload() -> bytes:
    frame = pd.read_csv(ROOT / LARGEST)
    buffer = io.BytesIO()
    frame.to_csv(buffer, index=False)
    return buffer.getvalue()


@pytest.fixture(scope="module")
def client(admin_headers) -> TestClient:
    return TestClient(app, headers=admin_headers)


def timed(call):
    started = time.perf_counter()
    response = call()
    elapsed = (time.perf_counter() - started) * 1000
    assert response.status_code == 200, response.text[:300]
    return elapsed, response


def median_ms(client, path, upload, data=None, fields=None):
    files = {"file": ("data.csv", upload, "text/csv")}
    # One warm-up call so import and cache costs are not measured.
    client.post(path, files=files, data=fields or {})
    samples = []
    for _ in range(ROUNDS):
        elapsed, _ = timed(lambda: client.post(path, files=files, data=fields or {}))
        samples.append(elapsed)
    return statistics.median(samples)


@pytest.mark.parametrize(
    "name,path",
    [
        ("profile", "/api/analytics/profile"),
        ("statistics", "/api/analytics/statistics"),
        ("insights", "/api/analytics/insights"),
        ("domain_kpis", "/api/analytics/domain/kpis"),
        ("recommend", "/api/visualization/recommend"),
        ("filters", "/api/visualization/filters"),
    ],
)
def test_analytics_endpoints_stay_within_budget(client, upload, name, path):
    elapsed = median_ms(client, path, upload)
    assert elapsed < BUDGET_MS[name], f"{name} took {elapsed:.0f} ms (budget {BUDGET_MS[name]} ms)"


def test_chart_build_stays_within_budget(client, upload):
    elapsed = median_ms(
        client,
        "/api/visualization/chart",
        upload,
        fields={"chart": "bar", "x": "Category", "y": "Amount_INR"},
    )
    assert elapsed < BUDGET_MS["chart"], f"chart took {elapsed:.0f} ms"


def test_dashboard_overview_is_one_call_within_budget(client, upload):
    elapsed = median_ms(client, "/api/dashboard/overview", upload)
    assert elapsed < BUDGET_MS["overview"], f"overview took {elapsed:.0f} ms"


def test_dashboard_overview_is_cheaper_than_five_separate_calls(client, upload):
    files = {"file": ("data.csv", upload, "text/csv")}
    started = time.perf_counter()
    for path in (
        "/api/analytics/profile",
        "/api/analytics/domain/kpis",
        "/api/analytics/insights",
        "/api/visualization/recommend",
        "/api/visualization/filters",
    ):
        assert client.post(path, files=files).status_code == 200
    five_calls = (time.perf_counter() - started) * 1000

    started = time.perf_counter()
    response = client.post("/api/dashboard/overview", files=files)
    assert response.status_code == 200
    one_call = (time.perf_counter() - started) * 1000

    assert one_call <= five_calls * 1.1, f"one call {one_call:.0f} ms vs five {five_calls:.0f} ms"


def test_dashboard_payload_stays_small(client):
    payload = client.get("/api/dashboard/sample/finance").json()
    import json

    size_kb = len(json.dumps(payload)) / 1024
    assert size_kb < 120, f"dashboard payload is {size_kb:.0f} KB"
    assert payload["build_ms"] < BUDGET_MS["overview"]
