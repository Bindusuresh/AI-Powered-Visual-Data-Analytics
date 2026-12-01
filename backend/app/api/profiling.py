"""Profiling / analytics endpoints (FastAPI). Upload a CSV and get analytics back."""
import io

import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile

from modules.analytics.business_insights import generate_insights
from modules.analytics.correlation import correlation_matrix, strong_correlations
from modules.analytics.data_profiling import profile_dataframe
from modules.analytics.statistics import descriptive_statistics

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


async def read_csv(file: UploadFile) -> pd.DataFrame:
    try:
        return pd.read_csv(io.BytesIO(await file.read()))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read CSV: {exc}")


@router.post("/profile")
async def profile(file: UploadFile = File(...)):
    return profile_dataframe(await read_csv(file))


@router.post("/statistics")
async def statistics(file: UploadFile = File(...)):
    return descriptive_statistics(await read_csv(file))


@router.post("/correlation")
async def correlation(file: UploadFile = File(...), method: str = "pearson", threshold: float = 0.7):
    if method not in ("pearson", "spearman", "kendall"):
        raise HTTPException(status_code=400, detail="method must be pearson, spearman or kendall")
    df = await read_csv(file)
    corr = correlation_matrix(df, method)
    return {
        "matrix": corr.round(4).astype(object).where(corr.notna(), None).to_dict(),
        "strong_pairs": strong_correlations(df, threshold, method),
    }


@router.post("/insights")
async def insights(file: UploadFile = File(...)):
    return {"insights": generate_insights(await read_csv(file))}
