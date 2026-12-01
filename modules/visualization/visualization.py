"""Interactive Plotly charts (and a Seaborn helper)."""
import pandas as pd
import plotly.express as px


def build_chart(df: pd.DataFrame, chart: str, x=None, y=None, color=None):
    """Build a Plotly figure for a recommendation like {'chart': 'bar', 'x': 'a', 'y': None}."""
    chart = chart.lower()
    if chart == "histogram":
        return px.histogram(df, x=x, color=color, title=f"Distribution of {x}")
    if chart == "box":
        return px.box(df, y=y, x=x, color=color, title=f"Box plot of {y}")
    if chart == "scatter":
        return px.scatter(df, x=x, y=y, color=color, title=f"{y} vs {x}")
    if chart == "line":
        return px.line(df.sort_values(x), x=x, y=y, color=color, title=f"{y} over {x}")
    if chart == "pie":
        counts = df[x].value_counts().reset_index()
        counts.columns = [x, "count"]
        return px.pie(counts, names=x, values="count", title=f"Share by {x}")
    if chart == "bar":
        if y:
            data = df.groupby(x, as_index=False)[y].mean()
            return px.bar(data, x=x, y=y, title=f"Average {y} by {x}")
        counts = df[x].value_counts().reset_index()
        counts.columns = [x, "count"]
        return px.bar(counts, x=x, y="count", title=f"Count by {x}")
    if chart == "heatmap":
        from modules.analytics.correlation import heatmap_figure
        return heatmap_figure(df)
    raise ValueError(f"Unsupported chart type: {chart}")


def seaborn_pairplot(df: pd.DataFrame, columns=None):
    """Seaborn pair plot of numeric columns (returns a seaborn PairGrid)."""
    import seaborn as sns

    cols = columns or list(df.select_dtypes(include="number").columns[:5])
    return sns.pairplot(df[cols].dropna())
