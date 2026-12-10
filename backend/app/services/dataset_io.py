"""Read an uploaded CSV or Excel file into a DataFrame (shared by API routes)."""
import io

import pandas as pd
from fastapi import HTTPException, UploadFile


async def read_table(file: UploadFile) -> pd.DataFrame:
    """CSV or Excel upload to a DataFrame, with a clear 400 when it cannot be read."""
    name = (file.filename or "").lower()
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")
    try:
        if name.endswith((".xlsx", ".xls")):
            return pd.read_excel(io.BytesIO(raw))
        return pd.read_csv(io.BytesIO(raw))
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not read {file.filename or 'the uploaded file'}: {exc}",
        )
