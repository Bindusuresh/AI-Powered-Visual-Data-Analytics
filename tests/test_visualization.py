"""Visualization tests (Member 5: visualization, KPIs and dashboard evaluation).

Chart recommendations, Plotly figure building and dashboard filters are checked
on all four sample datasets, so a chart that cannot be drawn fails here rather
than in front of the class.
Run: python -m pytest tests/test_visualization.py
"""
import json
from pathlib import Path

import pandas as pd
import pytest

from modules.visualization.chart_recommender import datetime_columns, recommend_charts
from modules.visualization.dashboard_filters import apply_filters, available_filters
from modules.visualization.visualization import build_chart

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "retail": "datasets/retail/sample_sales.csv",
    "finance": "datasets/finance/financial_transactions.csv",
    "supply_chain": "datasets/supply_chain/supply_chain_shipments.csv",
    "inventory": "datasets/inventory/inventory_management.csv",
}
CHART_TYPES = {"bar", "line", "pie", "histogram", "box", "scatter", "heatmap"}


@pytest.fixture(scope="module", params=sorted(FILES))
def dataset(request):
    return request.param, pd.read_csv(ROOT / FILES[request.param])


def test_recommendations_are_valid_and_unique(dataset):
    _, df = dataset
    recs = recommend_charts(df)

    assert 1 <= len(recs) <= 10
    keys = [(r["chart"], r["x"], r["y"]) for r in recs]
    assert len(keys) == len(set(keys))
    for rec in recs:
        assert rec["chart"] in CHART_TYPES
        assert isinstance(rec["reason"], str) and rec["reason"].strip()
        if rec["x"] is not None:
            assert rec["x"] in df.columns
        if rec["y"] is not None:
            assert rec["y"] in df.columns
        if rec["chart"] in {"line", "scatter", "bar"} and rec["y"] is not None:
            assert rec["x"] is not None and rec["x"] != rec["y"]


def test_every_recommendation_can_be_drawn(dataset):
    _, df = dataset
    for rec in recommend_charts(df):
        figure = build_chart(df, rec["chart"], rec["x"], rec["y"])
        assert figure is not None, rec
        payload = json.loads(figure.to_json())
        assert payload.get("data"), rec


def test_recommendations_cover_more_than_one_chart_family(dataset):
    _, df = dataset
    families = {rec["chart"] for rec in recommend_charts(df)}
    assert len(families) >= 2


def test_string_date_columns_are_treated_as_time(dataset):
    _, df = dataset
    temporal = datetime_columns(df)
    string_dates = [
        str(c)
        for c in df.columns
        if df[c].dtype == object
        and pd.to_datetime(df[c], format="%Y-%m-%d", errors="coerce").notna().mean() >= 0.9
    ]
    for column in string_dates:
        assert column in temporal


def test_line_chart_is_recommended_when_a_date_column_exists():
    df = pd.DataFrame(
        {
            "Date": pd.date_range("2025-01-01", periods=12, freq="MS").strftime("%Y-%m-%d"),
            "Sales": [100 + i * 5 for i in range(12)],
            "Cost": [50 + i * 2 for i in range(12)],
        }
    )
    recs = recommend_charts(df)
    lines = [r for r in recs if r["chart"] == "line"]
    assert lines, recs
    assert lines[0]["x"] == "Date"
    assert build_chart(df, "line", lines[0]["x"], lines[0]["y"]) is not None


def test_unknown_chart_type_is_rejected(dataset):
    _, df = dataset
    with pytest.raises(ValueError):
        build_chart(df, "sunburst", "Sales", "Quantity")


def test_filters_describe_every_usable_column(dataset):
    _, df = dataset
    filters = available_filters(df)

    assert filters
    for column, spec in filters.items():
        assert column in df.columns
        assert spec["type"] in {"select", "range", "date_range"}
        if spec["type"] == "range":
            assert spec["min"] <= spec["max"]
        if spec["type"] == "select":
            assert spec["options"]


def test_filters_narrow_the_rows(dataset):
    _, df = dataset
    filters = available_filters(df)
    ranges = {c: s for c, s in filters.items() if s["type"] == "range"}
    if ranges:
        column, spec = next(iter(ranges.items()))
        mid = (spec["min"] + spec["max"]) / 2
        narrowed = apply_filters(df, {column: {"min": mid}})
        assert len(narrowed) <= len(df)
        assert (narrowed[column] >= mid).all()

    selects = {c: s for c, s in filters.items() if s["type"] == "select" and len(s["options"]) > 1}
    if selects:
        column, spec = next(iter(selects.items()))
        kept = spec["options"][0]
        narrowed = apply_filters(df, {column: [kept]})
        assert len(narrowed) <= len(df)
        assert set(narrowed[column].dropna().astype(str)) == {str(kept)}


def test_unknown_or_empty_filters_change_nothing(dataset):
    _, df = dataset
    assert len(apply_filters(df, {"NotAColumn": [1, 2]})) == len(df)
    assert len(apply_filters(df, {})) == len(df)
    assert len(apply_filters(df, None)) == len(df)
    assert len(apply_filters(df, {"Region": None})) == len(df)


def test_filtered_dataframe_still_draws(dataset):
    _, df = dataset
    filters = available_filters(df)
    ranges = {c: s for c, s in filters.items() if s["type"] == "range"}
    if not ranges:
        pytest.skip("no numeric column to filter on")
    column, spec = next(iter(ranges.items()))
    narrowed = apply_filters(df, {column: {"min": spec["min"], "max": (spec["min"] + spec["max"]) / 2}})
    recs = recommend_charts(narrowed)
    if not recs:
        pytest.skip("filtered frame has nothing to chart")
    assert build_chart(narrowed, recs[0]["chart"], recs[0]["x"], recs[0]["y"]) is not None
