"""Machine learning tests (Member 6: machine learning and model evaluation).

Each of the four tasks trains on the committed domain dataset, so the model
metrics the Machine Learning page shows are checked on every run.
Run: python -m pytest tests/test_ml.py
"""
import pytest

from modules.machine_learning.engine import (
    CONFIG,
    FALLBACK_CONFIG,
    default_config,
    load,
    predict,
    train,
)
from modules.machine_learning.evaluation import errors

TASKS = sorted(CONFIG)


@pytest.fixture(scope="module")
def trained():
    """Train one model per task once and reuse the reports."""
    return {task: train(task) for task in TASKS}


def test_every_task_has_a_committed_default_dataset():
    for task in TASKS:
        frame, target, features = default_config(task)
        assert not frame.empty, task
        assert features, task
        if target:
            assert target in frame.columns, task


def test_reports_describe_the_trained_model(trained):
    for task, report in trained.items():
        assert len(report["model_id"]) == 32
        assert report["task"] == task
        assert report["best_model"]
        assert report["comparison"], task
        assert report["train_rows"] > 0 and report["test_rows"] > 0, task
        for candidate in report["comparison"]:
            assert candidate["algorithm"]
            assert candidate["metrics"]
            assert candidate["prediction_seconds"] >= 0


def test_regression_metrics_are_reported_and_sane(trained):
    report = trained["regression"]
    metrics = report["comparison"][0]["metrics"]
    assert {"mae", "mse", "rmse", "r2"} <= set(metrics)
    assert metrics["mae"] >= 0 and metrics["rmse"] >= 0
    assert metrics["rmse"] >= metrics["mae"]
    assert metrics["r2"] <= 1.0


def test_classification_metrics_are_reported_and_sane(trained):
    metrics = trained["classification"]["comparison"][0]["metrics"]
    assert {"accuracy", "precision_macro", "recall_macro", "f1_macro"} <= set(metrics)
    for name in ("accuracy", "precision_macro", "recall_macro", "f1_macro"):
        assert 0.0 <= metrics[name] <= 1.0, name


def test_clustering_uses_silhouette_to_pick_k(trained):
    report = trained["clustering"]
    for candidate in report["comparison"]:
        assert candidate["algorithm"].startswith("KMeans-")
        assert -1.0 <= candidate["metrics"]["silhouette"] <= 1.0
    assert report["best_model"].startswith("KMeans-")


def test_forecasting_reports_mape_and_predicts_a_horizon(trained):
    report = trained["forecasting"]
    metrics = report["comparison"][0]["metrics"]
    assert {"mae", "rmse"} <= set(metrics)
    assert metrics["mape"] is None or metrics["mape"] >= 0

    out = predict(report["model_id"], horizon=6)
    assert len(out["predictions"]) == 6
    assert all(isinstance(value, float) for value in out["predictions"])
    assert out["last_date"]


def test_regression_model_predicts_on_a_real_row(trained):
    frame, target, features = default_config("regression")
    record = frame[features].dropna().iloc[0].to_dict()
    out = predict(trained["regression"]["model_id"], records=[record])
    assert len(out["predictions"]) == 1
    assert isinstance(out["predictions"][0], float)


def test_classification_model_predicts_on_a_real_row(trained):
    frame, target, features = default_config("classification")
    record = frame[features].dropna().iloc[0].to_dict()
    out = predict(trained["classification"]["model_id"], records=[record])
    assert len(out["predictions"]) == 1


def test_saved_models_can_be_reloaded(trained):
    for task, report in trained.items():
        stored = load(report["model_id"])
        assert stored["report"]["task"] == task
        assert stored["model"] is not None


def test_invalid_model_ids_are_rejected():
    for bad in ("not-a-model", "1234", "z" * 32):
        with pytest.raises((ValueError, FileNotFoundError)):
            load(bad)


def test_unknown_task_is_rejected():
    with pytest.raises(ValueError):
        train("reinforcement")


def test_target_in_features_is_rejected():
    frame, _, _ = default_config("regression")
    with pytest.raises(ValueError):
        train("regression", records=frame.to_dict("records"), target="Delivery_Days",
              features=["Delivery_Days", "Distance_KM"])


def test_forecast_horizon_is_validated(trained):
    with pytest.raises(ValueError):
        predict(trained["forecasting"]["model_id"], horizon=0)
    with pytest.raises(ValueError):
        predict(trained["forecasting"]["model_id"], horizon=99)


def test_error_helper_matches_sklearn():
    assert errors([1.0, 2.0], [1.0, 3.0]) == {"mae": 0.5, "mse": 0.5, "rmse": pytest.approx(0.7071067811865476)}


def test_fallback_config_points_at_committed_datasets():
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    for task, (relative, _, _) in FALLBACK_CONFIG.items():
        assert (root / relative).exists(), task
