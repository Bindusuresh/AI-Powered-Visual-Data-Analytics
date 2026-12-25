"""Tests for the AI Agent analytical tool layer. Run: python -m pytest tests/test_agent_tools.py"""
from pathlib import Path

import pandas as pd
import pytest

from modules.visualization.agent_tools import TOOLS, call_tool, tool_schemas

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def retail():
    return pd.read_csv(ROOT / "datasets/retail/sample_sales.csv")


@pytest.fixture
def finance():
    return pd.read_csv(ROOT / "datasets/finance/financial_transactions.csv")


@pytest.fixture
def inventory():
    return pd.read_csv(ROOT / "datasets/inventory/inventory_management.csv")


@pytest.fixture
def shipments():
    return pd.read_csv(ROOT / "datasets/supply_chain/supply_chain_shipments.csv")


def test_schemas_cover_every_tool():
    schemas = tool_schemas()
    assert {s["name"] for s in schemas} == set(TOOLS)
    for s in schemas:
        assert s["description"] and s["parameters"]["type"] == "object"


def test_unknown_tool_rejected(retail):
    with pytest.raises(KeyError):
        call_tool(retail, "drop_table")


def test_unexpected_argument_rejected(retail):
    with pytest.raises(ValueError):
        call_tool(retail, "profile_dataset", {"hack": True})


def test_missing_required_argument_rejected(retail):
    with pytest.raises(ValueError):
        call_tool(retail, "build_chart", {})


@pytest.mark.parametrize("tool,args", [
    ("profile_dataset", {}),
    ("descriptive_statistics", {}),
    ("descriptive_statistics", {"columns": ["Sales"]}),
    ("correlation_analysis", {"method": "spearman", "threshold": 0.5}),
    ("domain_kpis", {"domain": "auto"}),
    ("recommend_charts", {"max_items": 5}),
    ("build_chart", {"chart": "bar", "x": "Category", "y": "Sales"}),
    ("build_chart", {"chart": "histogram", "x": "Sales"}),
    ("generate_insights", {}),
    ("available_filters", {}),
])
def test_each_tool_runs(retail, tool, args):
    out = call_tool(retail, tool, args)
    assert out["tool"] == tool and out["result"]


def test_build_chart_returns_plotly_json(retail):
    out = call_tool(retail, "build_chart", {"chart": "pie", "x": "Region"})
    assert "data" in out["result"]["figure"]


def test_build_chart_validates_columns(retail):
    with pytest.raises(ValueError, match="Unknown column"):
        call_tool(retail, "build_chart", {"chart": "bar", "x": "No_Such_Column"})


def test_build_chart_applies_filters(retail):
    out = call_tool(retail, "build_chart",
                    {"chart": "bar", "x": "Category", "filters": {"Region": ["North"]}})
    assert out["result"]["chart"] == "bar"


def test_correlation_rejects_bad_method(retail):
    with pytest.raises(ValueError):
        call_tool(retail, "correlation_analysis", {"method": "bogus"})


def test_line_chart_for_date_strings(finance):
    """CSV date strings must still surface time-series charts via the tools."""
    out = call_tool(finance, "recommend_charts", {"max_items": 5})
    charts = {r["chart"] for r in out["result"]["recommendations"]}
    assert "line" in charts

# --- aggregate: totals, averages, counts, groupings and date buckets ---------

def agg(df, **args):
    return call_tool(df, "aggregate", args)["result"]


def test_aggregate_is_registered():
    assert "aggregate" in TOOLS
    schema = next(s for s in tool_schemas() if s["name"] == "aggregate")
    properties = schema["parameters"]["properties"]
    assert properties["metric"]["enum"] == ["sum", "mean", "count", "median", "min", "max"]
    assert "month" in properties["date_bucket"]["enum"]
    assert schema["parameters"]["required"] == ["metric"]


def test_aggregate_sum_over_whole_table(retail):
    out = agg(retail, metric="sum", column="Sales")
    assert out["value"] == pytest.approx(retail["Sales"].sum())
    assert out["matched_rows"] == len(retail)


@pytest.mark.parametrize("metric", ["sum", "mean", "median", "min", "max"])
def test_aggregate_every_metric_matches_pandas(retail, metric):
    out = agg(retail, metric=metric, column="Sales")
    expected = getattr(retail["Sales"], metric)()
    assert out["value"] == pytest.approx(float(expected), rel=1e-9)


def test_aggregate_filtered_subset(retail):
    out = agg(retail, metric="sum", column="Sales", filters={"Region": ["North"]})
    north = retail[retail["Region"] == "North"]
    assert out["matched_rows"] == len(north)
    assert out["value"] == pytest.approx(north["Sales"].sum())


def test_aggregate_numeric_range_filter(retail):
    out = agg(retail, metric="count", filters={"Sales": {"min": 10000, "max": 40000}})
    window = retail[(retail["Sales"] >= 10000) & (retail["Sales"] <= 40000)]
    assert out["value"] == len(window)


def test_aggregate_counts_rows_and_distinct_values(retail):
    assert agg(retail, metric="count")["value"] == len(retail)
    distinct = agg(retail, metric="count", column="Product", distinct=True)
    assert distinct["value"] == retail["Product"].nunique()


def test_aggregate_group_by_ranks_values(retail):
    out = agg(retail, metric="sum", column="Sales", group_by="Region", limit=2)
    expected = retail.groupby("Region")["Sales"].sum().sort_values(ascending=False)
    assert out["group_count"] == len(expected)
    assert [row["Region"] for row in out["rows"]] == list(expected.index[:2])
    assert [row["value"] for row in out["rows"]] == pytest.approx(list(expected.values[:2]))


def test_aggregate_group_by_ascending(retail):
    out = agg(retail, metric="mean", column="Sales", group_by="Region", sort="asc", limit=1)
    expected = retail.groupby("Region")["Sales"].mean().sort_values()
    assert out["rows"][0]["Region"] == expected.index[0]


def test_aggregate_month_bucket_is_chronological(finance):
    """A time series: the caller asks for chronological order with sort='asc'."""
    out = agg(finance, metric="sum", column="Amount_INR",
              date_column="Transaction_Date", date_bucket="month", sort="asc", limit=100)
    months = pd.to_datetime(finance["Transaction_Date"]).dt.strftime("%Y-%m")
    expected = finance.groupby(months)["Amount_INR"].sum().sort_index()
    assert [row["period"] for row in out["rows"]] == list(expected.index)
    assert out["sorted_by"] == "period"
    assert [row["value"] for row in out["rows"]] == pytest.approx(
        [round(float(v), 6) for v in expected.values])


def _monthly_frame():
    """Fourteen months whose revenue grows, so the best months are the last ones."""
    months = pd.date_range("2025-01-01", periods=14, freq="MS")
    return pd.DataFrame({
        "Date": months.strftime("%Y-%m-%d"),
        "Revenue": [float(i + 1) * 100 for i in range(len(months))],
    })


def test_aggregate_top_n_over_a_group_without_sort_returns_the_highest_values():
    """"Top 2 teams by score" must rank, not keep the first rows in the frame."""
    df = pd.DataFrame({"Team": ["A", "B", "C", "D"], "Score": [1.0, 40.0, 20.0, 30.0]})
    out = agg(df, metric="sum", column="Score", group_by="Team", limit=2)
    assert [row["Team"] for row in out["rows"]] == ["B", "D"]
    assert [row["value"] for row in out["rows"]] == [40.0, 30.0]
    assert out["sorted_by"] == "value" and out["sorted"] == "desc"
    assert out["truncated"] is True


def test_aggregate_top_n_over_a_month_bucket_without_sort_returns_the_best_months():
    """The bug: default limit 10 plus an ascending period sort returned the
    ten earliest months, which looked like a correct answer."""
    df = _monthly_frame()
    out = agg(df, metric="sum", column="Revenue", date_column="Date", date_bucket="month")
    periods = [row["period"] for row in out["rows"]]
    values = [row["value"] for row in out["rows"]]
    assert out["group_count"] == 14
    assert out["returned"] == 10
    assert out["sorted_by"] == "value"
    assert values == sorted(values, reverse=True)
    assert values[0] == 1400.0
    assert periods == ["2026-02", "2026-01", "2025-12", "2025-11", "2025-10",
                       "2025-09", "2025-08", "2025-07", "2025-06", "2025-05"]
    assert "2025-01" not in periods
    assert out["truncated"] is True and "10 of 14" in out["note"]


def test_aggregate_date_bucket_explicit_desc_is_reverse_chronological():
    out = agg(_monthly_frame(), metric="sum", column="Revenue",
              date_column="Date", date_bucket="month", sort="desc", limit=3)
    assert [row["period"] for row in out["rows"]] == ["2026-02", "2026-01", "2025-12"]
    assert out["sorted_by"] == "period"


def test_aggregate_explicit_sort_and_limit_still_win(retail):
    out = agg(retail, metric="sum", column="Sales", group_by="Region", sort="desc", limit=1)
    expected = retail.groupby("Region")["Sales"].sum().sort_values(ascending=False)
    assert out["rows"][0]["Region"] == expected.index[0]
    assert out["returned"] == 1 and out["sorted"] == "desc"
    assert out["note"]


def test_aggregate_bucket_and_group_default_ranks_by_value(shipments):
    out = agg(shipments, metric="sum", column="Freight_Cost", date_column="Order_Date",
              date_bucket="quarter", group_by="Region", limit=5)
    values = [row["value"] for row in out["rows"]]
    assert values == sorted(values, reverse=True)
    assert out["sorted_by"] == "value"


def test_aggregate_schema_tells_the_model_the_defaults():
    schema = next(s for s in tool_schemas() if s["name"] == "aggregate")
    properties = schema["parameters"]["properties"]
    assert "default 10" in properties["limit"]["description"]
    assert "highest values first" in properties["sort"]["description"]
    assert "chronological" in properties["sort"]["description"]
    assert "limit" in schema["description"] and "sort='asc'" in schema["description"]


def test_aggregate_date_range_filter_on_a_string_date_column(finance):
    """CSV dates arrive as text; a date range must still filter them."""
    out = agg(finance, metric="mean", column="Amount_INR",
              filters={"Transaction_Date": {"min": "2025-01-01", "max": "2025-01-31"}})
    dates = pd.to_datetime(finance["Transaction_Date"])
    window = finance[(dates >= "2025-01-01") & (dates <= "2025-01-31")]
    assert out["matched_rows"] == len(window)
    assert out["value"] == pytest.approx(float(window["Amount_INR"].mean()), rel=1e-6)


def test_aggregate_bucket_and_group_together(shipments):
    out = agg(shipments, metric="sum", column="Freight_Cost", date_column="Order_Date",
              date_bucket="quarter", group_by="Region", limit=100)
    dates = pd.to_datetime(shipments["Order_Date"])
    quarter = dates.dt.year.astype(str) + "-Q" + dates.dt.quarter.astype(str)
    expected = shipments.groupby([quarter, shipments["Region"]])["Freight_Cost"].sum()
    assert out["group_count"] == len(expected)
    assert out["group_by"] == ["period", "Region"]
    assert all(row["period"] and row["Region"] for row in out["rows"])


def test_aggregate_min_max_on_a_date_column(finance):
    out = agg(finance, metric="max", column="Transaction_Date")
    latest = pd.to_datetime(finance["Transaction_Date"]).max()
    assert out["value"].startswith(str(latest.date()))


def test_aggregate_empty_filter_result_is_reported(retail):
    out = agg(retail, metric="sum", column="Sales", filters={"Region": ["Nowhere"]})
    assert out["matched_rows"] == 0
    assert out["rows"] == []
    assert out["note"]


@pytest.mark.parametrize("args,match", [
    ({"metric": "sum", "column": "Region"}, "not numeric"),
    ({"metric": "average", "column": "Sales"}, "metric must be one of"),
    ({"metric": "sum"}, "needs a column"),
    ({"metric": "sum", "column": "Sales", "date_bucket": "month"}, "needs date_column"),
    ({"metric": "sum", "column": "Sales", "date_column": "Transaction_Date"}, "needs date_bucket"),
    ({"metric": "sum", "column": "Sales", "date_column": "Region", "date_bucket": "month"},
     "does not contain dates"),
    ({"metric": "sum", "column": "Sales", "distinct": True}, "distinct is only valid"),
    ({"metric": "sum", "column": "Sales", "sort": "sideways"}, "sort must be asc or desc"),
    ({"metric": "sum", "column": "Sales", "filters": {"Nope": "x"}}, "Unknown column"),
    ({"metric": "count", "date_column": "Nope", "date_bucket": "year"}, "Unknown column"),
])
def test_aggregate_rejects_bad_arguments(retail, args, match):
    with pytest.raises(ValueError, match=match):
        call_tool(retail, "aggregate", args)
