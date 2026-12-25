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
_AGGREGATIONS = ["sum", "mean", "count", "median", "min", "max"]
_DATE_BUCKETS = ["day", "week", "month", "quarter", "year"]
_MAX_GROUP_ROWS = 100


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


def _date_view(series: pd.Series):
    """Datetime view of a column when it holds dates, otherwise None.

    Dates in an uploaded CSV arrive as strings, so a date filter or a time
    bucket has to parse the column before it can compare or group it.
    """
    if pd.api.types.is_datetime64_any_dtype(series):
        return series
    if pd.api.types.is_numeric_dtype(series) or pd.api.types.is_bool_dtype(series):
        return None
    values = series.dropna()
    if values.empty:
        return None
    try:
        parsed = pd.to_datetime(values.astype(str), errors="coerce", format="mixed")
    except (TypeError, ValueError):
        return None
    if parsed.notna().mean() < 0.9:
        return None
    return pd.to_datetime(series.astype(str), errors="coerce")


def _with_date_filters(df: pd.DataFrame, filters: dict):
    """Parse the date columns a filter targets, and the date values inside it."""
    rules = dict(filters or {})
    frame = df
    for column, rule in list(rules.items()):
        if column not in frame.columns:
            continue
        dates = _date_view(frame[column])
        if dates is None:
            continue
        frame = frame.copy()
        frame[column] = dates
        if isinstance(rule, (list, tuple, set)):
            rules[column] = [pd.to_datetime(v, errors="coerce") for v in rule]
        elif not isinstance(rule, dict):
            rules[column] = pd.to_datetime(rule, errors="coerce")
    return frame, rules


def _bucket_labels(dates: pd.Series, bucket: str) -> pd.Series:
    """Turn a date column into sortable period labels for grouping."""
    if bucket == "day":
        return dates.dt.strftime("%Y-%m-%d")
    if bucket == "week":
        weeks = dates.dt.isocalendar()
        return weeks["year"].astype(str) + "-W" + weeks["week"].astype(str).str.zfill(2)
    if bucket == "month":
        return dates.dt.strftime("%Y-%m")
    if bucket == "quarter":
        return dates.dt.year.astype(str) + "-Q" + dates.dt.quarter.astype(str)
    return dates.dt.year.astype(str)


def _plain(value):
    """JSON-safe form of an aggregate result or a group label."""
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if value is None:
        return None
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        value = value.item()
    if isinstance(value, float):
        return None if pd.isna(value) else round(value, 6)
    return value


def _series_aggregate(series: pd.Series, metric: str, distinct: bool = False):
    """One aggregate over a column, refusing types the metric cannot support."""
    if metric == "count":
        return int(series.nunique(dropna=True)) if distinct else int(series.notna().sum())
    if metric in ("sum", "mean", "median") and not pd.api.types.is_numeric_dtype(series):
        raise ValueError(f"{metric} needs a numeric column, but '{series.name}' is not numeric")
    if metric in ("min", "max") and not (
        pd.api.types.is_numeric_dtype(series) or pd.api.types.is_datetime64_any_dtype(series)
    ):
        raise ValueError(f"{metric} needs a numeric or date column, but '{series.name}' is neither")
    clean = series.dropna()
    if clean.empty:
        return None
    if metric == "sum":
        return float(clean.sum())
    if metric == "mean":
        return float(clean.mean())
    if metric == "median":
        return float(clean.median())
    if metric == "min":
        return clean.min()
    return clean.max()


def _grouped_aggregate(frame: pd.DataFrame, groups: list, column, metric: str, distinct: bool):
    """One aggregate per group, as a Series indexed by the group columns."""
    if metric == "count" and not column:
        return frame.groupby(groups, dropna=False).size()
    if metric == "count":
        if distinct:
            return frame.groupby(groups, dropna=False)[column].nunique()
        return frame.groupby(groups, dropna=False)[column].count()
    if metric in ("sum", "mean", "median") and not pd.api.types.is_numeric_dtype(frame[column]):
        raise ValueError(f"{metric} needs a numeric column, but '{column}' is not numeric")
    return frame.groupby(groups, dropna=False)[column].agg(metric)


def _tool_aggregate(df: pd.DataFrame, args: dict) -> dict:
    """Sums, averages, counts, medians, minima and maxima over the dataset.

    Optional simple filters, grouping by one column, date buckets, sort and
    limit. This is the primitive most business questions need: "total revenue
    last quarter", "average order value by region", "top 3 products".

    Grouped and bucketed rows come back ranked by the aggregated value, highest
    first, unless the caller passes sort; sort="asc" on a date bucket returns
    the periods chronologically. The limit defaults to 10, so a top-N call only
    has to give the N.
    """
    metric = str(args.get("metric", "sum")).lower()
    if metric not in _AGGREGATIONS:
        raise ValueError(f"metric must be one of {', '.join(_AGGREGATIONS)}")
    column = args.get("column") or None
    group_by = args.get("group_by") or None
    date_column = args.get("date_column") or None
    bucket = args.get("date_bucket") or None
    distinct = bool(args.get("distinct", False))
    order = str(args.get("sort") or "").lower() or None
    if order not in (None, "asc", "desc"):
        raise ValueError("sort must be asc or desc")
    if bucket and not date_column:
        raise ValueError("date_bucket needs date_column: the date column to bucket by")
    if date_column and not bucket:
        raise ValueError(f"date_column needs date_bucket: one of {', '.join(_DATE_BUCKETS)}")
    if bucket and bucket not in _DATE_BUCKETS:
        raise ValueError(f"date_bucket must be one of {', '.join(_DATE_BUCKETS)}")
    if distinct and metric != "count":
        raise ValueError("distinct is only valid with metric='count'")
    if metric != "count" and not column:
        raise ValueError(f"metric '{metric}' needs a column to aggregate")

    filters = args.get("filters") or {}
    if not isinstance(filters, dict):
        raise ValueError("filters must be an object of column -> value, list of values or {min, max}")
    _require_columns(df, list(filters))

    frame, rules = _with_date_filters(df, filters)
    if rules:
        frame = apply_filters(frame, rules)
    matched = int(len(frame))
    if matched == 0:
        return {
            "metric": metric,
            "column": column,
            "matched_rows": 0,
            "rows": [],
            "note": "No rows match the filters, so there is nothing to aggregate.",
        }

    if column:
        _require_columns(frame, [column])
    if column and metric in ("min", "max") and not pd.api.types.is_numeric_dtype(frame[column]):
        dates = _date_view(frame[column])
        if dates is not None:
            frame = frame.copy()
            frame[column] = dates

    groups = []
    if bucket:
        _require_columns(frame, [date_column])
        dates = _date_view(frame[date_column])
        if dates is None:
            raise ValueError(f"{date_column} does not contain dates to bucket by")
        frame = frame.copy()
        frame["_period"] = _bucket_labels(dates, bucket)
        groups.append("_period")
    if group_by:
        _require_columns(frame, [group_by])
        groups.append(group_by)

    if not groups:
        if metric == "count" and not column:
            value = matched
        else:
            value = _series_aggregate(frame[column], metric, distinct)
        return {
            "metric": metric,
            "column": column,
            "matched_rows": matched,
            "value": _plain(value),
            "filters": filters,
        }

    series = _grouped_aggregate(frame, groups, column, metric, distinct)
    # A ranking question ("top 3 months by revenue") and a time series ("monthly
    # revenue trend") can arrive with the same arguments, so the default has to
    # be the one that is right for a ranking: the highest values first. The old
    # default sorted date buckets by period ascending, so a call that left out
    # sort and limit returned the ten earliest buckets and looked like a valid
    # answer. A caller who wants a time series asks for it with sort="asc" on a
    # date bucket, which still returns the periods in chronological order.
    if bucket and order:
        series = series.sort_index(ascending=order != "desc")
        ascending = order != "desc"
        sorted_by = "period"
    else:
        ascending = order == "asc"
        series = series.sort_values(ascending=ascending, kind="stable")
        sorted_by = "value"
    group_count = int(len(series))
    limit = args.get("limit")
    limit = 10 if limit is None else max(1, min(int(limit), _MAX_GROUP_ROWS))
    rows = []
    for key, value in series.head(limit).items():
        keys = key if isinstance(key, tuple) else (key,)
        row = {}
        for name, item in zip(groups, keys):
            row["period" if name == "_period" else name] = _plain(item)
        row["value"] = _plain(value)
        rows.append(row)
    result = {
        "metric": metric,
        "column": column,
        "group_by": ["period" if g == "_period" else g for g in groups],
        "matched_rows": matched,
        "group_count": group_count,
        "returned": len(rows),
        "limit": limit,
        "sorted": "asc" if ascending else "desc",
        "sorted_by": sorted_by,
        "truncated": len(rows) < group_count,
        "rows": rows,
        "filters": filters,
    }
    # Say what the ordering and the limit did, so a shortened or ranked list is
    # never mistaken for the whole story.
    notes = []
    if len(rows) < group_count:
        notes.append(
            f"Returned {len(rows)} of {group_count} groups, ordered by {sorted_by} "
            f"{'ascending' if ascending else 'descending'}."
        )
    if bucket and sorted_by == "value":
        notes.append(
            "Rows are ranked by value, highest first; pass sort='asc' for a "
            "chronological time series."
        )
    if notes:
        result["note"] = " ".join(notes)
    return result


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
    "aggregate": {
        "description": (
            "Compute one aggregate over the dataset: sum, mean, count, median, min or max, "
            "optionally filtered, grouped by a column, or bucketed by date. Use this for totals, "
            "averages, counts, top-N rankings and trends over time. A grouped or bucketed result is "
            "ranked by the aggregated value, highest first, and cut to `limit` rows (default 10, "
            "max 100), so pass `sort` and `limit` yourself: give the N you want for a top-N question, "
            "and pass sort='asc' on a date bucket when you want a chronological time series."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "metric": {"type": "string", "enum": _AGGREGATIONS,
                           "description": "Aggregate to compute. 'count' counts rows, or non-null values of 'column'."},
                "column": {"type": "string",
                           "description": "Numeric column to aggregate. Omit only when metric is count and you want row count."},
                "group_by": {"type": "string",
                             "description": "Optional column to group by, e.g. Region for a per-region total."},
                "date_column": {"type": "string",
                                "description": "Optional date column to bucket over time; requires date_bucket."},
                "date_bucket": {"type": "string", "enum": _DATE_BUCKETS,
                                "description": "Time bucket for date_column: day, week, month, quarter or year."},
                "filters": {"type": "object",
                            "description": "Optional row filters: column -> list of values, {min, max} for a range, or a single value."},
                "distinct": {"type": "boolean",
                             "description": "With metric='count', count distinct values of 'column' instead of non-null rows."},
                "sort": {"type": "string", "enum": ["asc", "desc"],
                         "description": ("Order of the returned rows. Default: desc, the highest values first, "
                                         "which is what a top-N question wants. With date_column and date_bucket, "
                                         "asc returns the periods in chronological order (a time series) and desc "
                                         "in reverse; an explicit sort always overrides the default.")},
                "limit": {"type": "integer",
                          "description": ("How many grouped rows to return: default 10, max 100. Rows beyond the "
                                          "limit are dropped after sorting, so pass the N you need for a top-N "
                                          "question instead of relying on the default.")},
            },
            "required": ["metric"],
        },
        "fn": _tool_aggregate,
    },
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
