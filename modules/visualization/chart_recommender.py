"""Automatic chart recommendation based on column types."""
import pandas as pd

from modules.analytics.data_profiling import column_kind


def recommend_charts(df: pd.DataFrame, max_items: int = 10) -> list:
    """Suggest charts. Each item: {chart, x, y, reason}."""
    kinds = {str(c): column_kind(df[c]) for c in df.columns}
    num = [c for c, k in kinds.items() if k == "numeric"]
    cat = [c for c, k in kinds.items() if k in ("categorical", "boolean")]
    dt = [c for c, k in kinds.items() if k == "datetime"]
    recs = []

    for t in dt:
        for n in num[:3]:
            recs.append({"chart": "line", "x": t, "y": n, "reason": "Numeric trend over time."})
    for n in num[:4]:
        recs.append({"chart": "histogram", "x": n, "y": None, "reason": "Shows the distribution of a numeric column."})
        recs.append({"chart": "box", "x": None, "y": n, "reason": "Shows spread and outliers."})
    for c in cat[:3]:
        n_unique = df[c].nunique()
        if n_unique <= 6:
            recs.append({"chart": "pie", "x": c, "y": None, "reason": "Few categories; shows share of each."})
        recs.append({"chart": "bar", "x": c, "y": None, "reason": "Counts per category."})
        if num:
            recs.append({"chart": "bar", "x": c, "y": num[0], "reason": f"Average {num[0]} by category."})
    for i, a in enumerate(num[:4]):
        for b in num[i + 1:4]:
            recs.append({"chart": "scatter", "x": a, "y": b, "reason": "Relationship between two numeric columns."})
    if len(num) >= 3:
        recs.append({"chart": "heatmap", "x": None, "y": None, "reason": "Correlation across numeric columns."})
    return recs[:max_items]
