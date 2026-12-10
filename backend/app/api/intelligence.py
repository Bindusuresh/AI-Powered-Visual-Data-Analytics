"""Anomaly detection and explainability endpoints (Member 6).

Anomaly routes run Isolation Forest or Local Outlier Factor on an uploaded
dataset and return the flagged records with the columns that pushed them out.
Explainability routes load a model trained through /api/ml and report global
feature importance or the reasoning behind one prediction.
"""
import json

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from backend.app.services.dataset_io import read_table
from modules.ai.anomaly_detection import (
    METHODS,
    compare_methods,
    detect_anomalies,
    evaluate_with_synthetic_anomalies,
)
from modules.ai.explainability import explain_prediction, global_importance, shap_available
from modules.machine_learning.engine import STORE, default_config, load

router = APIRouter(prefix="/api/intelligence", tags=["anomaly-detection", "explainable-ai"])


def _columns(raw):
    if not raw:
        return None
    try:
        columns = json.loads(raw)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="columns must be a JSON array")
    if not isinstance(columns, list) or not all(isinstance(c, str) for c in columns):
        raise HTTPException(status_code=400, detail="columns must be a JSON array of names")
    return columns


@router.get("/status")
def intelligence_status():
    return {
        "anomaly_methods": list(METHODS),
        "shap_available": shap_available(),
        "saved_models": len(list(STORE.glob("*.joblib"))) if STORE.exists() else 0,
    }


@router.post("/anomalies")
async def anomalies(
    file: UploadFile = File(...),
    method: str = Form("isolation_forest"),
    contamination: float = Form(0.05),
    columns: str = Form(None, description="Optional JSON array of numeric columns"),
    top_n: int = Form(20),
):
    frame = await read_table(file)
    try:
        return detect_anomalies(
            frame, method=method, contamination=contamination,
            columns=_columns(columns), top_n=top_n,
        )
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/anomalies/compare")
async def anomalies_compare(
    file: UploadFile = File(...),
    contamination: float = Form(0.05),
    columns: str = Form(None),
):
    frame = await read_table(file)
    try:
        return compare_methods(frame, contamination=contamination, columns=_columns(columns))
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/anomalies/evaluate")
async def anomalies_evaluate(
    file: UploadFile = File(...),
    contamination: float = Form(0.05),
    columns: str = Form(None),
    n_anomalies: int = Form(None),
):
    """Experiment 4: score both detectors against injected labelled outliers."""
    frame = await read_table(file)
    try:
        return evaluate_with_synthetic_anomalies(
            frame, contamination=contamination, columns=_columns(columns),
            n_anomalies=n_anomalies,
        )
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


def _model(model_id: str):
    try:
        return load(model_id)
    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=f"Unknown model: {exc}")


def _features_frame(report: dict, frame=None):
    features = report.get("features") or []
    if frame is None:
        frame, _, _ = default_config(report["task"])
    missing = [c for c in features if c not in frame.columns]
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Dataset is missing the model's feature column(s): {', '.join(missing)}",
        )
    return frame[features]


@router.post("/explain/global")
async def explain_global(
    model_id: str = Form(...),
    file: UploadFile = File(None),
    max_rows: int = Form(200),
):
    """Which features the saved model relies on, via SHAP where available."""
    stored = _model(model_id)
    report = stored["report"]
    frame = await read_table(file) if file is not None else None
    try:
        return global_importance(
            stored["model"], _features_frame(report, frame), max_rows=max_rows
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/explain/prediction")
async def explain_one(
    model_id: str = Form(...),
    record: str = Form(..., description="JSON object with the model's feature values"),
):
    """Why one prediction came out the way it did."""
    stored = _model(model_id)
    try:
        values = json.loads(record)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="record must be a JSON object")
    if not isinstance(values, dict):
        raise HTTPException(status_code=400, detail="record must be a JSON object")
    try:
        return explain_prediction(stored["model"], values)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
