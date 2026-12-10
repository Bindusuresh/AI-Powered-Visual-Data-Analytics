"""
Dataset Management & Pipeline Service
=====================================
Member 3 (Milestone 3): Coordinates registry, schema/metadata inspection,
validation rules, readiness checks, and consistent preprocessing pipelines.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from modules.data_processing.preprocessing import PipelineConfig, run_domain_pipeline
from modules.dataset_management.dataset_metadata import get_domain_schema, infer_dataset_metadata
from modules.dataset_management.dataset_registry import DatasetRegistry
from modules.dataset_management.dataset_storage import DatasetStorage
from modules.dataset_management.dataset_validation import (
    check_dataset_readiness,
    validate_rules,
    validate_schema,
)


class DatasetService:
    """Application service wrapping Milestone 3 dataset management operations."""

    def __init__(
        self,
        registry: Optional[DatasetRegistry] = None,
        storage: Optional[DatasetStorage] = None,
    ):
        self.registry = registry or DatasetRegistry()
        self.storage = storage or DatasetStorage()

    @staticmethod
    def read_uploaded_bytes(filename: str, raw_bytes: bytes) -> pd.DataFrame:
        """Parse uploaded CSV or Excel bytes into a pandas DataFrame."""
        lower = (filename or "").lower()
        buffer = io.BytesIO(raw_bytes)
        if lower.endswith(".csv"):
            df = pd.read_csv(buffer)
        elif lower.endswith(".xlsx"):
            df = pd.read_excel(buffer, engine="openpyxl")
        elif lower.endswith(".xls"):
            df = pd.read_excel(buffer, engine="xlrd")
        else:
            raise ValueError("Unsupported file format. Please upload .csv, .xlsx, or .xls.")

        if df.empty:
            raise ValueError("Uploaded dataset is empty.")
        return df

    def list_domains(self) -> List[Dict[str, Any]]:
        return self.registry.list_domains()

    def get_schema(self, domain: str) -> Dict[str, Any]:
        return get_domain_schema(domain)

    def list_datasets(self, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        return self.registry.list_datasets(domain=domain)

    def get_dataset_metadata(self, dataset_id: str) -> Dict[str, Any]:
        return self.registry.get_dataset_metadata(dataset_id)

    def validate_dataframe(self, df: pd.DataFrame, domain: str = "auto") -> Dict[str, Any]:
        schema_result = validate_schema(df, domain=domain)
        rule_result = validate_rules(df, domain=schema_result["domain"] or domain)
        metadata = infer_dataset_metadata(df, domain=schema_result["domain"])
        return {
            "domain": schema_result["domain"],
            "is_valid": schema_result["is_valid"] and rule_result["is_valid"],
            "schema_validation": schema_result,
            "rule_validation": rule_result,
            "metadata": metadata,
        }

    def check_readiness_for_registered(
        self,
        dataset_id: str,
        task: Optional[str] = None,
        target: Optional[str] = None,
        date_column: Optional[str] = None,
    ) -> Dict[str, Any]:
        entry = self.registry.get_entry(dataset_id)
        df = self.registry.load_dataset(dataset_id)
        return check_dataset_readiness(
            df,
            domain=entry.domain,
            task=task,
            target=target,
            date_column=date_column,
        )

    def run_pipeline_for_registered(
        self,
        dataset_id: str,
        config: Optional[PipelineConfig] = None,
        task: Optional[str] = None,
        target: Optional[str] = None,
        save_prepared: bool = False,
    ) -> Dict[str, Any]:
        entry = self.registry.get_entry(dataset_id)
        df = self.registry.load_dataset(dataset_id)
        prepared_df, report = run_domain_pipeline(
            df,
            domain=entry.domain,
            config=config,
            task=task,
            target=target,
        )
        saved_path: Optional[Path] = None
        if save_prepared:
            saved_path = self.storage.save_dataset(
                prepared_df,
                dataset_id=dataset_id,
                domain=entry.domain,
                stage="prepared",
            )
            self.storage.save_metadata(
                report["metadata_after"],
                dataset_id=dataset_id,
                domain=entry.domain,
                stage="prepared",
            )
        report["saved_path"] = str(saved_path) if saved_path else None
        report["preview_records"] = prepared_df.head(5).to_dict(orient="records")
        return report

    def run_pipeline_for_dataframe(
        self,
        df: pd.DataFrame,
        domain: str = "auto",
        config: Optional[PipelineConfig] = None,
        task: Optional[str] = None,
        target: Optional[str] = None,
    ) -> Dict[str, Any]:
        prepared_df, report = run_domain_pipeline(
            df,
            domain=domain,
            config=config,
            task=task,
            target=target,
        )
        report["preview_records"] = prepared_df.head(5).to_dict(orient="records")
        return report
