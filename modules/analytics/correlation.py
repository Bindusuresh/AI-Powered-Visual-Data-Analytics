"""Correlation analysis and heatmap data."""
import pandas as pd

from .statistics import numeric_columns


def correlation_matrix(df: pd.DataFrame, method: str = "pearson") -> pd.DataFrame:
    """Correlation matrix of numeric columns (pearson, spearman or kendall)."""
    cols = numeric_columns(df)
    if len(cols) < 2:
        return pd.DataFrame()
    return df[cols].corr(method=method)


def strong_correlations(df: pd.DataFrame, threshold: float = 0.7, method: str = "pearson") -> list:
    """Column pairs whose absolute correlation is at or above the threshold."""
    corr = correlation_matrix(df, method)
    pairs = []
    cols = list(corr.columns)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            v = corr.loc[a, b]
            if pd.notna(v) and abs(v) >= threshold:
                pairs.append({"column_a": str(a), "column_b": str(b), "correlation": round(float(v), 4)})
    return sorted(pairs, key=lambda p: -abs(p["correlation"]))


def heatmap_figure(df: pd.DataFrame, method: str = "pearson"):
    """Plotly heatmap of the correlation matrix, or None if not enough numeric columns."""
    import plotly.express as px

    corr = correlation_matrix(df, method)
    if corr.empty:
        return None
    return px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r",
                     title=f"Correlation heatmap ({method})")


def seaborn_heatmap(df: pd.DataFrame, method: str = "pearson"):
    """Seaborn heatmap as a matplotlib Figure (e.g. for st.pyplot)."""
    import matplotlib.pyplot as plt
    import seaborn as sns

    corr = correlation_matrix(df, method)
    if corr.empty:
        return None
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
    ax.set_title(f"Correlation heatmap ({method})")
    return fig
