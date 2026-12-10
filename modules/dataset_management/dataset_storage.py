"""
Dataset Storage Management
==========================
Member 3 (Milestone 3): Persist and load prepared datasets and JSON metadata
without mutating original source datasets.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd


DEFAULT_STORAGE_ROOT = Path(__file__).resolve().parents[2] / "datasets" / "prepared"


class DatasetStorage:
    """Manages reading/writing prepared datasets and metadata snapshots."""

    def __init__(self, storage_root: Optional[Path | str] = None):
        self.storage_root = Path(storage_root) if storage_root else DEFAULT_STORAGE_ROOT

    def _dataset_dir(self, domain: str, dataset_id: str) -> Path:
        safe_domain = (domain or "general").strip().lower()
        safe_id = dataset_id.strip()
        return self.storage_root / safe_domain / safe_id

    def save_dataset(
        self,
        df: pd.DataFrame,
        dataset_id: str,
        domain: str = "general",
        stage: str = "prepared",
        file_format: str = "csv",
    ) -> Path:
        """Save a DataFrame copy to managed storage and return its path."""
        if df is None:
            raise ValueError("Cannot save None DataFrame.")

        fmt = file_format.strip().lower()
        if fmt not in ("csv", "xlsx"):
            raise ValueError(f"Unsupported storage format '{file_format}'. Use 'csv' or 'xlsx'.")

        target_dir = self._dataset_dir(domain, dataset_id)
        target_dir.mkdir(parents=True, exist_ok=True)
        out_path = target_dir / f"{dataset_id}_{stage}.{fmt}"

        if fmt == "csv":
            df.to_csv(out_path, index=False)
        else:
            df.to_excel(out_path, index=False, engine="openpyxl")
        return out_path

    def load_dataset(
        self,
        dataset_id: str,
        domain: str = "general",
        stage: str = "prepared",
        file_format: str = "csv",
    ) -> pd.DataFrame:
        """Load a stored dataset from managed storage."""
        fmt = file_format.strip().lower()
        path = self._dataset_dir(domain, dataset_id) / f"{dataset_id}_{stage}.{fmt}"
        if not path.exists():
            raise FileNotFoundError(f"Stored dataset not found: {path}")
        if fmt == "csv":
            return pd.read_csv(path)
        return pd.read_excel(path, engine="openpyxl")

    def save_metadata(
        self,
        metadata: Dict[str, Any],
        dataset_id: str,
        domain: str = "general",
        stage: str = "prepared",
    ) -> Path:
        """Persist dataset metadata or validation/readiness reports as JSON."""
        target_dir = self._dataset_dir(domain, dataset_id)
        target_dir.mkdir(parents=True, exist_ok=True)
        out_path = target_dir / f"{dataset_id}_{stage}_metadata.json"
        out_path.write_text(json.dumps(metadata, indent=2, default=str), encoding="utf-8")
        return out_path

    def load_metadata(
        self,
        dataset_id: str,
        domain: str = "general",
        stage: str = "prepared",
    ) -> Dict[str, Any]:
        """Load stored dataset metadata JSON."""
        path = self._dataset_dir(domain, dataset_id) / f"{dataset_id}_{stage}_metadata.json"
        if not path.exists():
            raise FileNotFoundError(f"Stored metadata not found: {path}")
        return json.loads(path.read_text(encoding="utf-8"))

    def list_stored_artifacts(self, domain: Optional[str] = None) -> List[Dict[str, str]]:
        """List saved dataset files under managed storage."""
        if not self.storage_root.exists():
            return []
        search_root = self.storage_root / domain.lower() if domain else self.storage_root
        if not search_root.exists():
            return []

        artifacts: List[Dict[str, str]] = []
        for file_path in sorted(search_root.rglob("*")):
            if file_path.is_file():
                rel = file_path.relative_to(self.storage_root)
                parts = rel.parts
                artifacts.append({
                    "domain": parts[0] if len(parts) > 0 else "general",
                    "dataset_id": parts[1] if len(parts) > 1 else file_path.stem,
                    "filename": file_path.name,
                    "path": str(file_path),
                })
        return artifacts
