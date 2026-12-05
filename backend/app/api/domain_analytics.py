"""Domain-specific analytics endpoints: Retail, Finance, Supply Chain, Inventory."""
import io

import pandas as pd
from fastapi import APIRouter, File, HTTPException, UploadFile

from modules.analytics.domain_analytics import DOMAIN_COLUMNS, DOMAINS, detect_domain, domain_analytics

router = APIRouter(prefix="/api/analytics/domain", tags=["domain-analytics"])


@router.get("/list")
def list_domains():
    """Supported domains and the columns used to detect each one."""
    return {"domains": {d: sorted(c) for d, c in DOMAIN_COLUMNS.items()}}


@router.post("/detect")
async def detect(file: UploadFile = File(...)):
    df = await _read(file)
    return {"domain": detect_domain(df), "supported": DOMAINS}


@router.post("/kpis")
async def kpis(file: UploadFile = File(...), domain: str = "auto"):
    """Upload a CSV and get domain KPIs and insights. domain=auto detects it from the columns."""
    df = await _read(file)
    try:
        return domain_analytics(df, domain)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


async def _read(file: UploadFile) -> pd.DataFrame:
    try:
        return pd.read_csv(io.BytesIO(await file.read()))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read CSV: {exc}")
