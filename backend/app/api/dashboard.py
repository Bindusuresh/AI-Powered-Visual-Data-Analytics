"""Dashboard overview endpoint (Member 5: visualization, KPIs and dashboard).

The KPI dashboard needs the profile, the domain KPIs, the insights, the chart
recommendations and the filter controls for one dataset. Fetching them one
route at a time cost the page five round trips, so this endpoint builds the
whole dashboard payload in a single request, with the chart-ready series the
React dashboard draws. The Plotly figures stay available on
/api/visualization/chart for the Streamlit pages.
"""
import time
from typing import Optional

import numpy as np
import pandas as pd
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from backend.app.services.dataset_io import read_table
from modules.analytics.business_insights import generate_insights
from modules.analytics.data_profiling import profile_dataframe
from modules.analytics.domain_analytics import DOMAINS, detect_domain, domain_analytics
from modules.dataset_management.dataset_registry import DatasetRegistry
from modules.visualization.chart_recommender import recommend_charts
from modules.visualization.dashboard_filters import available_filters

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

MAX_CHARTS = 4
MAX_CATEGORIES = 12
MAX_LINE_POINTS = 60
HISTOGRAM_BINS = 10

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


def overview(df: pd.DataFrame, max_charts: int = MAX_CHARTS) -> dict:
    """Everything the dashboard shows for one dataset, built in one pass."""
    started = time.perf_counter()

    profile = profile_dataframe(df)
    domain = detect_domain(df)
    kpis, insights, domain_error = {}, [], None
    if domain:
        try:
            result = domain_analytics(df, domain)
            kpis, insights = result["kpis"], result["insights"]
        except ValueError as exc:
            domain_error = str(exc)

    recommendations = recommend_charts(df)
    charts = []
    for rec in recommendations:
        series = chart_series(df, rec)
        if series:
            charts.append(series)
        if len(charts) >= max(1, int(max_charts)):
            break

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
        "kpis": kpis,
        "insights": insights,
        "general_insights": generate_insights(df)[:5],
        "recommendations": recommendations,
        "charts": charts,
        "filters": available_filters(df),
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
):
    """Dashboard payload for an uploaded CSV or Excel file."""
    return overview(await read_table(file), max_charts=max_charts)


@router.get("/sample/{dataset_id}")
def overview_for_sample(dataset_id: str, max_charts: int = MAX_CHARTS):
    """Dashboard payload for a registered sample dataset (used by the demo)."""
    try:
        frame = _registry.load_dataset(dataset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Unknown dataset '{dataset_id}'")
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return overview(frame, max_charts=max_charts)
