"""Automatic chart recommendation based on column types.

Recommendations are ranked for diversity: time trends, category comparisons,
distributions and relationships are interleaved so the first few suggestions
cover different analytical questions instead of listing one chart family only.
Date-like string columns (common in CSV uploads) are treated as temporal, and
binary numeric columns (0/1 flags) are treated as categories.
"""
import pandas as pd

from modules.analytics.data_profiling import column_kind

# Object columns whose non-null values parse as dates at this rate (or better)
# are treated as temporal, so time-series charts are recommended for CSV uploads
# where date columns arrive as strings.
_DATE_PARSE_THRESHOLD = 0.9
# Categories above this many distinct values make unreadable bar/pie charts.
_MAX_BAR_CATEGORIES = 20
# Pie charts only stay readable with a few slices.
_MAX_PIE_CATEGORIES = 6


# Common date formats tried in order; avoids the slow, warning-prone
# catch-all dateutil parse and false positives on plain text.
_DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y",
                 "%m/%d/%Y", "%Y-%m-%d %H:%M:%S", "%d %b %Y")


def _is_date_like(s: pd.Series) -> bool:
    """True when an object/string column is really a date column (e.g. from a CSV)."""
    if not (pd.api.types.is_object_dtype(s) or pd.api.types.is_string_dtype(s)):
        return False
    non_null = s.dropna()
    if non_null.empty:
        return False
    for fmt in _DATE_FORMATS:
        parsed = pd.to_datetime(non_null, format=fmt, errors="coerce")
        if parsed.notna().mean() >= _DATE_PARSE_THRESHOLD:
            return True
    return False


def datetime_columns(df: pd.DataFrame) -> list:
    """Datetime columns, including string columns whose values parse as dates."""
    cols = []
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_datetime64_any_dtype(s) or _is_date_like(s):
            cols.append(str(c))
    return cols


def _ranked_scatter_pairs(df: pd.DataFrame, num: list, limit: int = 3) -> list:
    """Numeric column pairs ranked by absolute correlation (strongest first)."""
    cols = num[:4]
    if len(cols) < 2:
        return []
    corr = df[cols].corr().abs()
    pairs = []
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            v = corr.loc[a, b]
            pairs.append((0.0 if pd.isna(v) else float(v), a, b))
    pairs.sort(reverse=True)
    return [(a, b) for _, a, b in pairs[:limit]]


def recommend_charts(df: pd.DataFrame, max_items: int = 10) -> list:
    """Suggest charts. Each item: {chart, x, y, reason}."""
    kinds = {str(c): column_kind(df[c]) for c in df.columns}
    dt = datetime_columns(df)
    num = [c for c, k in kinds.items()
           if k == "numeric" and c not in dt and df[c].nunique(dropna=True) > 2]
    cat = [c for c, k in kinds.items()
           if c not in dt and c not in num
           and k in ("categorical", "boolean", "numeric")
           and df[c].nunique(dropna=True) <= _MAX_BAR_CATEGORIES]

    groups = {
        "trend": [
            {"chart": "line", "x": t, "y": n, "reason": "Numeric trend over time."}
            for t in dt[:2] for n in num[:3]
        ],
        "comparison": (
            [{"chart": "pie", "x": c, "y": None, "reason": "Few categories; shows share of each."}
             for c in cat[:3] if df[c].nunique() <= _MAX_PIE_CATEGORIES]
            + [{"chart": "bar", "x": c, "y": n, "reason": f"Average {n} by category."}
               for c in cat[:3] for n in num[:2]]
            + [{"chart": "bar", "x": c, "y": None, "reason": "Counts per category."}
               for c in cat[:3]]
        ),
        "distribution": (
            [{"chart": "histogram", "x": n, "y": None, "reason": "Shows the distribution of a numeric column."}
             for n in num[:3]]
            + [{"chart": "box", "x": None, "y": n, "reason": "Shows spread and outliers."}
               for n in num[:3]]
        ),
        "relationship": (
            ([{"chart": "heatmap", "x": None, "y": None, "reason": "Correlation across numeric columns."}]
             if len(num) >= 3 else [])
            + [{"chart": "scatter", "x": a, "y": b, "reason": "Relationship between two numeric columns."}
               for a, b in _ranked_scatter_pairs(df, num)]
        ),
    }

    # Interleave the families so the top recommendations cover different
    # questions. Distributions get an extra slot in the first round.
    schedule = ["trend", "comparison", "distribution", "distribution", "relationship"]
    recs, seen = [], set()
    while len(recs) < max_items and any(groups.values()):
        for family in schedule:
            if len(recs) >= max_items:
                break
            if not groups[family]:
                continue
            rec = groups[family].pop(0)
            key = (rec["chart"], rec["x"], rec["y"])
            if key not in seen:
                seen.add(key)
                recs.append(rec)
    return recs
