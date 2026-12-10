"""Tests for the explainability module (Member 6).

These run with or without shap installed: the module reports which method it
used, so the assertions check the shape of the explanation, not the library.
"""
import numpy as np
import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from modules.ai.explainability import (
    explain_prediction,
    global_importance,
    shap_available,
)


def dataset() -> pd.DataFrame:
    rng = np.random.default_rng(1)
    frame = pd.DataFrame(
        {
            "distance": rng.normal(500, 50, 80),
            "weight": rng.normal(20, 5, 80),
            "carrier": ["A", "B", "C", "D"] * 20,
        }
    )
    frame["delivery"] = 0.01 * frame["distance"] + 0.4 * frame["weight"] + rng.normal(0, 1, 80)
    return frame


def fitted(model=None) -> tuple:
    frame = dataset()
    features = frame[["distance", "weight", "carrier"]]
    target = frame["delivery"]
    numeric = ["distance", "weight"]
    pre = ColumnTransformer(
        [
            (
                "numeric",
                Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]),
                numeric,
            ),
            (
                "categorical",
                Pipeline(
                    [("impute", SimpleImputer(strategy="most_frequent")), ("encode", OneHotEncoder(handle_unknown="ignore"))]
                ),
                ["carrier"],
            ),
        ]
    )
    pipe = Pipeline([("preprocess", pre), ("model", model or RandomForestRegressor(n_estimators=40, random_state=0))])
    pipe.fit(features, target)
    return pipe, features


def test_global_importance_ranks_features():
    pipe, features = fitted()
    result = global_importance(pipe, features)
    assert result["method"] in {"shap", "model_importance"}
    assert result["features"], "expected at least one ranked feature"
    assert result["features"][0]["importance"] >= result["features"][-1]["importance"]
    assert result["top"][0]["feature"] == result["features"][0]["feature"]
    assert result["explanation"].startswith("The model leans most on")


def test_global_importance_shares_sum_to_one():
    pipe, features = fitted()
    result = global_importance(pipe, features)
    total = sum(item["share"] for item in result["features"])
    assert 0.99 <= total <= 1.01


def test_global_importance_on_linear_model():
    pipe, features = fitted(model=LinearRegression())
    result = global_importance(pipe, features)
    assert result["features"]
    names = {item["feature"] for item in result["features"]}
    assert "distance" in names


def test_explain_prediction_returns_contributions():
    pipe, features = fitted()
    result = explain_prediction(pipe, features.iloc[0].to_dict())
    assert result["method"] in {"shap", "approximate"}
    assert result["contributions"], "expected feature contributions"
    assert result["contributions"][0]["direction"] in {"up", "down"}
    assert isinstance(result["explanation"], str) and result["explanation"]
    assert result["prediction"] is not None


def test_explain_prediction_reports_missing_feature():
    pipe, _ = fitted()
    with pytest.raises(Exception):
        explain_prediction(pipe, {"distance": 500.0, "weight": 20.0})


def test_shap_flag_is_boolean():
    assert isinstance(shap_available(), bool)
