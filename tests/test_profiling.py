"""Profiling and analytics tests (Member 4: profiling and analytics testing).

These run the profiling, statistics, correlation and insight modules over the
four committed sample datasets and check the numbers against pandas itself,
so a wrong KPI shows up as a failing test instead of a wrong dashboard.
Run: python -m pytest tests/test_profiling.py
"""
import json
from pathlib import Path

import pandas as pd
import pytest

from modules.analytics.business_insights import generate_insights
from modules.analytics.correlation import (
    correlation_matrix,
    heatmap_figure,
    strong_correlations,
)
from modules.analytics.data_profiling import column_kind, profile_dataframe
from modules.analytics.statistics import descriptive_statistics, numeric_columns

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "retail": "datasets/retail/sample_sales.csv",
    "finance": "datasets/finance/financial_transactions.csv",
    "supply_chain": "datasets/supply_chain/supply_chain_shipments.csv",
    "inventory": "datasets/inventory/inventory_management.csv",
}
KINDS = {"numeric", "datetime", "boolean", "categorical", "text"}


def frame(domain):
    return pd.read_csv(ROOT / FILES[domain])


@pytest.fixture(scope="module", params=sorted(FILES))
def dataset(request):
    domain = request.param
    return domain, frame(domain)


def test_profile_counts_match_pandas(dataset):
    domain, df = dataset
    profile = profile_dataframe(df)

    assert profile["rows"] == len(df)
    assert profile["columns"] == len(df.columns)
    assert profile["duplicate_rows"] == int(df.duplicated().sum())
    assert profile["total_missing"] == int(df.isna().sum().sum())
    assert len(profile["column_profiles"]) == len(df.columns)
    assert [c["name"] for c in profile["column_profiles"]] == [str(c) for c in df.columns]


def test_profile_column_details_match_pandas(dataset):
    _, df = dataset
    by_name = {c["name"]: c for c in profile_dataframe(df)["column_profiles"]}

    for column in df.columns:
        series = df[column]
        info = by_name[str(column)]
        assert info["missing"] == int(series.isna().sum())
        assert info["unique"] == int(series.nunique(dropna=True))
        assert info["kind"] in KINDS
        if info["kind"] == "numeric":
            assert info["min"] == pytest.approx(float(series.min()), abs=1e-3)
            assert info["max"] == pytest.approx(float(series.max()), abs=1e-3)
            assert info["mean"] == pytest.approx(float(series.mean()), abs=1e-3)
        else:
            assert sum(info["top_values"].values()) <= len(series)


def test_profile_is_json_serialisable(dataset):
    _, df = dataset
    payload = json.dumps(profile_dataframe(df))
    assert len(payload) > 0


def test_statistics_match_pandas(dataset):
    _, df = dataset
    stats = descriptive_statistics(df)

    assert set(stats) == {str(c) for c in numeric_columns(df)}
    for column, values in stats.items():
        series = df[column].dropna()
        assert values["count"] == len(series)
        assert values["mean"] == pytest.approx(float(series.mean()), rel=1e-9)
        assert values["median"] == pytest.approx(float(series.median()), rel=1e-9)
        assert values["min"] == pytest.approx(float(series.min()), rel=1e-9)
        assert values["max"] == pytest.approx(float(series.max()), rel=1e-9)
        assert values["range"] == pytest.approx(values["max"] - values["min"], rel=1e-9)
        assert values["q1"] <= values["median"] <= values["q3"]
        assert values["outliers_iqr"] >= 0
        assert values["iqr"] >= 0


def test_correlation_matrix_is_symmetric_and_bounded(dataset):
    _, df = dataset
    matrix = correlation_matrix(df)

    if len(numeric_columns(df)) < 2:
        assert matrix.empty
        return
    assert list(matrix.columns) == list(matrix.index)
    assert matrix.shape == (len(numeric_columns(df)),) * 2
    for a in matrix.columns:
        assert matrix.loc[a, a] == pytest.approx(1.0)
        for b in matrix.columns:
            value = matrix.loc[a, b]
            if pd.notna(value):
                assert -1.0 <= value <= 1.0
            if pd.notna(value) and pd.notna(matrix.loc[b, a]):
                assert value == pytest.approx(matrix.loc[b, a])


def test_strong_correlations_respect_the_threshold(dataset):
    _, df = dataset
    pairs = strong_correlations(df, threshold=0.5)

    for pair in pairs:
        assert abs(pair["correlation"]) >= 0.5
        assert pair["column_a"] in df.columns and pair["column_b"] in df.columns
        assert pair["column_a"] != pair["column_b"]
    magnitudes = [abs(p["correlation"]) for p in pairs]
    assert magnitudes == sorted(magnitudes, reverse=True)


def test_heatmap_needs_two_numeric_columns():
    one = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    assert heatmap_figure(one) is None
    assert correlation_matrix(one).empty

    two = pd.DataFrame({"a": [1.0, 2.0, 3.0, 4.0], "b": [2.0, 4.0, 6.0, 8.0]})
    figure = heatmap_figure(two)
    assert figure is not None
    assert len(json.loads(figure.to_json())["data"]) >= 1


def test_insights_are_readable_and_grounded(dataset):
    _, df = dataset
    insights = generate_insights(df)

    assert insights
    assert all(isinstance(line, str) and line.strip() for line in insights)
    assert any(str(len(df)) in line for line in insights)
    assert not any("nan" in line.lower() for line in insights)


def test_column_kind_classifies_columns():
    frame_ = pd.DataFrame(
        {
            "flag": [True, False] * 15,
            "amount": [float(i) for i in range(30)],
            "when": pd.date_range("2025-01-01", periods=30, freq="D"),
            "grade": ["A", "B"] * 15,
            "note": [f"note {i}" for i in range(30)],
        }
    )
    kinds = {c: column_kind(frame_[c]) for c in frame_.columns}
    assert kinds == {
        "flag": "boolean",
        "amount": "numeric",
        "when": "datetime",
        "grade": "categorical",
        "note": "text",
    }
