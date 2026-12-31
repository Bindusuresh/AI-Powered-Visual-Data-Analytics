"""Dashboard payload tests (Member 5: visualization, KPIs and dashboard evaluation).

The dashboard is built from one /api/dashboard/overview call. These tests check
that the payload it returns is complete and correct for all four business
domains, and that every chart it hands the React page can actually be drawn.
Run: python -m pytest tests/test_dashboard.py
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
DRAWABLE = {"bar", "line", "pie", "histogram"}


@pytest.fixture()
def client(admin_headers) -> TestClient:
    return TestClient(app, headers=admin_headers)


@pytest.fixture(scope="module", params=sorted(FILES))
def overview(request, admin_headers):
    domain = request.param
    return domain, client_for_overview(domain, admin_headers)


def client_for_overview(domain, headers):
    with TestClient(app, headers=headers) as api:
        return api.get(f"/api/dashboard/sample/{domain}").json()


def test_sample_endpoint_lists_the_four_domains(client):
    payload = client.get("/api/dashboard/datasets").json()
    assert {d["domain"] for d in payload["datasets"]} == set(FILES)


def test_overview_detects_the_domain_and_its_kpis(overview):
    domain, payload = overview
    assert payload["domain"] == domain
    assert payload["domain_error"] is None
    assert payload["kpis"], domain
    assert payload["insights"], domain
    assert payload["general_insights"]


def test_overview_summary_matches_the_dataset(overview):
    domain, payload = overview
    frame = pd.read_csv(ROOT / FILES[domain])
    summary = payload["summary"]
    assert summary["rows"] == len(frame)
    assert summary["columns"] == len(frame.columns)
    assert summary["duplicate_rows"] == int(frame.duplicated().sum())
    expected_missing = round(
        int(frame.isna().sum().sum()) / max(len(frame) * len(frame.columns), 1) * 100, 2
    )
    assert summary["missing_pct"] == pytest.approx(expected_missing, abs=0.01)


def test_overview_charts_are_drawable(overview):
    domain, payload = overview
    assert payload["charts"], domain
    for chart in payload["charts"]:
        assert chart["chart"] in DRAWABLE
        assert chart["title"]
        assert chart["data"], chart
        # Category charts stay readable; a time series may carry more points.
        assert len(chart["data"]) <= (60 if chart["chart"] == "line" else 12)
        for point in chart["data"]:
            assert isinstance(point["name"], str) and point["name"]
            assert isinstance(point["value"], (int, float))
            assert point["value"] == point["value"]  # not NaN


def test_overview_chart_numbers_match_pandas(overview):
    domain, payload = overview
    frame = pd.read_csv(ROOT / FILES[domain])

    for chart in payload["charts"]:
        if chart["chart"] == "bar" and chart["y"]:
            grouped = frame.groupby(chart["x"])[chart["y"]].mean().sort_values(ascending=False)
            for point in chart["data"]:
                assert point["value"] == pytest.approx(round(float(grouped[point["name"]]), 2), abs=0.01)
        if chart["chart"] in {"bar", "pie"} and not chart["y"]:
            counts = frame[chart["x"]].value_counts()
            for point in chart["data"]:
                assert point["value"] == int(counts[point["name"]])


def test_overview_filters_cover_the_columns(overview):
    domain, payload = overview
    frame = pd.read_csv(ROOT / FILES[domain])
    filters = payload["filters"]
    assert filters
    assert set(filters) <= {str(c) for c in frame.columns}
    for spec in filters.values():
        assert spec["type"] in {"select", "range", "date_range"}


def test_overview_payload_is_json_safe(overview):
    _, payload = overview
    assert len(json.dumps(payload)) > 100


def test_overview_accepts_an_upload(client):
    frame = pd.read_csv(ROOT / FILES["retail"])
    buffer = io.BytesIO()
    frame.to_csv(buffer, index=False)
    response = client.post(
        "/api/dashboard/overview",
        files={"file": ("sales.csv", buffer.getvalue(), "text/csv")},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["domain"] == "retail"
    assert payload["summary"]["rows"] == len(frame)


def test_unknown_sample_dataset_is_404(client):
    assert client.get("/api/dashboard/sample/nope").status_code == 404


def test_overview_reports_a_dataset_without_a_domain(client):
    buffer = io.BytesIO()
    pd.DataFrame({"alpha": [1, 2, 3, 4], "beta": ["a", "b", "c", "d"]}).to_csv(buffer, index=False)
    payload = client.post(
        "/api/dashboard/overview",
        files={"file": ("plain.csv", buffer.getvalue(), "text/csv")},
    ).json()
    assert payload["domain"] is None
    assert payload["kpis"] == {}
    assert payload["charts"]
