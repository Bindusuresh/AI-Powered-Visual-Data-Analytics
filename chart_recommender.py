import pandas as pd


def recommend_charts(df):
    """
    Recommend basic chart types from the columns in a DataFrame.

    Returns a list of dictionaries. Each dictionary contains:
    - type: chart type to create
    - x: column for the x-axis
    - y: column for the y-axis (None for histogram)
    - title: short recommendation label
    """
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()

    # Try to identify date columns, including dates stored as text.
    date_cols = []
    for col in df.columns:
        if col in numeric_cols:
            continue
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            date_cols.append(col)
        elif df[col].dtype == "object":
            parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().mean() >= 0.7:
                date_cols.append(col)

    recommendations = []

    # Date + numeric column: line chart.
    if date_cols and numeric_cols:
        recommendations.append({
            "type": "line",
            "x": date_cols[0],
            "y": numeric_cols[0],
            "title": f"{numeric_cols[0]} over {date_cols[0]}"
        })

    # Category + numeric column: bar chart.
    if categorical_cols and numeric_cols:
        recommendations.append({
            "type": "bar",
            "x": categorical_cols[0],
            "y": numeric_cols[0],
            "title": f"{numeric_cols[0]} by {categorical_cols[0]}"
        })

    # Numeric column: histogram.
    if numeric_cols:
        recommendations.append({
            "type": "histogram",
            "x": numeric_cols[0],
            "y": None,
            "title": f"Distribution of {numeric_cols[0]}"
        })

    # Two numeric columns: scatter plot.
    if len(numeric_cols) >= 2:
        recommendations.append({
            "type": "scatter",
            "x": numeric_cols[0],
            "y": numeric_cols[1],
            "title": f"{numeric_cols[1]} vs {numeric_cols[0]}"
        })

    return recommendations
