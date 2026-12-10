"""Tests for anomaly detection (Member 6). Run: python -m pytest tests/test_anomaly.py"""
import numpy as np
import pandas as pd
import pytest

from modules.ai.anomaly_detection import (
    METHODS,
    compare_methods,
    detect_anomalies,
    evaluate_with_synthetic_anomalies,
)


def sample() -> pd.DataFrame:
    rng = np.random.default_rng(0)
    frame = pd.DataFrame(
        {
            "amount": rng.normal(100, 10, 60),
            "quantity": rng.normal(5, 1, 60),
            "region": ["North", "South"] * 30,
        }
    )
    frame.loc[3, "amount"] = 900.0
    frame.loc[17, "quantity"] = 80.0
    return frame


def test_flags_the_obvious_outlier():
    result = detect_anomalies(sample(), contamination=0.05)
    rows = {record["row"] for record in result["records"]}
    assert result["flagged_count"] >= 1
    assert 3 in rows
    assert result["columns"] == ["amount", "quantity"]
    assert "flagged" in result["summary"]


def test_every_flagged_record_has_a_reason():
    result = detect_anomalies(sample(), contamination=0.05)
    for record in result["records"]:
        assert record["reasons"], "a flagged record must explain itself"
        assert "standard deviations" in record["reasons"][0]
        assert set(record["values"]) == {"amount", "quantity"}


def test_lof_runs_too():
    result = detect_anomalies(sample(), method="lof", contamination=0.1)
    assert result["method"] == "lof"
    assert result["flagged_count"] >= 1


def test_compare_methods_reports_agreement():
    comparison = compare_methods(sample(), contamination=0.05)
    assert set(comparison["methods"]) == set(METHODS)
    for item in comparison["methods"].values():
        assert item["flagged_count"] >= 0
    assert isinstance(comparison["agreed_rows"], list)


def test_evaluation_scores_both_methods():
    evaluation = evaluate_with_synthetic_anomalies(sample())
    assert evaluation["injected_anomalies"] >= 1
    for method, metrics in evaluation["methods"].items():
        assert method in METHODS
        assert 0.0 <= metrics["precision"] <= 1.0
        assert 0.0 <= metrics["recall"] <= 1.0
        assert 0.0 <= metrics["f1"] <= 1.0
        assert metrics["detection_ms"] >= 0
    assert max(item["recall"] for item in evaluation["methods"].values()) > 0.5


def test_rejects_unknown_method():
    with pytest.raises(ValueError):
        detect_anomalies(sample(), method="magic")


def test_rejects_bad_contamination():
    with pytest.raises(ValueError):
        detect_anomalies(sample(), contamination=0.9)


def test_rejects_dataset_without_numbers():
    with pytest.raises(ValueError):
        detect_anomalies(pd.DataFrame({"a": ["x", "y", "z"], "b": ["p", "q", "r"]}))


def test_rejects_unknown_column():
    with pytest.raises(ValueError):
        detect_anomalies(sample(), columns=["nope"])


def test_rejects_tiny_dataset():
    with pytest.raises(ValueError):
        detect_anomalies(pd.DataFrame({"a": [1.0, 2.0]}))
