"""
Preprocessing Pipeline API Endpoints
====================================
Member 3 (Milestone 3): Consistent domain preprocessing pipeline endpoints.
"""

from typing import Optional
from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.app.schemas.dataset import PipelineRunRequest
from backend.app.services.dataset_service import DatasetService
from modules.data_processing.preprocessing import PipelineConfig

router = APIRouter(prefix="/api/preprocessing", tags=["preprocessing"])
_service = DatasetService()


@router.post("/pipeline")
def run_registered_pipeline(req: PipelineRunRequest):
    """Run the consistent preprocessing pipeline on a registered domain dataset."""
    if not req.dataset_id:
        raise HTTPException(status_code=400, detail="dataset_id is required for JSON pipeline requests.")

    cfg = PipelineConfig(
        remove_duplicates=req.remove_duplicates,
        parse_dates=req.parse_dates,
        impute_missing=req.impute_missing,
        numeric_imputation=req.numeric_imputation,
        categorical_imputation=req.categorical_imputation,
        handle_invalid=req.handle_invalid,
        invalid_strategy=req.invalid_strategy,
        remove_outliers=req.remove_outliers,
        outlier_iqr_multiplier=req.outlier_iqr_multiplier,
        scale_method=req.scale_method,
    )
    try:
        return _service.run_pipeline_for_registered(
            dataset_id=req.dataset_id,
            config=cfg,
            task=req.task,
            target=req.target,
            save_prepared=req.save_prepared,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/pipeline/upload")
async def run_uploaded_pipeline(
    file: UploadFile = File(...),
    domain: str = "auto",
    remove_duplicates: bool = True,
    impute_missing: bool = True,
    scale_method: Optional[str] = None,
    task: Optional[str] = None,
    target: Optional[str] = None,
):
    """Upload a CSV or Excel dataset and run the consistent preprocessing pipeline."""
    try:
        raw = await file.read()
        df = _service.read_uploaded_bytes(file.filename or "dataset.csv", raw)
        cfg = PipelineConfig(
            remove_duplicates=remove_duplicates,
            impute_missing=impute_missing,
            scale_method=scale_method,
        )
        return _service.run_pipeline_for_dataframe(
            df,
            domain=domain,
            config=cfg,
            task=task,
            target=target,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
