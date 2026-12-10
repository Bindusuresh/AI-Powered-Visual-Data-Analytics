"""
Dataset Registry Across Business Domains
========================================
Member 3 (Milestone 3): Discover, register, and load datasets across the four
business domains (retail, finance, supply_chain, inventory).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from modules.analytics.domain_analytics import DOMAIN_COLUMNS, detect_domain
from modules.dataset_management.dataset_metadata import (
    DOMAIN_SCHEMAS,
    get_supported_domains,
    infer_dataset_metadata,
)


REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class DatasetEntry:
    """Metadata record for a registered dataset."""

    dataset_id: str
    name: str
    domain: str
    path: str
    file_format: str
    is_builtin: bool = True
    description: str = ""
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def load_dataframe_from_path(file_path: Path | str) -> pd.DataFrame:
    """Load a CSV or Excel dataset from disk into a fresh DataFrame copy."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(path)
    elif suffix == ".xlsx":
        df = pd.read_excel(path, engine="openpyxl")
    elif suffix == ".xls":
        df = pd.read_excel(path, engine="xlrd")
    else:
        raise ValueError(f"Unsupported dataset format '{suffix}'. Supported: .csv, .xlsx, .xls")

    if df.empty:
        raise ValueError(f"Dataset '{path.name}' is empty.")
    return df


def resolve_domain(df: Optional[pd.DataFrame] = None, domain: Optional[str] = None) -> Optional[str]:
    """Resolve explicit domain or auto-detect it from DataFrame columns."""
    if domain and domain.strip().lower() != "auto":
        norm = domain.strip().lower()
        if norm not in DOMAIN_SCHEMAS:
            raise ValueError(
                f"Unknown domain '{domain}'. Supported domains: {get_supported_domains()}"
            )
        return norm
    if df is not None:
        return detect_domain(df)
    return None


class DatasetRegistry:
    """Central registry for managing datasets across all four business domains."""

    def __init__(self, repo_root: Optional[Path | str] = None):
        self.repo_root = Path(repo_root) if repo_root else REPO_ROOT
        self._entries: Dict[str, DatasetEntry] = {}
        self._discover_builtin_datasets()

    def _discover_builtin_datasets(self) -> None:
        """Register default datasets from datasets/<domain>/."""
        for domain, schema in DOMAIN_SCHEMAS.items():
            default_rel = schema["default_file"]
            default_path = self.repo_root / default_rel
            if default_path.exists():
                self._entries[domain] = DatasetEntry(
                    dataset_id=domain,
                    name=schema["display_name"],
                    domain=domain,
                    path=str(default_path),
                    file_format=default_path.suffix.lstrip(".").lower(),
                    is_builtin=True,
                    description=schema["description"],
                    tags=["builtin", domain],
                )

    def list_domains(self) -> List[Dict[str, Any]]:
        """Return summary metadata for all four supported business domains."""
        summaries = []
        for domain, schema in DOMAIN_SCHEMAS.items():
            entry = self._entries.get(domain)
            summaries.append({
                "domain": domain,
                "display_name": schema["display_name"],
                "description": schema["description"],
                "required_columns": list(schema["columns"].keys()),
                "signature_columns": sorted(DOMAIN_COLUMNS.get(domain, set())),
                "default_dataset_available": entry is not None,
                "default_dataset_path": entry.path if entry else None,
            })
        return summaries

    def register_dataset(
        self,
        dataset_id: str,
        file_path: Path | str,
        domain: str = "auto",
        name: Optional[str] = None,
        description: str = "",
        tags: Optional[List[str]] = None,
    ) -> DatasetEntry:
        """Register a CSV or Excel dataset in the catalog."""
        path = Path(file_path)
        df = load_dataframe_from_path(path)
        resolved = resolve_domain(df=df, domain=domain) or "custom"

        entry = DatasetEntry(
            dataset_id=dataset_id,
            name=name or path.stem,
            domain=resolved,
            path=str(path),
            file_format=path.suffix.lstrip(".").lower(),
            is_builtin=False,
            description=description,
            tags=tags or [resolved],
        )
        self._entries[dataset_id] = entry
        return entry

    def get_entry(self, dataset_id: str) -> DatasetEntry:
        """Fetch a registered dataset entry by ID or domain key."""
        key = dataset_id.strip()
        if key not in self._entries:
            raise KeyError(
                f"Dataset '{dataset_id}' is not registered. Available: {list(self._entries.keys())}"
            )
        return self._entries[key]

    def list_datasets(self, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """List registered datasets, optionally filtered by business domain."""
        norm_domain = domain.strip().lower() if domain else None
        entries = [
            e.to_dict()
            for e in self._entries.values()
            if norm_domain is None or e.domain == norm_domain
        ]
        return entries

    def load_dataset(self, dataset_id: str) -> pd.DataFrame:
        """Load the registered dataset as a DataFrame."""
        entry = self.get_entry(dataset_id)
        return load_dataframe_from_path(entry.path)

    def get_dataset_metadata(self, dataset_id: str) -> Dict[str, Any]:
        """Load a registered dataset and return its inferred metadata snapshot."""
        entry = self.get_entry(dataset_id)
        df = load_dataframe_from_path(entry.path)
        return infer_dataset_metadata(
            df,
            dataset_name=entry.name,
            domain=entry.domain,
            source_path=entry.path,
            stage="raw",
        )
