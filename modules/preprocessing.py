"""
Data Cleaning and Preprocessing Module
======================================
AI-Powered Visual Data Analytics and Business Intelligence Platform
Member 3: Data Cleaning and Preprocessing

This module provides independent, dynamic, and reusable data preprocessing
functions for tabular datasets (CSV / Excel). It includes:
- Missing value detection and imputation (Mean, Median, Mode, Scikit-learn SimpleImputer)
- Duplicate record detection and removal
- Safe data type correction and validation
- Configurable invalid value detection and handling
- Outlier detection and selective removal using the IQR (Interquartile Range) method
- Feature scaling (StandardScaler, MinMaxScaler) with ML data leakage prevention guidelines
- Dataset comparison and audit logging

All functions strictly preserve input immutability by operating on copies.
"""

from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import MinMaxScaler, StandardScaler


# ============================================================================
# A. MISSING VALUE DETECTION
# ============================================================================

def detect_missing_values(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Detect missing values across all columns of a DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Input dataset to inspect.

    Returns
    -------
    Dict[str, Any]
        Dictionary containing:
        - 'summary_df': DataFrame with columns ['column', 'missing_count', 'missing_percentage', 'data_type']
        - 'columns_with_missing': List of column names with at least one missing value
        - 'complete_columns': List of column names with zero missing values
        - 'total_cells': Total number of cells in the DataFrame
        - 'total_missing': Total count of missing cells
        - 'overall_missing_pct': Percentage of missing cells across the entire dataset
    """
    if df is None or df.empty:
        empty_summary = pd.DataFrame(columns=["column", "missing_count", "missing_percentage", "data_type"])
        return {
            "summary_df": empty_summary,
            "columns_with_missing": [],
            "complete_columns": [],
            "total_cells": 0,
            "total_missing": 0,
            "overall_missing_pct": 0.0,
        }

    total_cells = int(df.size)
    missing_series = df.isna().sum()
    total_missing = int(missing_series.sum())
    overall_missing_pct = round((total_missing / total_cells * 100), 2) if total_cells > 0 else 0.0

    summary_records = []
    for col in df.columns:
        m_count = int(missing_series[col])
        m_pct = round((m_count / len(df) * 100), 2) if len(df) > 0 else 0.0
        summary_records.append({
            "column": str(col),
            "missing_count": m_count,
            "missing_percentage": m_pct,
            "data_type": str(df[col].dtype),
        })

    summary_df = pd.DataFrame(summary_records).sort_values(by="missing_count", ascending=False).reset_index(drop=True)
    cols_with_missing = summary_df[summary_df["missing_count"] > 0]["column"].tolist()
    complete_cols = summary_df[summary_df["missing_count"] == 0]["column"].tolist()

    return {
        "summary_df": summary_df,
        "columns_with_missing": cols_with_missing,
        "complete_columns": complete_cols,
        "total_cells": total_cells,
        "total_missing": total_missing,
        "overall_missing_pct": overall_missing_pct,
    }


# ============================================================================
# B. MISSING VALUE IMPUTATION
# ============================================================================

def impute_missing_values(
    df: pd.DataFrame,
    columns: List[str],
    method: str = "mean",
    fill_value: Optional[Any] = None,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Impute missing values using Mean, Median, Mode, or Constant filling.

    Uses Scikit-learn's SimpleImputer where appropriate.
    Strictly preserves the original dataset by returning a modified copy.

    Parameters
    ----------
    df : pd.DataFrame
        The source DataFrame.
    columns : List[str]
        List of column names to impute.
    method : str, default 'mean'
        Imputation method: 'mean', 'median', 'mode', or 'constant'.
    fill_value : Optional[Any], default None
        Value to fill when method is 'constant'.

    Returns
    -------
    Tuple[pd.DataFrame, Dict[str, Any]]
        - pd.DataFrame: Copy of DataFrame with imputed columns.
        - Dict[str, Any]: Report detailing imputed columns, counts, and warnings.

    Raises
    ------
    ValueError
        If an invalid method is specified, or mean/median is requested on non-numeric columns.
    """
    if df is None or df.empty:
        return (df.copy() if df is not None else pd.DataFrame()), {
            "imputed_columns": [],
            "method": method,
            "values_imputed_count": 0,
            "warnings": ["DataFrame is empty or None."],
        }

    valid_methods = ["mean", "median", "mode", "constant"]
    norm_method = method.strip().lower()
    if norm_method not in valid_methods:
        raise ValueError(f"Invalid imputation method '{method}'. Supported methods: {valid_methods}")

    df_out = df.copy()
    imputed_cols = []
    total_imputed_values = 0
    warnings = []

    # Filter columns to only those present in df
    target_cols = [c for c in columns if c in df_out.columns]
    missing_in_df = [c for c in columns if c not in df_out.columns]
    if missing_in_df:
        warnings.append(f"Columns not found in dataset: {missing_in_df}")

    for col in target_cols:
        col_missing = int(df_out[col].isna().sum())
        if col_missing == 0:
            continue

        # Handle column with 100% missing values
        if col_missing == len(df_out):
            warnings.append(f"Column '{col}' is entirely empty (100% missing). Imputation skipped to avoid invalid data.")
            continue

        is_numeric = pd.api.types.is_numeric_dtype(df_out[col])

        if norm_method in ["mean", "median"]:
            if not is_numeric:
                raise ValueError(
                    f"Method '{norm_method}' can only be applied to numerical columns. "
                    f"Column '{col}' has data type '{df_out[col].dtype}'."
                )
            strategy = "mean" if norm_method == "mean" else "median"
            imputer = SimpleImputer(strategy=strategy)
            # Scikit-learn SimpleImputer expects 2D array
            col_2d = df_out[[col]].to_numpy()
            imputed_array = imputer.fit_transform(col_2d)
            df_out[col] = imputed_array.ravel()
            imputed_cols.append(col)
            total_imputed_values += col_missing

        elif norm_method == "mode":
            # Mode works for both numerical and categorical columns
            mode_vals = df_out[col].mode(dropna=True)
            if mode_vals.empty:
                warnings.append(f"Column '{col}' has no valid mode. Imputation skipped.")
                continue

            try:
                # Use Scikit-learn SimpleImputer with NaN normalization for object/string columns
                imputer = SimpleImputer(strategy="most_frequent")
                # Normalize missing representations (None, pd.NA) to np.nan so SimpleImputer detects them
                col_obj = df_out[[col]].copy()
                col_obj[col_obj.isna()] = np.nan
                imputed_array = imputer.fit_transform(col_obj.to_numpy())
                df_out[col] = imputed_array.ravel()
            except Exception:
                # Direct fallback to pandas mode fillna
                df_out[col] = df_out[col].fillna(mode_vals.iloc[0])

            # Ensure complete imputation if object casting created any residual nulls
            if df_out[col].isna().any():
                df_out[col] = df_out[col].fillna(mode_vals.iloc[0])

            imputed_cols.append(col)
            total_imputed_values += col_missing

        elif norm_method == "constant":
            if fill_value is None:
                raise ValueError("A valid 'fill_value' must be provided when using constant imputation.")
            df_out[col] = df_out[col].fillna(fill_value)
            imputed_cols.append(col)
            total_imputed_values += col_missing

    report = {
        "imputed_columns": imputed_cols,
        "method": norm_method,
        "values_imputed_count": total_imputed_values,
        "warnings": warnings,
    }
    return df_out, report


# ============================================================================
# C. DUPLICATE DETECTION AND REMOVAL
# ============================================================================

def detect_duplicates(
    df: pd.DataFrame,
    subset: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Detect duplicate rows in a DataFrame.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.
    subset : Optional[List[str]], default None
        Subset of columns to evaluate for duplicates. If None, considers all columns.

    Returns
    -------
    Dict[str, Any]
        Dictionary containing:
        - 'duplicate_count': Total number of duplicate rows (excluding the first occurrence)
        - 'duplicate_percentage': Percentage of duplicate rows in the dataset
        - 'duplicate_records': DataFrame containing all duplicate rows for user inspection
    """
    if df is None or df.empty:
        return {
            "duplicate_count": 0,
            "duplicate_percentage": 0.0,
            "duplicate_records": pd.DataFrame(),
        }

    # Validate subset
    valid_subset = [c for c in subset if c in df.columns] if subset else None

    # duplicated(keep=False) returns all occurrences of duplicate rows for visual inspection
    all_dups_mask = df.duplicated(subset=valid_subset, keep=False)
    # duplicated(keep='first') gives the exact count of extra rows that would be dropped
    first_dups_mask = df.duplicated(subset=valid_subset, keep="first")

    duplicate_count = int(first_dups_mask.sum())
    duplicate_pct = round((duplicate_count / len(df) * 100), 2) if len(df) > 0 else 0.0
    duplicate_records = df[all_dups_mask].copy()

    return {
        "duplicate_count": duplicate_count,
        "duplicate_percentage": duplicate_pct,
        "duplicate_records": duplicate_records,
    }


def remove_duplicates(
    df: pd.DataFrame,
    subset: Optional[List[str]] = None,
    keep: str = "first",
) -> Tuple[pd.DataFrame, int]:
    """
    Remove duplicate rows from a DataFrame while preserving the original.

    Parameters
    ----------
    df : pd.DataFrame
        The source DataFrame.
    subset : Optional[List[str]], default None
        Column subset to evaluate. If None, evaluates across all columns.
    keep : str, default 'first'
        Which occurrence to keep: 'first', 'last', or False.

    Returns
    -------
    Tuple[pd.DataFrame, int]
        - pd.DataFrame: Cleaned DataFrame copy without duplicates.
        - int: Count of rows dropped.
    """
    if df is None or df.empty:
        return (df.copy() if df is not None else pd.DataFrame()), 0

    valid_subset = [c for c in subset if c in df.columns] if subset else None
    initial_count = len(df)
    df_cleaned = df.drop_duplicates(subset=valid_subset, keep=keep).copy()
    removed_count = initial_count - len(df_cleaned)

    return df_cleaned, removed_count


# ============================================================================
# D. DATA TYPE CORRECTION
# ============================================================================

def get_column_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize current data types, non-null counts, and detected sample values.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.

    Returns
    -------
    pd.DataFrame
        DataFrame with columns ['column', 'current_dtype', 'non_null_count', 'sample_value']
    """
    if df is None or df.empty:
        return pd.DataFrame(columns=["column", "current_dtype", "non_null_count", "sample_value"])

    records = []
    for col in df.columns:
        first_valid = df[col].dropna().iloc[0] if df[col].notna().any() else None
        records.append({
            "column": str(col),
            "current_dtype": str(df[col].dtype),
            "non_null_count": int(df[col].notna().sum()),
            "sample_value": str(first_valid) if first_valid is not None else "N/A",
        })
    return pd.DataFrame(records)


def convert_column_type(
    df: pd.DataFrame,
    column: str,
    target_type: str,
    date_format: Optional[str] = None,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Safely convert a column to a specified target data type.

    Identifies and reports unparseable/failed values without crashing.

    Supported target types:
    - 'numeric' / 'float': Uses pd.to_numeric(..., errors='coerce')
    - 'integer': Converts numeric values to pandas nullable Int64
    - 'string': Converts to string
    - 'datetime': Uses pd.to_datetime(..., errors='coerce')
    - 'boolean': Maps common truthy/falsy tokens or casts
    - 'category': Converts to pandas Categorical dtype

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.
    column : str
        Column to convert.
    target_type : str
        Desired target type: 'numeric', 'integer', 'string', 'datetime', 'boolean', 'category'.
    date_format : Optional[str], default None
        Optional datetime format string (e.g. '%Y-%m-%d').

    Returns
    -------
    Tuple[pd.DataFrame, Dict[str, Any]]
        - pd.DataFrame: Updated copy of DataFrame.
        - Dict[str, Any]: Report detailing success, previous type, new type,
                          conversion failures, and samples of unparseable values.
    """
    if df is None or df.empty or column not in df.columns:
        return (df.copy() if df is not None else pd.DataFrame()), {
            "success": False,
            "column": column,
            "previous_type": None,
            "new_type": None,
            "failed_count": 0,
            "failed_samples": [],
            "message": f"Column '{column}' not found in DataFrame.",
        }

    df_out = df.copy()
    prev_dtype = str(df_out[column].dtype)
    orig_series = df_out[column].copy()
    norm_type = target_type.strip().lower()

    failed_mask = pd.Series(False, index=df_out.index)

    try:
        if norm_type in ["numeric", "float"]:
            converted = pd.to_numeric(orig_series, errors="coerce")
            # Failed conversions are where original was not null, but converted is NaN
            failed_mask = orig_series.notna() & converted.isna()
            df_out[column] = converted

        elif norm_type == "integer":
            numeric_conv = pd.to_numeric(orig_series, errors="coerce")
            failed_mask = orig_series.notna() & numeric_conv.isna()
            # Use Int64 (nullable integer) so existing or coerced NaNs don't cause TypeError
            df_out[column] = numeric_conv.astype("Int64")

        elif norm_type == "string":
            # Preserve nulls as <NA> or empty, convert valid items to string
            df_out[column] = orig_series.astype(str)
            # Revert original null values so they don't become the literal string "None" or "nan"
            df_out.loc[orig_series.isna(), column] = np.nan

        elif norm_type == "datetime":
            if date_format:
                converted = pd.to_datetime(orig_series, errors="coerce", format=date_format)
            else:
                converted = pd.to_datetime(orig_series, errors="coerce")
            failed_mask = orig_series.notna() & converted.isna()
            df_out[column] = converted

        elif norm_type == "boolean":
            bool_map = {
                "true": True, "1": True, 1: True, "yes": True, "y": True, "t": True,
                "false": False, "0": False, 0: False, "no": False, "n": False, "f": False,
            }
            # Test string representations
            str_series = orig_series.astype(str).str.strip().str.lower()
            mapped = str_series.map(bool_map)
            failed_mask = orig_series.notna() & mapped.isna()
            df_out[column] = mapped.astype("boolean")

        elif norm_type == "category":
            df_out[column] = orig_series.astype("category")

        else:
            return df_out, {
                "success": False,
                "column": column,
                "previous_type": prev_dtype,
                "new_type": prev_dtype,
                "failed_count": 0,
                "failed_samples": [],
                "message": f"Unsupported target type '{target_type}'.",
            }

        failed_count = int(failed_mask.sum())
        failed_samples = orig_series[failed_mask].dropna().unique().tolist()[:10]

        report = {
            "success": True,
            "column": column,
            "previous_type": prev_dtype,
            "new_type": str(df_out[column].dtype),
            "failed_count": failed_count,
            "failed_samples": failed_samples,
            "message": (
                f"Converted '{column}' to '{norm_type}'. "
                + (f"Warning: {failed_count} unparseable values were set to NaN." if failed_count > 0 else "All values converted successfully.")
            ),
        }
        return df_out, report

    except Exception as e:
        return df, {
            "success": False,
            "column": column,
            "previous_type": prev_dtype,
            "new_type": prev_dtype,
            "failed_count": 0,
            "failed_samples": [],
            "message": f"Error converting '{column}': {str(e)}",
        }


# ============================================================================
# E. INVALID VALUE DETECTION AND HANDLING
# ============================================================================

def detect_invalid_values(
    df: pd.DataFrame,
    column: str,
    allow_negative: bool = True,
    min_val: Optional[float] = None,
    max_val: Optional[float] = None,
    allowed_categories: Optional[List[Any]] = None,
) -> Dict[str, Any]:
    """
    Configurable detection of invalid, out-of-range, or unparseable values.

    Crucially, does NOT assume every negative value is invalid unless
    `allow_negative=False` is explicitly set based on business context.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.
    column : str
        Column to validate.
    allow_negative : bool, default True
        If False, flags any negative values as invalid (e.g. for Quantity, Price, Age).
    min_val : Optional[float], default None
        Optional minimum allowed threshold (inclusive).
    max_val : Optional[float], default None
        Optional maximum allowed threshold (inclusive).
    allowed_categories : Optional[List[Any]], default None
        Optional whitelist of permitted values for categorical columns.

    Returns
    -------
    Dict[str, Any]
        Dictionary containing:
        - 'invalid_count': Number of invalid rows detected
        - 'invalid_indices': List of index labels of invalid rows
        - 'invalid_records': DataFrame slice of invalid records
        - 'reasons': Dict mapping row index to specific failure reason
    """
    if df is None or df.empty or column not in df.columns:
        return {
            "invalid_count": 0,
            "invalid_indices": [],
            "invalid_records": pd.DataFrame(),
            "reasons": {},
        }

    series = df[column]
    invalid_indices = []
    reasons = {}

    is_numeric = pd.api.types.is_numeric_dtype(series)

    for idx, val in series.items():
        if pd.isna(val):
            continue  # Missing values are handled in imputation module

        val_invalid = False
        reasons_list = []

        if is_numeric:
            try:
                num_val = float(val)
                if not allow_negative and num_val < 0:
                    val_invalid = True
                    reasons_list.append(f"Negative value ({num_val}) not allowed")
                if min_val is not None and num_val < min_val:
                    val_invalid = True
                    reasons_list.append(f"Value ({num_val}) is below minimum ({min_val})")
                if max_val is not None and num_val > max_val:
                    val_invalid = True
                    reasons_list.append(f"Value ({num_val}) exceeds maximum ({max_val})")
            except (ValueError, TypeError):
                val_invalid = True
                reasons_list.append(f"Could not parse numeric value '{val}'")
        else:
            # Categorical checks
            if allowed_categories is not None:
                if val not in allowed_categories:
                    val_invalid = True
                    reasons_list.append(f"Value '{val}' not in allowed categories")

        if val_invalid:
            invalid_indices.append(idx)
            reasons[idx] = "; ".join(reasons_list)

    invalid_records = df.loc[invalid_indices].copy() if invalid_indices else pd.DataFrame()

    return {
        "invalid_count": len(invalid_indices),
        "invalid_indices": invalid_indices,
        "invalid_records": invalid_records,
        "reasons": reasons,
    }


def handle_invalid_values(
    df: pd.DataFrame,
    column: str,
    invalid_indices: List[Any],
    action: str = "replace_with_nan",
    replace_value: Optional[Any] = None,
) -> Tuple[pd.DataFrame, int]:
    """
    Handle detected invalid records according to user-selected strategy.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.
    column : str
        Target column.
    invalid_indices : List[Any]
        List of row indices flagged as invalid.
    action : str, default 'replace_with_nan'
        Action: 'replace_with_nan', 'replace_with_value', 'drop_rows', or 'flag'.
    replace_value : Optional[Any], default None
        Value used when action is 'replace_with_value'.

    Returns
    -------
    Tuple[pd.DataFrame, int]
        - pd.DataFrame: Updated copy of DataFrame.
        - int: Count of records modified or dropped.
    """
    if df is None or df.empty or not invalid_indices or column not in df.columns:
        return (df.copy() if df is not None else pd.DataFrame()), 0

    df_out = df.copy()
    valid_indices = [idx for idx in invalid_indices if idx in df_out.index]
    count = len(valid_indices)

    norm_action = action.strip().lower()
    if norm_action == "replace_with_nan":
        df_out.loc[valid_indices, column] = np.nan
    elif norm_action == "replace_with_value":
        df_out.loc[valid_indices, column] = replace_value
    elif norm_action == "drop_rows":
        df_out = df_out.drop(index=valid_indices).copy()
    elif norm_action == "flag":
        flag_col = f"{column}_is_invalid"
        df_out[flag_col] = False
        df_out.loc[valid_indices, flag_col] = True
    else:
        raise ValueError(f"Unknown action '{action}'. Choose from: 'replace_with_nan', 'replace_with_value', 'drop_rows', 'flag'.")

    return df_out, count


# ============================================================================
# F. OUTLIER DETECTION AND REMOVAL USING IQR
# ============================================================================

def detect_outliers_iqr(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
    multiplier: float = 1.5,
) -> Dict[str, Any]:
    """
    Detect potential outliers in numerical columns using the Interquartile Range (IQR) method.

    Formula:
        IQR = Q3 - Q1
        Lower Bound = Q1 - multiplier * IQR
        Upper Bound = Q3 + multiplier * IQR

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.
    columns : Optional[List[str]], default None
        List of numerical columns to evaluate. If None, automatically selects all numeric columns.
    multiplier : float, default 1.5
        IQR multiplier (standard is 1.5, extreme outliers use 3.0).

    Returns
    -------
    Dict[str, Any]
        Dictionary containing:
        - 'summary_df': DataFrame with columns ['column', 'q1', 'q3', 'iqr', 'lower_bound', 'upper_bound', 'outlier_count', 'outlier_pct']
        - 'column_details': Dict of column-level bounds and outlier row indices
        - 'all_outlier_indices': Set of all unique row indices flagged across evaluated columns
        - 'outlier_records': DataFrame slice of all records containing at least one outlier
    """
    empty_result = {
        "summary_df": pd.DataFrame(columns=["column", "q1", "q3", "iqr", "lower_bound", "upper_bound", "outlier_count", "outlier_pct"]),
        "column_details": {},
        "all_outlier_indices": [],
        "outlier_records": pd.DataFrame(),
    }
    if df is None or df.empty:
        return empty_result

    # Select numerical columns
    if columns is None:
        num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    else:
        num_cols = [c for c in columns if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]

    if not num_cols:
        return empty_result

    summary_records = []
    column_details = {}
    all_outlier_indices_set = set()

    for col in num_cols:
        series = df[col].dropna()
        if series.empty:
            continue

        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = float(q3 - q1)
        lower_bound = float(q1 - multiplier * iqr)
        upper_bound = float(q3 + multiplier * iqr)

        outlier_mask = (df[col] < lower_bound) | (df[col] > upper_bound)
        outlier_indices = df.index[outlier_mask].tolist()
        outlier_count = len(outlier_indices)
        outlier_pct = round((outlier_count / len(df) * 100), 2) if len(df) > 0 else 0.0

        for idx in outlier_indices:
            all_outlier_indices_set.add(idx)

        column_details[col] = {
            "q1": q1,
            "q3": q3,
            "iqr": iqr,
            "lower_bound": lower_bound,
            "upper_bound": upper_bound,
            "outlier_count": outlier_count,
            "outlier_indices": outlier_indices,
        }

        summary_records.append({
            "column": col,
            "q1": round(q1, 3),
            "q3": round(q3, 3),
            "iqr": round(iqr, 3),
            "lower_bound": round(lower_bound, 3),
            "upper_bound": round(upper_bound, 3),
            "outlier_count": outlier_count,
            "outlier_pct": outlier_pct,
        })

    summary_df = pd.DataFrame(summary_records).sort_values(by="outlier_count", ascending=False).reset_index(drop=True)
    all_outlier_indices_list = sorted(list(all_outlier_indices_set))
    outlier_records = df.loc[all_outlier_indices_list].copy() if all_outlier_indices_list else pd.DataFrame()

    return {
        "summary_df": summary_df,
        "column_details": column_details,
        "all_outlier_indices": all_outlier_indices_list,
        "outlier_records": outlier_records,
    }


def remove_outliers_iqr(
    df: pd.DataFrame,
    columns: List[str],
    multiplier: float = 1.5,
) -> Tuple[pd.DataFrame, int]:
    """
    Remove rows flagged as outliers in the selected numerical columns.

    IMPORTANT: Outliers should NEVER be deleted automatically without user review.
    This function should only be invoked upon explicit user confirmation.

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.
    columns : List[str]
        Specific numerical columns from which outliers should be pruned.
    multiplier : float, default 1.5
        IQR threshold multiplier.

    Returns
    -------
    Tuple[pd.DataFrame, int]
        - pd.DataFrame: Pruned DataFrame copy.
        - int: Count of outlier rows removed.
    """
    if df is None or df.empty or not columns:
        return (df.copy() if df is not None else pd.DataFrame()), 0

    detection = detect_outliers_iqr(df, columns=columns, multiplier=multiplier)
    to_remove = set()
    for col in columns:
        if col in detection["column_details"]:
            to_remove.update(detection["column_details"][col]["outlier_indices"])

    if not to_remove:
        return df.copy(), 0

    df_cleaned = df.drop(index=list(to_remove)).copy()
    removed_count = len(to_remove)
    return df_cleaned, removed_count


# ============================================================================
# G. FEATURE SCALING
# ============================================================================

def scale_features(
    df: pd.DataFrame,
    columns: List[str],
    method: str = "standard",
) -> Tuple[pd.DataFrame, Any, Dict[str, Any]]:
    """
    Scale selected numerical features using StandardScaler or MinMaxScaler.

    ===========================================================================
    CRITICAL MACHINE LEARNING BEST PRACTICE NOTE:
    ---------------------------------------------------------------------------
    In production ML workflows, feature scalers MUST be fitted exclusively on
    the training dataset (scaler.fit(X_train)) and then applied to transform
    validation and test sets (scaler.transform(X_test)). Fitting scalers across
    an entire dataset before splitting causes DATA LEAKAGE, leading to overly
    optimistic evaluation metrics and poor generalization.
    The returned scaler object should be persisted and reused during model
    evaluation and inference pipelines.
    ===========================================================================

    Parameters
    ----------
    df : pd.DataFrame
        Input DataFrame.
    columns : List[str]
        List of numerical columns to scale.
    method : str, default 'standard'
        Scaling algorithm:
        - 'standard': StandardScaler (z = (x - u) / s)
        - 'minmax': MinMaxScaler (z = (x - min) / (max - min))

    Returns
    -------
    Tuple[pd.DataFrame, Any, Dict[str, Any]]
        - pd.DataFrame: Copy of DataFrame with scaled columns; all other columns preserved.
        - Any: Fitted Scikit-learn scaler instance.
        - Dict[str, Any]: Report containing pre-scaling and post-scaling statistics.

    Raises
    ------
    ValueError
        If an unsupported method is chosen or non-numeric columns are passed.
    """
    if df is None or df.empty or not columns:
        return (df.copy() if df is not None else pd.DataFrame()), None, {
            "scaled_columns": [],
            "method": method,
            "statistics": {},
            "warnings": ["DataFrame is empty or no columns specified."],
        }

    norm_method = method.strip().lower()
    if norm_method not in ["standard", "minmax"]:
        raise ValueError(f"Unsupported scaling method '{method}'. Choose 'standard' or 'minmax'.")

    df_out = df.copy()
    valid_cols = []
    warnings = []

    # Validate columns
    for col in columns:
        if col not in df_out.columns:
            warnings.append(f"Column '{col}' not found.")
            continue
        if not pd.api.types.is_numeric_dtype(df_out[col]):
            warnings.append(f"Column '{col}' is non-numeric and cannot be scaled.")
            continue
        # Check if ID-like column (heuristic: unique values equals row count)
        if df_out[col].nunique() == len(df_out) and len(df_out) > 20:
            warnings.append(f"Notice: Column '{col}' appears to be an identifier. Scaling identifiers is generally not recommended.")
        valid_cols.append(col)

    if not valid_cols:
        return df_out, None, {
            "scaled_columns": [],
            "method": norm_method,
            "statistics": {},
            "warnings": warnings or ["No valid numerical columns to scale."],
        }

    scaler = StandardScaler() if norm_method == "standard" else MinMaxScaler()

    stats_report = {}
    for col in valid_cols:
        stats_report[col] = {
            "before": {
                "mean": round(float(df_out[col].mean()), 4),
                "std": round(float(df_out[col].std()), 4) if len(df_out[col].dropna()) > 1 else 0.0,
                "min": round(float(df_out[col].min()), 4),
                "max": round(float(df_out[col].max()), 4),
            }
        }

    # Scikit-learn handles NaNs in StandardScaler and MinMaxScaler
    scaled_array = scaler.fit_transform(df_out[valid_cols])
    df_out[valid_cols] = scaled_array

    for col in valid_cols:
        stats_report[col]["after"] = {
            "mean": round(float(df_out[col].mean()), 4),
            "std": round(float(df_out[col].std()), 4) if len(df_out[col].dropna()) > 1 else 0.0,
            "min": round(float(df_out[col].min()), 4),
            "max": round(float(df_out[col].max()), 4),
        }

    report = {
        "scaled_columns": valid_cols,
        "method": norm_method,
        "statistics": stats_report,
        "warnings": warnings,
    }

    return df_out, scaler, report


# ============================================================================
# H. BEFORE-AND-AFTER COMPARISON AUDIT
# ============================================================================

def get_dataset_comparison(
    original_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    operations_log: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Generate an audit comparison between original and cleaned DataFrames.

    All metrics are computed dynamically from actual DataFrames.

    Parameters
    ----------
    original_df : pd.DataFrame
        The initial uploaded/loaded DataFrame.
    cleaned_df : pd.DataFrame
        The current cleaned DataFrame after preprocessing steps.
    operations_log : Optional[List[Dict[str, Any]]], default None
        List of recorded preprocessing operations performed.

    Returns
    -------
    Dict[str, Any]
        Dictionary of before/after metrics and operations summary.
    """
    orig_rows = len(original_df) if original_df is not None else 0
    clean_rows = len(cleaned_df) if cleaned_df is not None else 0

    orig_cols = len(original_df.columns) if original_df is not None else 0
    clean_cols = len(cleaned_df.columns) if cleaned_df is not None else 0

    orig_missing = int(original_df.isna().sum().sum()) if original_df is not None else 0
    clean_missing = int(cleaned_df.isna().sum().sum()) if cleaned_df is not None else 0

    orig_dups = int(original_df.duplicated().sum()) if original_df is not None else 0
    clean_dups = int(cleaned_df.duplicated().sum()) if cleaned_df is not None else 0

    ops_count = len(operations_log) if operations_log is not None else 0

    return {
        "original_rows": orig_rows,
        "cleaned_rows": clean_rows,
        "rows_removed": orig_rows - clean_rows,
        "original_cols": orig_cols,
        "cleaned_cols": clean_cols,
        "original_missing": orig_missing,
        "cleaned_missing": clean_missing,
        "missing_resolved": orig_missing - clean_missing,
        "original_duplicates": orig_dups,
        "cleaned_duplicates": clean_dups,
        "duplicates_removed": orig_dups - clean_dups,
        "operations_count": ops_count,
        "operations_log": operations_log or [],
    }

