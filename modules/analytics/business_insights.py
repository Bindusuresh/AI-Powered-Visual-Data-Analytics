"""Plain-language business insights from a DataFrame."""
import pandas as pd

from .correlation import strong_correlations
from .data_profiling import profile_dataframe
from .statistics import descriptive_statistics


def generate_insights(df: pd.DataFrame) -> list:
    """Return a list of short insight strings."""
    insights = []
    prof = profile_dataframe(df)
    insights.append(f"Dataset has {prof['rows']} rows and {prof['columns']} columns.")
    if prof["duplicate_rows"]:
        insights.append(f"{prof['duplicate_rows']} duplicate rows found; consider removing them.")
    for c in prof["column_profiles"]:
        if c["missing_pct"] >= 20:
            insights.append(f"Column '{c['name']}' is {c['missing_pct']}% missing.")
    for name, st in descriptive_statistics(df).items():
        if st["outliers_iqr"]:
            insights.append(f"'{name}' has {st['outliers_iqr']} outlier(s) by the IQR rule.")
        if st["skewness"] is not None and abs(st["skewness"]) > 1:
            side = "right" if st["skewness"] > 0 else "left"
            insights.append(f"'{name}' is strongly skewed to the {side}.")
    for p in strong_correlations(df)[:5]:
        direction = "positively" if p["correlation"] > 0 else "negatively"
        insights.append(f"'{p['column_a']}' and '{p['column_b']}' are strongly {direction} "
                        f"correlated ({p['correlation']}).")
    return insights
