"""Report generation endpoints (Member 1 Reports page).

Builds an operational report from an uploaded dataset: shape, per-column
summary, data-quality flags and numeric totals. The CSV export returns the same
column table as a download, so the page can hand out a real file.
"""
import csv
import io
from datetime import datetime, timezone

import pandas as pd
from fastapi import APIRouter, File, HTTPException, Response, UploadFile

from backend.app.services.dataset_io import read_table

router = APIRouter(prefix="/api/reports", tags=["reports"])

CATALOG = [
    {
        "id": "summary",
        "title": "Dataset summary",
        "description": "Row and column counts, missing cells and duplicate rows.",
    },
    {
        "id": "columns",
        "title": "Column profile",
        "description": "Type, missing share, distinct values and range for every column.",
    },
    {
        "id": "quality",
        "title": "Data quality flags",
        "description": "Duplicates, mostly-empty columns and single-value columns.",
    },
    {
        "id": "totals",
        "title": "Numeric totals",
        "description": "Sum of each numeric column for the uploaded dataset.",
    },
]


def build_report(frame: pd.DataFrame) -> dict:
    """The report payload the page renders and the CSV export mirrors."""
    if frame.empty:
        raise ValueError("The dataset has no rows")
    if not len(frame.columns):
        raise ValueError("The dataset has no columns")

    columns = []
    for name in frame.columns:
        series = frame[name]
        entry = {
            "column": str(name),
            "dtype": str(series.dtype),
            "missing": int(series.isna().sum()),
            "missing_pct": round(float(series.isna().mean() * 100), 2),
            "distinct": int(series.nunique(dropna=True)),
        }
        if pd.api.types.is_numeric_dtype(series):
            clean = series.dropna()
            if len(clean):
                entry.update(
                    {
                        "min": round(float(clean.min()), 4),
                        "max": round(float(clean.max()), 4),
                        "mean": round(float(clean.mean()), 4),
                        "total": round(float(clean.sum()), 4),
                    }
                )
        else:
            top = series.dropna().astype(str).value_counts().head(1)
            entry["top_value"] = str(top.index[0]) if len(top) else None
            entry["top_count"] = int(top.iloc[0]) if len(top) else 0
        columns.append(entry)

    duplicates = int(frame.duplicated().sum())
    issues = []
    if duplicates:
        issues.append(f"{duplicates} duplicate row(s)")
    for name in frame.columns:
        missing_pct = float(frame[name].isna().mean() * 100)
        if missing_pct > 30:
            issues.append(f"{name} is {missing_pct:.0f}% missing")
        if len(frame) > 1 and frame[name].nunique(dropna=True) <= 1:
            issues.append(f"{name} holds a single value")

    numeric = frame.select_dtypes(include="number")
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "overview": {
            "rows": int(len(frame)),
            "columns": int(frame.shape[1]),
            "numeric_columns": int(numeric.shape[1]),
            "missing_cells": int(frame.isna().sum().sum()),
            "duplicate_rows": duplicates,
        },
        "columns": columns,
        "issues": issues,
        "totals": {
            str(name): round(float(numeric[name].sum()), 4)
            for name in list(numeric.columns)[:20]
        },
    }


def report_csv(report: dict) -> str:
    """The column profile as CSV, which is what the page downloads."""
    buffer = io.StringIO()
    fields = ["column", "dtype", "missing", "missing_pct", "distinct", "min", "max", "mean", "total", "top_value", "top_count"]
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for row in report["columns"]:
        writer.writerow(row)
    return buffer.getvalue()


@router.get("/catalog")
def catalog():
    """The reports the page can produce."""
    return {"reports": CATALOG}


@router.post("/build")
async def build(file: UploadFile = File(...)):
    """Build the report for an uploaded CSV or Excel dataset."""
    frame = await read_table(file)
    try:
        return build_report(frame)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/export.csv")
async def export_csv(file: UploadFile = File(...)):
    """Download the column profile as a CSV file."""
    frame = await read_table(file)
    try:
        report = build_report(frame)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return Response(
        content=report_csv(report),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="dataset_report.csv"'},
    )
