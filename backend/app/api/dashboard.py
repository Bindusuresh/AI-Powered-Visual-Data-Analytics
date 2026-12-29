"""Dashboard overview endpoint (Member 5: visualization, KPIs and dashboard).

The KPI dashboard needs the profile, the domain KPIs, the insights, the chart
recommendations, the filter controls and the anomaly scan for one dataset.
Fetching them one route at a time cost the page five round trips, so this
endpoint builds the whole dashboard payload in a single request, with the
chart-ready series the React dashboard draws. The Plotly figures stay available
on /api/visualization/chart for the Streamlit pages.

Filters arrive as a JSON object in the ``filters`` parameter, in the same shape
``modules.visualization.dashboard_filters.apply_filters`` takes::

    {"Category": ["Electronics"], "Sales": {"min": 100, "max": 900}}

Every number in the payload - the summary, the KPIs, the insights and the chart
series - is computed on the filtered rows, so a control in the React page moves
the whole dashboard. The anomaly block runs the existing Isolation Forest or
Local Outlier Factor detector on those same rows.
"""
import time
from typing import Optional

import numpy as np
import pandas as pd
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile

from backend.app.services.dataset_io import read_table
from modules.ai.anomaly_detection import METHODS, detect_anomalies
from modules.analytics.business_insights import generate_insights
from modules.analytics.data_profiling import profile_dataframe
from modules.analytics.domain_analytics import DOMAINS, detect_domain, domain_analytics
from modules.dataset_management.dataset_registry import DatasetRegistry
from modules.visualization.chart_recommender import recommend_charts
from modules.visualization.dashboard_filters import (
    apply_filters,
    available_filters,
    parse_filters,
)

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

MAX_CHARTS = 4
MAX_CATEGORIES = 12
MAX_LINE_POINTS = 60
HISTOGRAM_BINS = 10
ANOMALY_RECORDS = 8
DEFAULT_CONTAMINATION = 0.05
DEFAULT_ANOMALY_METHOD = "isolation_forest"

_registry = DatasetRegistry()


def _round(value):
    return None if value is None or pd.isna(value) else round(float(value), 2)


def _points(names, values):
    """Chart-ready name/value pairs, largest first, capped for a readable chart."""
    pairs = [(str(n), _round(v)) for n, v in zip(names, values) if v is not None]
    pairs = [p for p in pairs if p[1] is not None]
    pairs.sort(key=lambda p: p[1], reverse=True)
    return [{"name": n, "value": v} for n, v in pairs[:MAX_CATEGORIES]]


def chart_series(df: pd.DataFrame, rec: dict) -> Optional[dict]:
    """The data a recommendation needs, in the shape the dashboard draws.

    Returns None for chart types that need a full plotting library (box,
    scatter, heatmap), which the dashboard leaves to the Plotly route.
    """
    chart, x, y = rec["chart"], rec.get("x"), rec.get("y")
    if chart not in {"bar", "line", "pie", "histogram"}:
        return None
    if chart in {"bar", "pie"} and x is not None:
        if y:
            grouped = df.groupby(x, as_index=False)[y].mean(numeric_only=True)
            points = _points(grouped[x], grouped[y])
            title = f"Average {y} by {x}"
        else:
            counts = df[x].value_counts(dropna=True)
            points = _points(counts.index, counts.values)
            title = f"Records by {x}"
    elif chart == "line" and x is not None and y is not None:
        frame = df[[x, y]].dropna().sort_values(x)
        if len(frame) > MAX_LINE_POINTS:
            frame = frame.iloc[np.linspace(0, len(frame) - 1, MAX_LINE_POINTS).astype(int)]
        points = [{"name": str(a), "value": _round(b)} for a, b in zip(frame[x], frame[y])]
        title = f"{y} over {x}"
    elif chart == "histogram" and x is not None:
        values = pd.to_numeric(df[x], errors="coerce").dropna()
        if values.empty:
            return None
        counts, edges = np.histogram(values, bins=HISTOGRAM_BINS)
        points = [
            {"name": f"{edges[i]:.4g}–{edges[i + 1]:.4g}", "value": int(counts[i])}
            for i in range(len(counts))
        ]
        title = f"Distribution of {x}"
    else:
        return None

    if not points:
        return None
    return {"chart": chart, "x": x, "y": y, "title": title, "reason": rec.get("reason", ""), "data": points}


def _cell(value):
    """A dataframe cell as JSON-safe data, so the anomaly table can render it."""
    if value is None:
        return None
    if isinstance(value, (pd.Timestamp, np.datetime64)):
        return pd.Timestamp(value).isoformat()
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return None if not np.isfinite(value) else round(float(value), 4)
    if pd.isna(value):
        return None
    return str(value)


def _display_columns(frame: pd.DataFrame, numeric_columns) -> list:
    """The columns the anomaly table shows: one identifier plus the analysed numbers."""
    text = [str(c) for c in frame.columns if not pd.api.types.is_numeric_dtype(frame[c])]
    columns = text[:1] + [str(c) for c in numeric_columns[:3]]
    return columns[:4]


def anomaly_summary(
    df: pd.DataFrame,
    method: str = DEFAULT_ANOMALY_METHOD,
    contamination: float = DEFAULT_CONTAMINATION,
    top_n: int = ANOMALY_RECORDS,
) -> dict:
    """Run the existing detector on the active rows and shape it for the dashboard.

    The count feeds a KPI card, the scored records feed a bar chart and a table,
    and each record keeps the plain-language reasons the detector produced.
    """
    base = {"method": method, "available": False, "flagged_count": 0}
    if df is None or len(df) < 3:
        return {**base, "reason": "At least 3 rows are needed to look for anomalies."}
    try:
        result = detect_anomalies(
            df, method=method, contamination=contamination, top_n=top_n
        )
    except (ValueError, TypeError) as exc:
        return {**base, "reason": str(exc)}

    frame = df.reset_index(drop=True)
    columns = _display_columns(frame, result["columns"])
    records = []
    for record in result["records"]:
        row = frame.iloc[record["row"]]
        records.append(
            {
                "row": record["row"] + 1,
                "score": round(float(record["score"]), 4),
                "reasons": record["reasons"],
                "values": {column: _cell(row[column]) for column in columns},
            }
        )

    chart = None
    if records:
        chart = {
            "title": f"Anomaly score - {result['method_label']}",
            "x": "record",
            "y": "score",
            "data": [{"name": f"Row {r['row']}", "value": r["score"]} for r in records],
        }

    return {
        "method": result["method"],
        "method_label": result["method_label"],
        "available": True,
        "contamination": result["contamination"],
        "rows": result["rows"],
        "columns": result["columns"],
        "flagged_count": result["flagged_count"],
        "flagged_pct": result["flagged_pct"],
        "summary": result["summary"],
        "records": records,
        "display_columns": columns,
        "chart": chart,
        "detection_ms": result["detection_ms"],
    }


def overview(
    df: pd.DataFrame,
    max_charts: int = MAX_CHARTS,
    filters=None,
    anomaly_method: str = DEFAULT_ANOMALY_METHOD,
    contamination: float = DEFAULT_CONTAMINATION,
    include_anomalies: bool = True,
) -> dict:
    """Everything the dashboard shows for one dataset, built in one pass."""
    started = time.perf_counter()

    if anomaly_method not in METHODS:
        raise ValueError(f"anomaly_method must be one of {', '.join(METHODS)}")
    applied = _known_filters(df, filters)
    filter_definitions = available_filters(df, detect_dates=True)
    frame = apply_filters(df, applied, parse_dates=True) if applied else df

    profile = profile_dataframe(frame)
    domain = detect_domain(frame)
    kpis, insights, domain_error = {}, [], None
    if domain:
        try:
            result = domain_analytics(frame, domain)
            kpis, insights = result["kpis"], result["insights"]
        except (ValueError, KeyError, TypeError, ZeroDivisionError, StopIteration) as exc:
            # A filter can leave a frame the domain analyser cannot describe (no
            # rows left, an empty category). The summary and the charts still
            # draw, and the payload says why the KPIs are missing.
            domain_error = str(exc) or "The filtered rows are too few to compute domain KPIs."

    recommendations = recommend_charts(frame)
    charts = []
    for rec in recommendations:
        series = chart_series(frame, rec)
        if series:
            charts.append(series)
        if len(charts) >= max(1, int(max_charts)):
            break

    # The anomaly scan is an extra model fit, so it stays out of the main
    # payload unless a caller asks for it: the React page reads it from
    # /sample/{id}/anomalies and moves its controls without refitting the model
    # on every KPI request.
    anomalies = None
    if include_anomalies:
        anomalies = anomaly_summary(frame, anomaly_method, contamination)

    return {
        "domain": domain,
        "supported_domains": DOMAINS,
        "domain_error": domain_error,
        "summary": {
            "rows": profile["rows"],
            "columns": profile["columns"],
            "missing_pct": round(profile["total_missing"] / max(profile["rows"] * profile["columns"], 1) * 100, 2),
            "duplicate_rows": profile["duplicate_rows"],
            "memory_kb": profile["memory_kb"],
        },
        "rows": {
            "total": int(len(df)),
            "shown": int(len(frame)),
            "filtered": bool(applied),
        },
        "kpis": kpis,
        "insights": insights,
        "general_insights": generate_insights(frame)[:5],
        "recommendations": recommendations,
        "charts": charts,
        "filters": filter_definitions,
        "applied_filters": applied,
        "anomalies": anomalies,
        "build_ms": round((time.perf_counter() - started) * 1000, 1),
    }


@router.get("/datasets")
def sample_datasets():
    """The registered sample datasets the dashboard can open without an upload."""
    return {"datasets": _registry.list_datasets()}


@router.post("/overview")
async def overview_for_upload(
    file: UploadFile = File(...),
    max_charts: int = Form(MAX_CHARTS),
    filters: Optional[str] = Form(None, description="JSON object of column -> filter rule"),
    anomaly_method: str = Form(DEFAULT_ANOMALY_METHOD),
    contamination: float = Form(DEFAULT_CONTAMINATION),
    anomalies: bool = Form(False),
):
    """Dashboard payload for an uploaded CSV or Excel file."""
    frame = await read_table(file)
    try:
        return overview(
            frame,
            max_charts=max_charts,
            filters=filters,
            anomaly_method=anomaly_method,
            contamination=contamination,
            include_anomalies=anomalies,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/anomalies")
async def anomalies_for_upload(
    file: UploadFile = File(...),
    filters: Optional[str] = Form(None, description="JSON object of column -> filter rule"),
    method: str = Form(DEFAULT_ANOMALY_METHOD),
    contamination: float = Form(DEFAULT_CONTAMINATION),
    top_n: int = Form(ANOMALY_RECORDS),
):
    """Anomaly scan for an uploaded dataset, on the filtered rows."""
    frame = await read_table(file)
    return _anomalies_payload(frame, filters, method, contamination, top_n)


@router.get("/sample/{dataset_id}/anomalies")
def anomalies_for_sample(
    dataset_id: str,
    filters: Optional[str] = Query(None, description="JSON object of column -> filter rule"),
    method: str = Query(DEFAULT_ANOMALY_METHOD),
    contamination: float = Query(DEFAULT_CONTAMINATION),
    top_n: int = Query(ANOMALY_RECORDS),
):
    """Anomaly scan for a sample dataset: the flagged rows, scores and reasons."""
    return _anomalies_payload(_load_sample(dataset_id), filters, method, contamination, top_n)


@router.get("/sample/{dataset_id}")
def overview_for_sample(
    dataset_id: str,
    max_charts: int = MAX_CHARTS,
    filters: Optional[str] = Query(None, description="JSON object of column -> filter rule"),
    anomaly_method: str = Query(DEFAULT_ANOMALY_METHOD),
    contamination: float = Query(DEFAULT_CONTAMINATION),
    anomalies: bool = Query(False),
):
    """Dashboard payload for a registered sample dataset (used by the demo)."""
    frame = _load_sample(dataset_id)
    try:
        return overview(
            frame,
            max_charts=max_charts,
            filters=filters,
            anomaly_method=anomaly_method,
            contamination=contamination,
            include_anomalies=anomalies,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


def _known_filters(df: pd.DataFrame, filters) -> dict:
    """The filters that name a real column: a stale control never reports as applied."""
    return {
        column: rule
        for column, rule in parse_filters(filters).items()
        if column in df.columns
    }


def _load_sample(dataset_id: str) -> pd.DataFrame:
    try:
        return _registry.load_dataset(dataset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Unknown dataset '{dataset_id}'")
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


def _anomalies_payload(frame: pd.DataFrame, filters, method: str, contamination: float, top_n: int) -> dict:
    """The anomaly scan for the filtered rows of one dataset."""
    if method not in METHODS:
        raise HTTPException(
            status_code=400,
            detail=f"method must be one of {', '.join(METHODS)}",
        )
    try:
        applied = _known_filters(frame, filters)
        active = apply_filters(frame, applied, parse_dates=True) if applied else frame
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    block = anomaly_summary(active, method, contamination, max(1, int(top_n)))
    block["rows"] = {"total": int(len(frame)), "shown": int(len(active)), "filtered": bool(applied)}
    block["applied_filters"] = applied
    return block
