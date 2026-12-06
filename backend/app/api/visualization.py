"""Visualization endpoints (FastAPI): chart recommendations, Plotly JSON, filters."""
import io
import json
from typing import Optional

import pandas as pd
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from modules.visualization.chart_recommender import recommend_charts
from modules.visualization.dashboard_filters import apply_filters, available_filters
from modules.visualization.visualization import build_chart

router = APIRouter(prefix="/api/visualization", tags=["visualization"])


async def read_csv(file: UploadFile) -> pd.DataFrame:
    try:
        return pd.read_csv(io.BytesIO(await file.read()))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read CSV: {exc}")


@router.post("/recommend")
async def recommend(file: UploadFile = File(...)):
    return {"recommendations": recommend_charts(await read_csv(file))}


@router.post("/filters")
async def filters(file: UploadFile = File(...)):
    return available_filters(await read_csv(file))


@router.post("/chart")
async def chart(
    file: UploadFile = File(...),
    chart: str = Form(...),
    x: Optional[str] = Form(None),
    y: Optional[str] = Form(None),
    color: Optional[str] = Form(None),
    filters: Optional[str] = Form(None, description="JSON object of dashboard filters"),
):
    df = await read_csv(file)
    if filters:
        try:
            df = apply_filters(df, json.loads(filters))
        except ValueError:
            raise HTTPException(status_code=400, detail="filters must be valid JSON")
    try:
        fig = build_chart(df, chart, x, y, color)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if fig is None:
        raise HTTPException(status_code=400, detail="Not enough data for this chart")
    return json.loads(fig.to_json())
