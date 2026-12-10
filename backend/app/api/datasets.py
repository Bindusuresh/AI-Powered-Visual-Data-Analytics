"""
Dataset Management API Endpoints
================================
Member 3 (Milestone 3): Domain registry, schema, metadata, validation rules,
and analytics/AI readiness endpoints.
"""

from typing import Optional
from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.app.services.dataset_service import DatasetService
from modules.dataset_management.dataset_validation import check_dataset_readiness

router = APIRouter(prefix="/api/datasets", tags=["datasets"])
_service = DatasetService()


@router.get("/domains")
def list_domains():
    """List the four supported business domains and their dataset metadata."""
    return {"domains": _service.list_domains()}


@router.get("/schemas/{domain}")
def get_schema(domain: str):
    """Return the expected schema and validation rules for a business domain."""
    try:
        return _service.get_schema(domain)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/list")
def list_datasets(domain: Optional[str] = None):
    """List registered datasets, optionally filtered by domain."""
    return {"datasets": _service.list_datasets(domain=domain)}


@router.get("/{dataset_id}/metadata")
def dataset_metadata(dataset_id: str):
    """Return metadata and column statistics for a registered dataset."""
    try:
        return _service.get_dataset_metadata(dataset_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/{dataset_id}/readiness")
def dataset_readiness(
    dataset_id: str,
    task: Optional[str] = None,
    target: Optional[str] = None,
    date_column: Optional[str] = None,
):
    """Check analytics and AI workflow readiness for a registered dataset."""
    try:
        return _service.check_readiness_for_registered(
            dataset_id=dataset_id,
            task=task,
            target=target,
            date_column=date_column,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/validate")
async def validate_uploaded_dataset(
    file: UploadFile = File(...),
    domain: str = "auto",
):
    """Upload a CSV or Excel dataset and validate its schema and domain rules."""
    try:
        raw = await file.read()
        df = _service.read_uploaded_bytes(file.filename or "dataset.csv", raw)
        return _service.validate_dataframe(df, domain=domain)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/readiness")
async def check_uploaded_readiness(
    file: UploadFile = File(...),
    domain: str = "auto",
    task: Optional[str] = None,
    target: Optional[str] = None,
    date_column: Optional[str] = None,
):
    """Upload a CSV or Excel dataset and check readiness for analytics and AI."""
    try:
        raw = await file.read()
        df = _service.read_uploaded_bytes(file.filename or "dataset.csv", raw)
        return check_dataset_readiness(
            df,
            domain=domain,
            task=task,
            target=target,
            date_column=date_column,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
