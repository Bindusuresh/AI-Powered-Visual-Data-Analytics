"""
Dataset Validation Rules and Workflow Readiness Checks
====================================================
Member 3 (Milestone 3):
- Validate dataset schemas and domain business rules across all 4 domains.
- Check dataset readiness for analytics and AI/ML workflows.
Reuses Milestone 2 detection functions from modules.preprocessing.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from modules.analytics.domain_analytics import detect_domain
from modules.dataset_management.dataset_metadata import (
    DOMAIN_SCHEMAS,
    get_domain_schema,
    infer_logical_type,
)
from modules.preprocessing import (
    detect_duplicates,
    detect_invalid_values,
    detect_missing_values,
)


def _is_compatible_type(series: pd.Series, expected_type: str) -> bool:
    """Check whether a Series matches or can be safely parsed as expected_type."""
    non_null = series.dropna()
    if expected_type == "numeric":
        return bool(pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series))
    if expected_type == "integer":
        if pd.api.types.is_integer_dtype(series):
            return True
        if pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series):
            return bool(non_null.empty or ((non_null % 1) == 0).all())
        return False
    if expected_type == "datetime":
        if pd.api.types.is_datetime64_any_dtype(series):
            return True
        if non_null.empty:
            return True
        parsed = pd.to_datetime(non_null, errors="coerce")
        return bool(parsed.notna().all())
    if expected_type == "boolean":
        if pd.api.types.is_bool_dtype(series):
            return True
        normalized = {str(v).strip().lower() for v in non_null.unique()}
        return normalized.issubset({"true", "false", "0", "1", "yes", "no"})
    if expected_type == "string":
        return bool(
            pd.api.types.is_string_dtype(series)
            or pd.api.types.is_object_dtype(series)
            or isinstance(series.dtype, pd.CategoricalDtype)
        )
    return True


def _resolve_domain_for_validation(df: pd.DataFrame, domain: Optional[str]) -> Optional[str]:
    if domain and domain.strip().lower() != "auto":
        norm = domain.strip().lower()
        get_domain_schema(norm)
        return norm
    return detect_domain(df) if df is not None and not df.empty else None


def validate_schema(df: pd.DataFrame, domain: Optional[str] = "auto") -> Dict[str, Any]:
    """
    Validate a DataFrame against its expected business domain schema.
    """
    if df is None or df.empty:
        return {
            "is_valid": False,
            "domain": None,
            "missing_columns": [],
            "extra_columns": [],
            "type_mismatches": [],
            "errors": ["Dataset is empty or None."],
            "warnings": [],
        }

    resolved_domain = _resolve_domain_for_validation(df, domain)
    if resolved_domain is None:
        return {
            "is_valid": False,
            "domain": None,
            "missing_columns": [],
            "extra_columns": [str(c) for c in df.columns],
            "type_mismatches": [],
            "errors": [
                "Could not identify a supported business domain "
                f"({list(DOMAIN_SCHEMAS.keys())}) from dataset columns."
            ],
            "warnings": [],
        }

    schema = get_domain_schema(resolved_domain)
    expected_cols = schema["columns"]
    actual_cols = {str(c) for c in df.columns}

    missing_columns = [
        col for col, spec in expected_cols.items()
        if spec.get("required", True) and col not in actual_cols
    ]
    extra_columns = sorted(actual_cols - set(expected_cols.keys()))
    type_mismatches: List[Dict[str, str]] = []

    for col, spec in expected_cols.items():
        if col not in df.columns:
            continue
        expected_type = spec["type"]
        if not _is_compatible_type(df[col], expected_type):
            type_mismatches.append({
                "column": col,
                "expected_type": expected_type,
                "actual_dtype": str(df[col].dtype),
                "actual_logical_type": infer_logical_type(df[col]),
            })

    errors: List[str] = []
    warnings: List[str] = []
    if missing_columns:
        errors.append(f"Missing required {resolved_domain} columns: {missing_columns}")
    for mismatch in type_mismatches:
        errors.append(
            f"Column '{mismatch['column']}' expects '{mismatch['expected_type']}', "
            f"found '{mismatch['actual_dtype']}'."
        )
    if extra_columns:
        warnings.append(f"Dataset contains extra columns not in base {resolved_domain} schema: {extra_columns}")

    return {
        "is_valid": len(errors) == 0,
        "domain": resolved_domain,
        "missing_columns": missing_columns,
        "extra_columns": extra_columns,
        "type_mismatches": type_mismatches,
        "errors": errors,
        "warnings": warnings,
    }


def validate_rules(
    df: pd.DataFrame,
    domain: Optional[str] = "auto",
    custom_rules: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Validate domain business rules, nulls, uniqueness, ranges, and duplicates.
    """
    if df is None or df.empty:
        return {
            "is_valid": False,
            "domain": None,
            "errors": ["Dataset is empty or None."],
            "warnings": [],
            "column_violations": {},
            "duplicate_count": 0,
            "total_missing": 0,
        }

    resolved_domain = _resolve_domain_for_validation(df, domain)
    schema = get_domain_schema(resolved_domain) if resolved_domain else {"columns": {}}
    rules_map: Dict[str, Dict[str, Any]] = {
        col: dict(spec) for col, spec in schema.get("columns", {}).items()
    }
    if custom_rules:
        for col, spec in custom_rules.items():
            rules_map.setdefault(col, {}).update(spec)

    missing_report = detect_missing_values(df)
    dup_report = detect_duplicates(df)

    errors: List[str] = []
    warnings: List[str] = []
    column_violations: Dict[str, List[str]] = {}

    for col, spec in rules_map.items():
        if col not in df.columns:
            continue

        col_issues: List[str] = []
        null_count = int(df[col].isna().sum())
        if not spec.get("nullable", True) and null_count > 0:
            msg = f"Column '{col}' has {null_count} missing value(s) but nullable=False."
            col_issues.append(msg)
            errors.append(msg)

        if spec.get("unique", False):
            non_null = df[col].dropna()
            dup_ids = int(non_null.duplicated().sum())
            if dup_ids > 0:
                msg = f"Identifier column '{col}' has {dup_ids} duplicate value(s)."
                col_issues.append(msg)
                errors.append(msg)

        min_val = spec.get("min")
        max_val = spec.get("max")
        allowed = spec.get("allowed_values")
        if min_val is not None or max_val is not None or allowed is not None:
            allow_negative = False if (min_val is not None and min_val >= 0) else True
            invalid_res = detect_invalid_values(
                df,
                column=col,
                allow_negative=allow_negative,
                min_val=min_val,
                max_val=max_val,
                allowed_categories=allowed,
            )
            bad_count = invalid_res["invalid_count"]
            if allowed is not None and pd.api.types.is_numeric_dtype(df[col]):
                non_null = df[col].dropna()
                disallowed = int((~non_null.isin(allowed)).sum())
                bad_count = max(bad_count, disallowed)
            if bad_count > 0:
                msg = f"Column '{col}' has {bad_count} rule violation(s)."
                col_issues.append(msg)
                errors.append(msg)

        if col_issues:
            column_violations[col] = col_issues

    # Supply-chain date ordering check
    if resolved_domain == "supply_chain" and {"Order_Date", "Delivery_Date"} <= set(df.columns):
        order_dt = pd.to_datetime(df["Order_Date"], errors="coerce")
        delivery_dt = pd.to_datetime(df["Delivery_Date"], errors="coerce")
        valid_pairs = order_dt.notna() & delivery_dt.notna()
        bad_dates = int((delivery_dt[valid_pairs] < order_dt[valid_pairs]).sum())
        if bad_dates > 0:
            msg = f"{bad_dates} shipment(s) have Delivery_Date earlier than Order_Date."
            column_violations.setdefault("Delivery_Date", []).append(msg)
            errors.append(msg)

    dup_count = dup_report["duplicate_count"]
    if dup_count > 0:
        warnings.append(f"Dataset contains {dup_count} duplicate row(s).")

    return {
        "is_valid": len(errors) == 0,
        "domain": resolved_domain,
        "errors": errors,
        "warnings": warnings,
        "column_violations": column_violations,
        "duplicate_count": dup_count,
        "total_missing": missing_report["total_missing"],
    }


def check_analytics_readiness(
    df: pd.DataFrame,
    domain: Optional[str] = "auto",
    min_rows: int = 5,
    max_missing_pct: float = 5.0,
) -> Dict[str, Any]:
    """
    Evaluate whether a dataset is ready for KPI analytics, profiling, and charts.
    """
    blocking_issues: List[str] = []
    warnings: List[str] = []

    if df is None or df.empty:
        return {
            "ready": False,
            "domain": None,
            "blocking_issues": ["Dataset is empty or None."],
            "warnings": [],
            "metrics": {"rows": 0, "columns": 0, "missing_pct": 100.0, "duplicate_rows": 0},
        }

    schema_res = validate_schema(df, domain=domain)
    resolved_domain = schema_res["domain"]
    missing_res = detect_missing_values(df)
    dup_res = detect_duplicates(df)

    rows, cols = df.shape
    numeric_cols = [
        c for c in df.select_dtypes(include="number").columns
        if not pd.api.types.is_bool_dtype(df[c])
    ]

    if rows < min_rows:
        blocking_issues.append(f"Need at least {min_rows} rows for reliable analytics (found {rows}).")
    if not numeric_cols:
        blocking_issues.append("At least one numeric column is required for KPI and statistical analytics.")
    if domain and domain != "auto" and not schema_res["is_valid"]:
        blocking_issues.extend(schema_res["errors"])
    elif schema_res["type_mismatches"]:
        blocking_issues.extend(schema_res["errors"])

    if missing_res["overall_missing_pct"] > max_missing_pct:
        blocking_issues.append(
            f"Overall missing data ({missing_res['overall_missing_pct']}%) exceeds "
            f"analytics threshold ({max_missing_pct}%)."
        )
    elif missing_res["total_missing"] > 0:
        warnings.append(
            f"Dataset has {missing_res['total_missing']} missing cell(s); imputation is recommended."
        )

    if dup_res["duplicate_count"] > 0:
        warnings.append(
            f"Dataset has {dup_res['duplicate_count']} duplicate row(s); deduplication is recommended."
        )

    return {
        "ready": len(blocking_issues) == 0,
        "domain": resolved_domain,
        "blocking_issues": blocking_issues,
        "warnings": warnings,
        "metrics": {
            "rows": int(rows),
            "columns": int(cols),
            "numeric_columns": len(numeric_cols),
            "missing_pct": missing_res["overall_missing_pct"],
            "total_missing": missing_res["total_missing"],
            "duplicate_rows": dup_res["duplicate_count"],
        },
    }


def _check_modeling_columns(
    df: pd.DataFrame,
    cols_to_check: List[str],
    id_columns: List[str],
    blocking_issues: List[str],
    warnings: List[str],
) -> None:
    missing_cols = [c for c in cols_to_check if c not in df.columns]
    if missing_cols:
        blocking_issues.append(f"Selected modeling columns not found: {missing_cols}")
        return

    nan_counts = {c: int(df[c].isna().sum()) for c in cols_to_check if df[c].isna().sum() > 0}
    if nan_counts:
        blocking_issues.append(
            f"Modeling columns contain missing values that must be cleaned first: {nan_counts}"
        )

    leakage_ids = [c for c in cols_to_check if c in id_columns]
    if leakage_ids:
        warnings.append(
            f"Identifier column(s) {leakage_ids} included in features; exclude IDs to avoid data leakage."
        )


def check_ai_readiness(
    df: pd.DataFrame,
    task: Optional[str] = None,
    target: Optional[str] = None,
    features: Optional[List[str]] = None,
    date_column: Optional[str] = None,
    domain: Optional[str] = "auto",
    min_rows: int = 20,
) -> Dict[str, Any]:
    """
    Evaluate whether a dataset is ready for AI / Machine Learning workflows
    (classification, regression, clustering, forecasting).
    """
    blocking_issues: List[str] = []
    warnings: List[str] = []

    if df is None or df.empty:
        return {
            "ready": False,
            "task": task,
            "domain": None,
            "blocking_issues": ["Dataset is empty or None."],
            "warnings": [],
        }

    resolved_domain = _resolve_domain_for_validation(df, domain)
    schema = get_domain_schema(resolved_domain) if resolved_domain else {}
    id_cols = schema.get("id_columns", [])

    rows = len(df)
    norm_task = task.strip().lower() if task else None
    effective_min_rows = 10 if norm_task == "forecasting" else min_rows

    if rows < effective_min_rows:
        blocking_issues.append(
            f"Dataset has {rows} rows; at least {effective_min_rows} rows are recommended for AI/ML workflows."
        )

    dup_count = int(df.duplicated().sum())
    if dup_count > 0:
        warnings.append(f"{dup_count} duplicate row(s) detected; remove duplicates before train/test split.")

    numeric_cols = [
        c for c in df.select_dtypes(include="number").columns
        if not pd.api.types.is_bool_dtype(df[c])
    ]

    if norm_task is None:
        total_missing = int(df.isna().sum().sum())
        if total_missing > 0:
            blocking_issues.append(
                f"Dataset has {total_missing} missing value(s); run preprocessing before AI/ML training."
            )
        if not numeric_cols:
            blocking_issues.append("At least one numeric column is required for AI/ML workflows.")
    elif norm_task in ("classification", "regression"):
        if not target or target not in df.columns:
            blocking_issues.append(f"Target column '{target}' is required and must exist in dataset.")
        else:
            feature_cols = features if features is not None else [
                c for c in df.columns if c != target and c not in id_cols
            ]
            if not feature_cols:
                blocking_issues.append("At least one feature column is required.")
            _check_modeling_columns(df, [target] + list(feature_cols), id_cols, blocking_issues, warnings)

            if norm_task == "classification":
                counts = df[target].dropna().value_counts()
                if len(counts) < 2:
                    blocking_issues.append(f"Classification target '{target}' needs at least 2 classes.")
                elif int(counts.min()) < 2:
                    blocking_issues.append(
                        f"Classification target '{target}' has a class with fewer than 2 samples "
                        "(cannot perform stratified train/test split)."
                    )
                elif len(counts) >= 2 and (counts.max() / max(counts.min(), 1)) >= 10:
                    warnings.append(
                        f"Class imbalance detected in '{target}' ({counts.to_dict()}); use class_weight='balanced'."
                    )
            else:
                if not pd.api.types.is_numeric_dtype(df[target]):
                    blocking_issues.append(f"Regression target '{target}' must be numeric.")
                elif float(df[target].dropna().std() or 0.0) == 0.0:
                    blocking_issues.append(f"Regression target '{target}' has zero variance.")

    elif norm_task == "clustering":
        feature_cols = features if features is not None else [c for c in numeric_cols if c not in id_cols]
        if len(feature_cols) < 2:
            blocking_issues.append("Clustering requires at least 2 numeric feature columns.")
        _check_modeling_columns(df, list(feature_cols), id_cols, blocking_issues, warnings)
        for col in feature_cols:
            if col in df.columns and not pd.api.types.is_numeric_dtype(df[col]):
                blocking_issues.append(f"Clustering feature '{col}' must be numeric.")
            elif col in df.columns and float(df[col].dropna().std() or 0.0) == 0.0:
                warnings.append(f"Clustering feature '{col}' has constant values (zero variance).")

    elif norm_task == "forecasting":
        d_col = date_column or (schema.get("date_columns") or [None])[0]
        if not d_col or d_col not in df.columns:
            blocking_issues.append(f"Forecasting requires a valid date column (got '{d_col}').")
        elif not _is_compatible_type(df[d_col], "datetime"):
            blocking_issues.append(f"Date column '{d_col}' cannot be parsed as datetime.")
        else:
            unique_periods = int(pd.to_datetime(df[d_col], errors="coerce").dropna().nunique())
            if unique_periods < 6:
                blocking_issues.append(
                    f"Forecasting needs at least 6 distinct time periods (found {unique_periods})."
                )
        if not target or target not in df.columns:
            blocking_issues.append(f"Forecasting target column '{target}' is required.")
        else:
            _check_modeling_columns(df, [target], id_cols, blocking_issues, warnings)
            if not pd.api.types.is_numeric_dtype(df[target]):
                blocking_issues.append(f"Forecasting target '{target}' must be numeric.")
    else:
        blocking_issues.append(
            f"Unsupported ML task '{task}'. Expected classification, regression, clustering, or forecasting."
        )

    return {
        "ready": len(blocking_issues) == 0,
        "task": norm_task,
        "domain": resolved_domain,
        "blocking_issues": blocking_issues,
        "warnings": warnings,
    }


def check_dataset_readiness(
    df: pd.DataFrame,
    domain: Optional[str] = "auto",
    task: Optional[str] = None,
    target: Optional[str] = None,
    features: Optional[List[str]] = None,
    date_column: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Comprehensive dataset readiness assessment combining schema validation,
    business rules, analytics readiness, and AI/ML readiness.
    """
    schema_res = validate_schema(df, domain=domain)
    rule_res = validate_rules(df, domain=schema_res["domain"] or domain)
    analytics_res = check_analytics_readiness(df, domain=schema_res["domain"] or domain)
    ai_res = check_ai_readiness(
        df,
        task=task,
        target=target,
        features=features,
        date_column=date_column,
        domain=schema_res["domain"] or domain,
    )

    blocking = list(dict.fromkeys(
        schema_res["errors"]
        + rule_res["errors"]
        + analytics_res["blocking_issues"]
        + ai_res["blocking_issues"]
    ))
    warnings = list(dict.fromkeys(
        schema_res["warnings"]
        + rule_res["warnings"]
        + analytics_res["warnings"]
        + ai_res["warnings"]
    ))

    # Score out of 100 based on schema, rules, analytics, and AI checks
    score = 100
    if not schema_res["is_valid"]:
        score -= 30
    if not rule_res["is_valid"]:
        score -= 25
    if not analytics_res["ready"]:
        score -= 20
    if not ai_res["ready"]:
        score -= 20
    score -= min(len(warnings) * 5, 15)
    score = max(0, score)

    overall_ready = (
        schema_res["is_valid"]
        and rule_res["is_valid"]
        and analytics_res["ready"]
        and ai_res["ready"]
    )
    if overall_ready:
        status = "ready"
    elif schema_res["is_valid"] and (rule_res["total_missing"] > 0 or rule_res["duplicate_count"] > 0 or not ai_res["ready"]):
        status = "needs_cleaning"
    else:
        status = "not_ready"

    recommended_actions: List[str] = []
    if rule_res["duplicate_count"] > 0:
        recommended_actions.append("Remove duplicate rows using the preprocessing pipeline.")
    if rule_res["total_missing"] > 0:
        recommended_actions.append("Impute missing values (median for numeric, mode for categorical).")
    if rule_res["column_violations"]:
        recommended_actions.append("Resolve invalid or out-of-range values flagged by domain validation rules.")
    if not ai_res["ready"] and ai_res["blocking_issues"]:
        recommended_actions.append("Address AI/ML readiness blockers before model training.")

    return {
        "domain": schema_res["domain"],
        "overall_ready": overall_ready,
        "analytics_ready": analytics_res["ready"] and schema_res["is_valid"],
        "ai_ready": ai_res["ready"] and schema_res["is_valid"] and rule_res["is_valid"],
        "readiness_score": score,
        "status": status,
        "blocking_issues": blocking,
        "warnings": warnings,
        "recommended_actions": recommended_actions,
        "schema_validation": schema_res,
        "rule_validation": rule_res,
        "analytics_readiness": analytics_res,
        "ai_readiness": ai_res,
    }
