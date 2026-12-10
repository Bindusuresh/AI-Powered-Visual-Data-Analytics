"""
Dataset & Pipeline Pydantic Schemas
===================================
Member 3 (Milestone 3): Request/response schemas for dataset management,
validation, readiness checks, and preprocessing pipeline APIs.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class PipelineRunRequest(BaseModel):
    dataset_id: Optional[str] = Field(
        default=None,
        description="Registered dataset ID (e.g., 'retail', 'finance', 'supply_chain', 'inventory').",
    )
    domain: str = Field(default="auto", description="Business domain or 'auto'.")
    remove_duplicates: bool = True
    parse_dates: bool = True
    impute_missing: bool = True
    numeric_imputation: str = "median"
    categorical_imputation: str = "mode"
    handle_invalid: bool = True
    invalid_strategy: str = "drop_rows"
    remove_outliers: bool = False
    outlier_iqr_multiplier: float = 1.5
    scale_method: Optional[str] = None
    task: Optional[str] = None
    target: Optional[str] = None
    save_prepared: bool = False


class ReadinessSummary(BaseModel):
    domain: Optional[str]
    overall_ready: bool
    analytics_ready: bool
    ai_ready: bool
    readiness_score: int
    status: str
    blocking_issues: List[str]
    warnings: List[str]
    recommended_actions: List[str]


class DatasetListResponse(BaseModel):
    datasets: List[Dict[str, Any]]
