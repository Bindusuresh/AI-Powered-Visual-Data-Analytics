"""
Consistent Domain Preprocessing Pipelines
=========================================
Member 3 (Milestone 3): Orchestrates the existing Milestone 2 functions from
modules.preprocessing in a repeatable, domain-aware pipeline across all four
business domains (retail, finance, supply_chain, inventory).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

from modules.dataset_management.dataset_metadata import (
    compare_metadata,
    get_domain_schema,
    infer_dataset_metadata,
)
from modules.dataset_management.dataset_registry import resolve_domain
from modules.dataset_management.dataset_validation import (
    check_dataset_readiness,
    validate_rules,
    validate_schema,
)
from modules.preprocessing import (
    convert_column_type,
    detect_invalid_values,
    get_dataset_comparison,
    handle_invalid_values,
    impute_missing_values,
    remove_duplicates,
    remove_outliers_iqr,
    scale_features,
)


@dataclass
class PipelineConfig:
    """Configuration controlling how a dataset preprocessing pipeline runs."""

    remove_duplicates: bool = True
    parse_dates: bool = True
    impute_missing: bool = True
    numeric_imputation: str = "median"
    categorical_imputation: str = "mode"
    handle_invalid: bool = True
    invalid_strategy: str = "drop_rows"  # 'drop_rows', 'replace_with_nan', or 'flag'
    remove_outliers: bool = False
    outlier_iqr_multiplier: float = 1.5
    scale_method: Optional[str] = None  # None, 'standard', or 'minmax'
    exclude_scale_columns: List[str] = field(default_factory=list)


def _standardize_domain_types(
    df: pd.DataFrame,
    schema: Dict[str, Any],
    parse_dates: bool,
    operations_log: List[Dict[str, Any]],
) -> pd.DataFrame:
    """Convert date and numeric columns consistently using Milestone 2 convert_column_type."""
    current = df.copy()
    for col, spec in schema.get("columns", {}).items():
        if col not in current.columns:
            continue
        expected = spec["type"]
        if expected == "datetime" and parse_dates and not pd.api.types.is_datetime64_any_dtype(current[col]):
            current, report = convert_column_type(current, col, "datetime")
            operations_log.append({"step": "convert_datetime", "column": col, "report": report})
        elif expected == "numeric" and not pd.api.types.is_numeric_dtype(current[col]):
            current, report = convert_column_type(current, col, "numeric")
            operations_log.append({"step": "convert_numeric", "column": col, "report": report})
    return current


def _impute_by_column_type(
    df: pd.DataFrame,
    numeric_method: str,
    categorical_method: str,
    operations_log: List[Dict[str, Any]],
) -> pd.DataFrame:
    """Impute numeric and categorical columns separately using Milestone 2 impute_missing_values."""
    current = df.copy()
    numeric_cols = [
        c for c in current.select_dtypes(include="number").columns
        if not pd.api.types.is_bool_dtype(current[c]) and current[c].isna().any()
    ]
    categorical_cols = [
        c for c in current.columns
        if c not in numeric_cols and current[c].isna().any()
    ]

    if numeric_cols:
        current, num_report = impute_missing_values(current, numeric_cols, method=numeric_method)
        operations_log.append({
            "step": f"impute_numeric_{numeric_method}",
            "columns": numeric_cols,
            "report": num_report,
        })

    if categorical_cols:
        current, cat_report = impute_missing_values(current, categorical_cols, method=categorical_method)
        operations_log.append({
            "step": f"impute_categorical_{categorical_method}",
            "columns": categorical_cols,
            "report": cat_report,
        })

    return current


def _apply_domain_invalid_rules(
    df: pd.DataFrame,
    schema: Dict[str, Any],
    strategy: str,
    operations_log: List[Dict[str, Any]],
) -> pd.DataFrame:
    """Detect and handle invalid values using Milestone 2 detect/handle_invalid_values."""
    action_map = {
        "drop": "drop_rows",
        "drop_rows": "drop_rows",
        "nullify": "replace_with_nan",
        "replace_with_nan": "replace_with_nan",
        "flag": "flag",
    }
    action = action_map.get(strategy.strip().lower(), strategy)

    current = df.copy()
    for col, spec in schema.get("columns", {}).items():
        if col not in current.columns:
            continue
        min_val = spec.get("min")
        max_val = spec.get("max")
        allowed = spec.get("allowed_values")
        if min_val is None and max_val is None and allowed is None:
            continue
        allow_negative = False if (min_val is not None and min_val >= 0) else True
        detection = detect_invalid_values(
            current,
            column=col,
            allow_negative=allow_negative,
            min_val=min_val,
            max_val=max_val,
            allowed_categories=allowed,
        )
        invalid_indices = list(detection["invalid_indices"])
        if allowed is not None and pd.api.types.is_numeric_dtype(current[col]):
            extra_bad = current.index[current[col].notna() & ~current[col].isin(allowed)].tolist()
            invalid_indices = list(dict.fromkeys(invalid_indices + extra_bad))

        if invalid_indices:
            current, count = handle_invalid_values(
                current,
                column=col,
                invalid_indices=invalid_indices,
                action=action,
            )
            if count > 0:
                operations_log.append({
                    "step": "handle_invalid_values",
                    "column": col,
                    "action": action,
                    "affected_rows": count,
                })
    return current


def run_domain_pipeline(
    df: pd.DataFrame,
    domain: Optional[str] = "auto",
    config: Optional[PipelineConfig] = None,
    task: Optional[str] = None,
    target: Optional[str] = None,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Execute a consistent, repeatable preprocessing pipeline across any of the
    four business domains and return (prepared_df, pipeline_report).
    """
    if df is None or df.empty:
        raise ValueError("Input DataFrame is empty or None.")

    cfg = config or PipelineConfig()
    original_df = df.copy()
    resolved_domain = resolve_domain(df=original_df, domain=domain)
    schema = get_domain_schema(resolved_domain) if resolved_domain else {"columns": {}, "id_columns": [], "target_candidates": []}

    metadata_before = infer_dataset_metadata(original_df, domain=resolved_domain, stage="raw")
    readiness_before = check_dataset_readiness(original_df, domain=resolved_domain or "auto", task=task, target=target)

    operations_log: List[Dict[str, Any]] = []
    current = original_df.copy()

    # 1. Standardize column data types
    current = _standardize_domain_types(current, schema, cfg.parse_dates, operations_log)

    # 2. Remove exact duplicates
    if cfg.remove_duplicates:
        current, dup_removed = remove_duplicates(current)
        if dup_removed > 0:
            operations_log.append({"step": "remove_duplicates", "removed_rows": dup_removed})

    # 3. Handle domain invalid values before imputation if strategy is drop/nullify
    if cfg.handle_invalid and schema.get("columns"):
        current = _apply_domain_invalid_rules(current, schema, cfg.invalid_strategy, operations_log)

    # 4. Impute remaining missing values
    if cfg.impute_missing:
        current = _impute_by_column_type(
            current,
            numeric_method=cfg.numeric_imputation,
            categorical_method=cfg.categorical_imputation,
            operations_log=operations_log,
        )

    # 5. Optional IQR outlier pruning (never drops target/ID columns implicitly; scales only safe features)
    if cfg.remove_outliers:
        protected = set(schema.get("id_columns", []))
        if target:
            protected.add(target)
        outlier_cols = [
            c for c in current.select_dtypes(include="number").columns
            if not pd.api.types.is_bool_dtype(current[c]) and c not in protected
        ]
        if outlier_cols:
            current, outliers_removed = remove_outliers_iqr(
                current,
                columns=outlier_cols,
                multiplier=cfg.outlier_iqr_multiplier,
            )
            if outliers_removed > 0:
                operations_log.append({
                    "step": "remove_outliers_iqr",
                    "columns": outlier_cols,
                    "removed_rows": outliers_removed,
                })

    # 6. Optional feature scaling (excludes IDs, binary flags, and target by default)
    scaler_obj = None
    if cfg.scale_method:
        excluded = set(schema.get("id_columns", [])) | set(cfg.exclude_scale_columns)
        if target:
            excluded.add(target)
        for col, spec in schema.get("columns", {}).items():
            if spec.get("allowed_values") == [0, 1]:
                excluded.add(col)

        scale_cols = [
            c for c in current.select_dtypes(include="number").columns
            if not pd.api.types.is_bool_dtype(current[c]) and c not in excluded
        ]
        if scale_cols:
            current, scaler_obj, scale_report = scale_features(
                current,
                columns=scale_cols,
                method=cfg.scale_method,
            )
            operations_log.append({
                "step": f"scale_features_{cfg.scale_method}",
                "columns": scale_cols,
                "report": scale_report,
            })

    current = current.reset_index(drop=True)
    metadata_after = infer_dataset_metadata(current, domain=resolved_domain, stage="prepared")
    readiness_after = check_dataset_readiness(current, domain=resolved_domain or "auto", task=task, target=target)
    audit = get_dataset_comparison(original_df, current, operations_log=operations_log)

    report = {
        "domain": resolved_domain,
        "schema_validation": validate_schema(current, domain=resolved_domain or "auto"),
        "rule_validation": validate_rules(current, domain=resolved_domain or "auto"),
        "metadata_before": metadata_before,
        "metadata_after": metadata_after,
        "metadata_diff": compare_metadata(metadata_before, metadata_after),
        "readiness_before": readiness_before,
        "readiness_after": readiness_after,
        "audit": audit,
        "scaler_fitted": scaler_obj is not None,
    }
    return current, report
