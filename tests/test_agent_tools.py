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
