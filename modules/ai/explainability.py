"""Explainable AI: feature attribution for trained models (Member 6).

Two views of a model:

* global importance - which features drive the model overall
* local explanation - why one particular prediction came out as it did

SHAP is used when it is installed and the model is a tree ensemble or a linear
model. When SHAP is missing, the module falls back to the model's own feature
importances or coefficients, so the platform still explains predictions on a
machine without SHAP installed. Nothing here retrains a model.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MAX_FEATURES = 10


def shap_available() -> bool:
    try:
        import shap  # noqa: F401
    except Exception:
        return False
    return True


def _parts(pipe):
    """Split a fitted pipeline into (preprocessor, model)."""
    if hasattr(pipe, "named_steps"):
        pre = pipe.named_steps.get("preprocess")
        model = pipe.named_steps.get("model")
        if model is None:
            raise ValueError("Pipeline has no 'model' step to explain")
        return pre, model
    return None, pipe


def _transform(pre, frame: pd.DataFrame):
    """Transformed matrix plus the feature names behind each column."""
    if pre is None:
        numeric = frame.select_dtypes(include="number")
        if numeric.shape[1] == 0:
            raise ValueError("No numeric features to explain")
        return numeric.to_numpy(dtype=float), [str(c) for c in numeric.columns]
    matrix = pre.transform(frame)
    return np.asarray(matrix), [str(name) for name in pre.get_feature_names_out()]


def _display(name: str) -> str:
    """Readable feature name: one-hot columns collapse onto their source column."""
    name = str(name)
    kind, rest = name.split("__", 1) if "__" in name else ("", name)
    if kind == "categorical" and "_" in rest:
        return rest.rsplit("_", 1)[0]
    return rest


def _centres(pre, width: int) -> np.ndarray:
    """Column centres for the approximate attribution: scaler means where known."""
    centres = np.zeros(width, dtype=float)
    if pre is None:
        return centres
    try:
        numeric = pre.named_transformers_.get("numeric")
    except AttributeError:
        return centres
    mean = getattr(numeric, "mean_", None)
    if mean is None and hasattr(numeric, "named_steps"):
        mean = getattr(numeric.named_steps.get("scale"), "mean_", None)
    if mean is not None:
        flat = np.asarray(mean, dtype=float).ravel()
        centres[: min(width, flat.size)] = flat[: min(width, flat.size)]
    return centres


def _fallback_contributions(pre, model, matrix):
    """Approximate attribution without SHAP: importance x deviation from centre."""
    if hasattr(model, "feature_importances_"):
        weights = np.asarray(model.feature_importances_, dtype=float)
    elif hasattr(model, "coef_"):
        coef = np.asarray(model.coef_, dtype=float)
        weights = coef[-1] if coef.ndim > 1 else coef
    else:
        return None
    if weights.size != matrix.shape[1]:
        return None
    return weights * (matrix[0] - _centres(pre, matrix.shape[1]))


def _shap_values(model, matrix):
    """SHAP values plus base value, or raise if this model is unsupported."""
    import shap

    if hasattr(model, "feature_importances_"):
        explainer = shap.TreeExplainer(model)
        values = explainer.shap_values(matrix, check_additivity=False)
        base = explainer.expected_value
    elif hasattr(model, "coef_"):
        explainer = shap.LinearExplainer(model, matrix)
        values = explainer.shap_values(matrix)
        base = explainer.expected_value
    else:
        raise RuntimeError("This model type needs SHAP, which cannot explain it")
    if isinstance(values, list):
        values = values[1] if len(values) > 1 else values[0]
        if isinstance(base, (list, np.ndarray)):
            base = base[1] if len(base) > 1 else base[0]
    values = np.asarray(values)
    if values.ndim == 3:  # (rows, features, classes)
        values = values[:, :, -1]
    return values, base


def _group(names, importance):
    """Sum importances of one-hot columns that share a source column."""
    grouped = {}
    for name, value in zip(names, importance):
        base = _display(name)
        grouped[base] = grouped.get(base, 0.0) + float(value)
    return grouped


def global_importance(pipe, frame: pd.DataFrame, max_rows: int = 200) -> dict:
    """Which features the model relies on overall, ranked."""
    pre, model = _parts(pipe)
    sample = frame.head(max(1, int(max_rows)))
    matrix, names = _transform(pre, sample)

    method = "model_importance"
    importance = None
    if shap_available():
        try:
            values, _ = _shap_values(model, matrix)
            importance = np.abs(values).mean(axis=0)
            method = "shap"
        except Exception:
            importance = None
    if importance is None:
        if hasattr(model, "feature_importances_"):
            importance = np.asarray(model.feature_importances_, dtype=float)
        elif hasattr(model, "coef_"):
            coef = np.asarray(model.coef_, dtype=float)
            importance = np.abs(coef).mean(axis=0) if coef.ndim > 1 else np.abs(coef)
        else:
            raise ValueError(
                "This model does not expose feature importances. Install shap "
                "(pip install shap) to explain it."
            )

    grouped = _group(names, importance)
    ranked = sorted(grouped.items(), key=lambda item: item[1], reverse=True)
    total = sum(value for _, value in ranked) or 1.0
    features = [
        {"feature": name, "importance": round(value, 6), "share": round(value / total, 4)}
        for name, value in ranked
    ]
    top = features[:MAX_FEATURES]
    lead = ", ".join(f"{item['feature']} ({item['share'] * 100:.0f}%)" for item in top[:3])
    return {
        "method": method,
        "features": features,
        "top": top,
        "explanation": f"The model leans most on {lead}." if top else "No features to rank.",
    }


def explain_prediction(pipe, record: dict) -> dict:
    """Why one record got the prediction it did."""
    pre, model = _parts(pipe)
    row = pd.DataFrame([record])
    matrix, names = _transform(pre, row)

    prediction = model.predict(matrix)[0]
    if isinstance(prediction, (np.generic, np.ndarray)):
        prediction = prediction.item() if hasattr(prediction, "item") else list(prediction)

    probability = None
    if hasattr(model, "predict_proba"):
        try:
            probability = float(np.asarray(model.predict_proba(matrix))[0][-1])
        except Exception:
            probability = None

    method = "approximate"
    base = None
    contributions = None
    if shap_available():
        try:
            values, base = _shap_values(model, matrix)
            contributions = values[0]
            method = "shap"
        except Exception:
            contributions = None
    if contributions is None:
        contributions = _fallback_contributions(pre, model, matrix)
        if contributions is None:
            raise ValueError(
                "This model cannot be explained without shap. "
                "Install it with: pip install shap"
            )

    contributions = np.asarray(contributions, dtype=float)
    order = np.argsort(np.abs(contributions))[::-1][:MAX_FEATURES]
    items = []
    for index in order:
        value = float(contributions[index])
        items.append(
            {
                "feature": _display(names[index]),
                "contribution": round(value, 6),
                "direction": "up" if value >= 0 else "down",
            }
        )
    up = [item["feature"] for item in items if item["direction"] == "up"][:3]
    down = [item["feature"] for item in items if item["direction"] == "down"][:3]
    parts = []
    if up:
        parts.append("pushed the prediction up: " + ", ".join(up))
    if down:
        parts.append("pushed it down: " + ", ".join(down))
    explanation = f"Prediction {prediction}." + (" " + "; ".join(parts) + "." if parts else "")
    if method != "shap":
        explanation += " Attribution is approximate: shap is not installed."

    return {
        "prediction": prediction,
        "probability": probability,
        "base_value": float(base) if isinstance(base, (int, float, np.floating)) else None,
        "method": method,
        "contributions": items,
        "explanation": explanation,
    }
