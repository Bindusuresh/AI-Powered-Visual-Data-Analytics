import plotly.express as px


def create_bar_chart(df, x, y):
    """Create a bar chart comparing a numeric value across categories."""
    return px.bar(df, x=x, y=y, title=f"{y} by {x}")


def create_line_chart(df, x, y):
    """Create a line chart, usually for values over time."""
    return px.line(df, x=x, y=y, title=f"{y} over {x}")


def create_histogram(df, column):
    """Show the distribution of one numeric column."""
    return px.histogram(df, x=column, title=f"Distribution of {column}")


def create_scatter_plot(df, x, y):
    """Show the relationship between two numeric columns."""
    return px.scatter(df, x=x, y=y, title=f"{y} vs {x}")
