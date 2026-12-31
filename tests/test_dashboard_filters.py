"""Dashboard filter and anomaly tests (Member 5: dashboard controls).

The React dashboard draws a filter control for each column the payload
describes, and shows an anomaly card, chart and table from the detector in
modules.ai.anomaly_detection. These tests check that a filter really moves the
numbers the page shows, that the anomaly view agrees with the detector, and
that bad input fails cleanly instead of breaking the page.
Run: python -m pytest tests/test_dashboard_filters.py
"""
import json
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from modules.ai.anomaly_detection import detect_anomalies
from modules.visualization.dashboard_filters import (
    apply_filters,
    available_filters,
    parse_filters,
)

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "retail": "datasets/retail/sample_sales.csv",
    "finance": "datasets/finance/financial_transactions.csv",
    "supply_chain": "datasets/supply_chain/supply_chain_shipments.csv",
    "inventory": "datasets/inventory/inventory_management.csv",
}
DATE_COLUMNS = {
    "finance": "Transaction_Date",
    "supply_chain": "Order_Date",
    "inventory": "Date",
}


@pytest.fixture(scope="module")
def client(admin_headers) -> TestClient:
    return TestClient(app, headers=admin_headers)


def frame_for(domain):
    return pd.read_csv(ROOT / FILES[domain])


def overview(client, domain, filters=None, **params):
    query = dict(params)
    if filters is not None:
        query["filters"] = json.dumps(filters)
    response = client.get(f"/api/dashboard/sample/{domain}", params=query)
    assert response.status_code == 200, response.text
    return response.json()


def anomalies(client, domain, filters=None, **params):
    query = dict(params)
    if filters is not None:
        query["filters"] = json.dumps(filters)
    response = client.get(f"/api/dashboard/sample/{domain}/anomalies", params=query)
    assert response.status_code == 200, response.text
    return response.json()


# --- the controls the page can draw -------------------------------------


@pytest.mark.parametrize("domain", sorted(FILES))
def test_every_dataset_offers_a_category_and_a_numeric_control(client, domain):
    filters = overview(client, domain)["filters"]
    assert filters
    kinds = {spec["type"] for spec in filters.values()}
    assert "select" in kinds, domain
    assert "range" in kinds, domain


@pytest.mark.parametrize("domain", sorted(DATE_COLUMNS))
def test_text_date_columns_become_date_controls(client, domain):
    column = DATE_COLUMNS[domain]
    spec = overview(client, domain)["filters"][column]
    assert spec["type"] == "date_range"
    frame = frame_for(domain)
    parsed = pd.to_datetime(frame[column])
    assert spec["min"] == parsed.min().date().isoformat()
    assert spec["max"] == parsed.max().date().isoformat()


def test_filter_detection_is_opt_in_for_other_callers():
    """The Streamlit pages and the AI agent keep the old, undated description."""
    frame = frame_for("finance")
    plain = available_filters(frame)
    dated = available_filters(frame, detect_dates=True)
    assert plain.get("Transaction_Date", {}).get("type") in {None, "select", "range"}
    assert dated["Transaction_Date"]["type"] == "date_range"


# --- a filter moves the numbers the page shows ---------------------------


def test_category_filter_narrows_rows_kpis_and_charts(client):
    frame = frame_for("retail")
    kept = "Electronics"
    expected = frame[frame["Category"] == kept]

    plain = overview(client, "retail")
    filtered = overview(client, "retail", {"Category": [kept]})

    assert filtered["summary"]["rows"] == len(expected)
    assert filtered["rows"] == {"total": len(frame), "shown": len(expected), "filtered": True}
    assert filtered["applied_filters"] == {"Category": [kept]}
    assert filtered["kpis"]["total_sales"] == pytest.approx(
        round(float(expected["Sales"].sum()), 2), abs=0.01
    )
    assert filtered["kpis"] != plain["kpis"]
    assert filtered["insights"] != plain["insights"]

    for chart in filtered["charts"]:
        if chart["chart"] in {"bar", "pie"} and not chart["y"]:
            counts = expected[chart["x"]].value_counts()
            for point in chart["data"]:
                assert point["value"] == int(counts[point["name"]])


def test_numeric_range_filter_narrows_rows(client):
    frame = frame_for("retail")
    floor = 10000.0
    expected = frame[frame["Sales"] >= floor]
    payload = overview(client, "retail", {"Sales": {"min": floor}})
    assert payload["summary"]["rows"] == len(expected)
    assert payload["rows"]["filtered"] is True


def test_numeric_range_accepts_text_bounds(client):
    """A hand-written query may carry the bound as a string; it still compares."""
    payload = overview(client, "retail", {"Sales": {"min": "10000"}})
    assert payload["summary"]["rows"] == int((frame_for("retail")["Sales"] >= 10000).sum())


def test_date_range_filter_narrows_rows(client):
    frame = frame_for("finance")
    dates = pd.to_datetime(frame["Transaction_Date"])
    start = dates.min().date().isoformat()
    middle = dates.sort_values().iloc[len(dates) // 2].date().isoformat()
    expected = frame[(dates >= start) & (dates <= middle)]

    payload = overview(client, "finance", {"Transaction_Date": {"min": start, "max": middle}})
    assert payload["summary"]["rows"] == len(expected)
    assert payload["applied_filters"]["Transaction_Date"] == {"min": start, "max": middle}
    assert payload["kpis"]["total_transactions"] == len(expected)
    assert payload["kpis"]["total_amount"] == pytest.approx(
        round(float(expected["Amount_INR"].sum()), 2), abs=0.01
    )


def test_filter_options_keep_the_whole_dataset(client):
    """A dropdown keeps every option, so a filter can be changed, not just narrowed."""
    full = overview(client, "retail")["filters"]
    filtered = overview(client, "retail", {"Category": ["Electronics"]})["filters"]
    assert filtered == full
    assert set(full["Category"]["options"]) == {"Electronics", "Furniture"}


def test_blank_and_unknown_filters_change_nothing(client):
    plain = overview(client, "retail")
    for filters in (
        {"Category": ""},
        {"Sales": {"min": "", "max": ""}},
        {"Category": []},
        {"NotAColumn": ["x"]},
    ):
        payload = overview(client, "retail", filters)
        assert payload["summary"]["rows"] == plain["summary"]["rows"], filters
        assert payload["applied_filters"] == {}, filters
        assert payload["rows"]["filtered"] is False, filters


def test_a_filter_can_leave_no_rows(client):
    payload = overview(client, "retail", {"Category": ["No such category"]})
    assert payload["summary"]["rows"] == 0
    assert payload["charts"] == []
    assert payload["domain_error"]


def test_bad_filter_input_is_a_400(client):
    bad_json = client.get("/api/dashboard/sample/retail", params={"filters": "not json"})
    assert bad_json.status_code == 400
    bad_date = client.get(
        "/api/dashboard/sample/finance",
        params={"filters": json.dumps({"Transaction_Date": {"min": "yesterday"}})},
    )
    assert bad_date.status_code == 400
    bad_number = client.get(
        "/api/dashboard/sample/retail",
        params={"filters": json.dumps({"Sales": {"min": "lots"}})},
    )
    assert bad_number.status_code == 400


def test_upload_overview_accepts_filters(client):
    frame = frame_for("retail")
    kept = "Furniture"
    response = client.post(
        "/api/dashboard/overview",
        files={"file": ("sales.csv", frame.to_csv(index=False).encode(), "text/csv")},
        data={"filters": json.dumps({"Category": [kept]})},
    )
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["summary"]["rows"] == int((frame["Category"] == kept).sum())
    assert payload["rows"]["filtered"] is True


# --- the anomaly surface -------------------------------------------------


@pytest.mark.parametrize("domain", sorted(FILES))
def test_anomaly_card_matches_the_detector(client, domain):
    frame = frame_for(domain)
    expected = detect_anomalies(frame)
    payload = anomalies(client, domain)

    assert payload["available"] is True, payload
    assert payload["flagged_count"] == expected["flagged_count"]
    assert payload["flagged_pct"] == expected["flagged_pct"]
    assert payload["method_label"] == "Isolation Forest"
    assert payload["rows"] == {"total": len(frame), "shown": len(frame), "filtered": False}

    flagged_rows = {record["row"] for record in expected["records"]}
    assert payload["records"]
    for record in payload["records"]:
        assert 1 <= record["row"] <= len(frame)
        assert record["reasons"]
        assert record["values"]
        # The payload numbers rows for a human, the detector counts from zero.
        assert record["row"] - 1 in flagged_rows
    assert len(payload["chart"]["data"]) == len(payload["records"])


def test_anomaly_table_columns_come_from_the_dataset(client):
    frame = frame_for("finance")
    payload = anomalies(client, "finance")
    columns = payload["display_columns"]
    assert columns
    assert set(columns) <= set(frame.columns)
    for record in payload["records"]:
        assert set(record["values"]) == set(columns)
    json.dumps(payload)  # JSON-safe for the page


def test_anomaly_method_switches_to_lof(client):
    frame = frame_for("finance")
    payload = anomalies(client, "finance", method="lof")
    expected = detect_anomalies(frame, method="lof")
    assert payload["method"] == "lof"
    assert payload["method_label"] == "Local Outlier Factor"
    assert payload["flagged_count"] == expected["flagged_count"]


def test_anomalies_follow_the_active_filters(client):
    frame = frame_for("retail")
    kept = "Electronics"
    active = frame[frame["Category"] == kept]
    payload = anomalies(client, "retail", {"Category": [kept]})
    expected = detect_anomalies(active)
    assert payload["rows"] == {"total": len(frame), "shown": len(active), "filtered": True}
    assert payload["flagged_count"] == expected["flagged_count"]


def test_anomaly_endpoints_reject_a_bad_method(client):
    assert client.get("/api/dashboard/sample/retail/anomalies", params={"method": "magic"}).status_code == 400
    frame = frame_for("retail")
    response = client.post(
        "/api/dashboard/anomalies",
        files={"file": ("sales.csv", frame.to_csv(index=False).encode(), "text/csv")},
        data={"method": "magic"},
    )
    assert response.status_code == 400


def test_anomaly_scan_is_optional_in_the_overview_payload(client):
    assert overview(client, "finance")["anomalies"] is None
    payload = overview(client, "finance", anomalies="true")
    assert payload["anomalies"]["available"] is True
    assert payload["anomalies"]["flagged_count"] >= 0


def test_upload_anomaly_scan(client):
    frame = frame_for("retail")
    response = client.post(
        "/api/dashboard/anomalies",
        files={"file": ("sales.csv", frame.to_csv(index=False).encode(), "text/csv")},
        data={"method": "isolation_forest"},
    )
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["flagged_count"] == detect_anomalies(frame)["flagged_count"]


# --- unit level ----------------------------------------------------------


def test_parse_filters_drops_blank_controls():
    assert parse_filters(None) == {}
    assert parse_filters("") == {}
    assert parse_filters('{"Category": ""}') == {}
    assert parse_filters('{"Sales": {"min": "", "max": null}}') == {}
    assert parse_filters('{"Category": ["Electronics"]}') == {"Category": ["Electronics"]}
    with pytest.raises(ValueError):
        parse_filters("[1, 2]")


def test_apply_filters_keeps_the_old_defaults():
    frame = frame_for("finance")
    # Without parse_dates a text date column is compared as text, as before.
    assert len(apply_filters(frame, {"Transaction_Date": {"min": "2025-01-01"}})) == int(
        (frame["Transaction_Date"] >= "2025-01-01").sum()
    )
    with pytest.raises(ValueError):
        apply_filters(frame, {"Transaction_Date": {"min": "not a date"}}, parse_dates=True)
