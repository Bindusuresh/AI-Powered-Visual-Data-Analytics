"""Controlled analytical tools the AI Agent can call.

The AI Agent (Member 6) must never run arbitrary Python or SQL against the
dataset. Instead it picks one of the approved tools below and passes validated
arguments; each tool runs a fixed backend function on the active dataset and
returns structured results the agent can quote in its answer, so answers stay
grounded in the real data. Chart tools return Plotly JSON so the frontend can
render them directly.

`tool_schemas()` returns function-calling schemas the LLM can be given, and
`call_tool()` is the single safe entry point the backend exposes.
"""
import json

import pandas as pd

from modules.analytics.business_insights import generate_insights
from modules.analytics.correlation import correlation_matrix, strong_correlations
from modules.analytics.data_profiling import profile_dataframe
from modules.analytics.domain_analytics import domain_analytics
from modules.analytics.statistics import descriptive_statistics
from modules.visualization.chart_recommender import recommend_charts
from modules.visualization.dashboard_filters import apply_filters, available_filters
from modules.visualization.visualization import build_chart

_CHART_TYPES = ["bar", "line", "pie", "histogram", "box", "scatter", "heatmap"]


def _tool_profile(df: pd.DataFrame, args: dict) -> dict:
    return profile_dataframe(df)


def _tool_statistics(df: pd.DataFrame, args: dict) -> dict:
    stats = descriptive_statistics(df)
    columns = args.get("columns")
    if columns:
        _require_columns(df, columns)
        stats = {c: stats[c] for c in columns if c in stats}
    return {"statistics": stats}


def _tool_correlation(df: pd.DataFrame, args: dict) -> dict:
    method = args.get("method", "pearson")
    if method not in ("pearson", "spearman", "kendall"):
        raise ValueError("method must be pearson, spearman or kendall")
    threshold = float(args.get("threshold", 0.7))
    matrix = correlation_matrix(df, method)
    return {
        "method": method,
        "matrix": matrix.round(4).to_dict() if not matrix.empty else {},
        "strong_pairs": strong_correlations(df, threshold, method),
    }


def _tool_domain_kpis(df: pd.DataFrame, args: dict) -> dict:
    return domain_analytics(df, args.get("domain", "auto"))


def _tool_recommend_charts(df: pd.DataFrame, args: dict) -> dict:
    max_items = int(args.get("max_items", 10))
    return {"recommendations": recommend_charts(df, max(1, min(max_items, 25)))}


def _tool_build_chart(df: pd.DataFrame, args: dict) -> dict:
    chart = str(args.get("chart", "")).lower()
    if chart not in _CHART_TYPES:
        raise ValueError(f"chart must be one of {_CHART_TYPES}")
    x, y, color = args.get("x"), args.get("y"), args.get("color")
    _require_columns(df, [c for c in (x, y, color) if c])
    filters = args.get("filters")
    if filters:
        if not isinstance(filters, dict):
            raise ValueError("filters must be an object of column -> value/range")
        _require_columns(df, list(filters))
        df = apply_filters(df, filters)
    fig = build_chart(df, chart, x, y, color)
    if fig is None:
        raise ValueError("Not enough data for this chart")
    return {"chart": chart, "figure": json.loads(fig.to_json())}


def _tool_insights(df: pd.DataFrame, args: dict) -> dict:
    return {"insights": generate_insights(df)}


def _tool_filters(df: pd.DataFrame, args: dict) -> dict:
    return {"filters": available_filters(df)}


def _require_columns(df: pd.DataFrame, columns) -> None:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(
            f"Unknown column(s): {', '.join(map(str, missing))}. "
            f"Available: {', '.join(map(str, df.columns))}"
        )


TOOLS = {
    "profile_dataset": {
        "description": "Profile the dataset: shape, data quality, missing values and per-column types.",
        "parameters": {"type": "object", "properties": {}, "required": []},
        "fn": _tool_profile,
    },
    "descriptive_statistics": {
        "description": "Descriptive statistics (mean, median, std, quartiles, skew, outliers) for numeric columns.",
        "parameters": {
            "type": "object",
            "properties": {
                "columns": {"type": "array", "items": {"type": "string"},
                            "description": "Optional numeric columns to restrict the result to."},
            },
            "required": [],
        },
        "fn": _tool_statistics,
    },
    "correlation_analysis": {
        "description": "Correlation matrix of numeric columns and the strongly correlated column pairs.",
        "parameters": {
            "type": "object",
            "properties": {
                "method": {"type": "string", "enum": ["pearson", "spearman", "kendall"]},
                "threshold": {"type": "number",
                              "description": "Absolute correlation above which pairs are reported (default 0.7)."},
            },
            "required": [],
        },
        "fn": _tool_correlation,
    },
    "domain_kpis": {
        "description": "Business KPIs and insights for the detected domain (retail, finance, inventory or supply chain).",
        "parameters": {
            "type": "object",
            "properties": {
                "domain": {"type": "string", "enum": ["auto", "retail", "finance", "inventory", "supply_chain"]},
            },
            "required": [],
        },
        "fn": _tool_domain_kpis,
    },
    "recommend_charts": {
        "description": "Recommend suitable chart types with columns and reasons for this dataset.",
        "parameters": {
            "type": "object",
            "properties": {
                "max_items": {"type": "integer", "description": "Maximum recommendations to return (default 10)."},
            },
            "required": [],
        },
        "fn": _tool_recommend_charts,
    },
    "build_chart": {
        "description": "Build a chart on the dataset and return it as Plotly JSON for rendering.",
        "parameters": {
            "type": "object",
            "properties": {
                "chart": {"type": "string", "enum": _CHART_TYPES},
                "x": {"type": "string"}, "y": {"type": "string"}, "color": {"type": "string"},
                "filters": {"type": "object",
                            "description": "Optional dashboard filters: column -> list of values or {min, max}."},
            },
            "required": ["chart"],
        },
        "fn": _tool_build_chart,
    },
    "generate_insights": {
        "description": "Plain-language descriptive insights about the dataset (quality, outliers, skew, correlations).",
        "parameters": {"type": "object", "properties": {}, "required": []},
        "fn": _tool_insights,
    },
    "available_filters": {
        "description": "Describe the interactive filter controls available for each column.",
        "parameters": {"type": "object", "properties": {}, "required": []},
        "fn": _tool_filters,
    },
}


def tool_schemas() -> list:
    """Function-calling schemas for every approved tool, for the LLM system prompt."""
    return [
        {"name": name, "description": spec["description"], "parameters": spec["parameters"]}
        for name, spec in TOOLS.items()
    ]


def call_tool(df: pd.DataFrame, name: str, arguments: dict = None) -> dict:
    """Run one approved tool on the dataset. This is the only execution path.

    Raises KeyError for an unknown tool and ValueError for bad arguments, so the
    AI Agent can never reach anything outside the registry.
    """
    if name not in TOOLS:
        raise KeyError(f"Unknown tool '{name}'. Approved tools: {', '.join(TOOLS)}")
    args = dict(arguments or {})
    allowed = set(TOOLS[name]["parameters"].get("properties", {}))
    unexpected = set(args) - allowed
    if unexpected:
        raise ValueError(f"Unexpected argument(s) for {name}: {', '.join(sorted(unexpected))}")
    missing = [p for p in TOOLS[name]["parameters"].get("required", []) if p not in args]
    if missing:
        raise ValueError(f"Missing required argument(s) for {name}: {', '.join(missing)}")
    return {"tool": name, "result": TOOLS[name]["fn"](df, args)}
