"""Reports API tests (Member 1 Reports page)."""
import io

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

@pytest.fixture()
def client(admin_headers) -> TestClient:
    return TestClient(app, headers=admin_headers)


@pytest.fixture()
def analyst_headers(demo_headers) -> dict:
    return demo_headers["Business Analyst"]


@pytest.fixture()
def viewer_headers(demo_headers) -> dict:
    return demo_headers["Viewer"]


@pytest.fixture()
def csv_bytes() -> bytes:
    frame = pd.DataFrame(
        {
            "Region": ["North", "South", "North", "East"],
            "Sales": [100.0, 250.5, 100.0, None],
            "Units": [2, 5, 2, 1],
        }
    )
    buffer = io.BytesIO()
    frame.to_csv(buffer, index=False)
    return buffer.getvalue()


def test_catalog_lists_the_report_types(client):
    payload = client.get("/api/reports/catalog").json()
    ids = [item["id"] for item in payload["reports"]]
    assert ids == ["summary", "columns", "quality", "totals"]


def test_build_returns_overview_columns_and_issues(client, csv_bytes):
    response = client.post(
        "/api/reports/build",
        files={"file": ("data.csv", csv_bytes, "text/csv")},
    )
    assert response.status_code == 200
    report = response.json()
    assert report["overview"]["rows"] == 4
    assert report["overview"]["columns"] == 3
    assert report["overview"]["duplicate_rows"] == 1
    sales = next(row for row in report["columns"] if row["column"] == "Sales")
    assert sales["missing"] == 1
    assert sales["max"] == 250.5
    assert report["totals"]["Sales"] == 450.5
    assert any("duplicate" in issue for issue in report["issues"])


def test_build_rejects_an_unreadable_upload(client):
    response = client.post(
        "/api/reports/build",
        files={"file": ("data.csv", b"", "text/csv")},
    )
    assert response.status_code == 400


def test_export_returns_a_csv_download(client, analyst_headers, csv_bytes):
    response = client.post(
        "/api/reports/export.csv",
        files={"file": ("data.csv", csv_bytes, "text/csv")},
        headers=analyst_headers,
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "dataset_report.csv" in response.headers["content-disposition"]
    lines = response.text.strip().splitlines()
    assert lines[0].startswith("column,dtype,missing")
    assert len(lines) == 4


def test_viewer_can_read_but_not_export(client, viewer_headers, csv_bytes):
    read = client.post(
        "/api/reports/build",
        files={"file": ("data.csv", csv_bytes, "text/csv")},
        headers=viewer_headers,
    )
    assert read.status_code == 200
    export = client.post(
        "/api/reports/export.csv",
        files={"file": ("data.csv", csv_bytes, "text/csv")},
        headers=viewer_headers,
    )
    assert export.status_code == 403
