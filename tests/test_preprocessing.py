"""
Unit Tests for Data Cleaning and Preprocessing Module
=====================================================
Member 3: Data Cleaning and Preprocessing
Tests verify all 14 mandatory operations:
1. Missing-value detection
2. Mean imputation
3. Median imputation
4. Mode imputation
5. Duplicate detection
6. Duplicate removal
7. Numeric conversion
8. Datetime conversion
9. Invalid-value identification
10. IQR outlier detection
11. StandardScaler
12. MinMaxScaler
13. Original dataset preservation (immutability)
14. Cleaned dataset updates and audit comparison
"""

import numpy as np
import pandas as pd
import pytest
from modules.preprocessing import (
    convert_column_type,
    detect_duplicates,
    detect_invalid_values,
    detect_missing_values,
    detect_outliers_iqr,
    get_column_types,
    get_dataset_comparison,
    handle_invalid_values,
    impute_missing_values,
    remove_duplicates,
    remove_outliers_iqr,
    scale_features,
)


@pytest.fixture
def sample_sales_data():
    """Fixture providing a known test DataFrame with various dirty patterns."""
    return pd.DataFrame({
        "Order_ID": ["ORD-1", "ORD-2", "ORD-3", "ORD-2", "ORD-4"],
        "Category": ["Electronics", "Furniture", None, "Furniture", "Electronics"],
        "Price": [100.0, None, 300.0, None, 5000.0],  # 5000 is an outlier
        "Quantity": [2, 5, -1, 5, 10],  # -1 is invalid negative
        "Revenue": [200.0, 750.0, -300.0, 750.0, 50000.0],
        "Order_Date": ["2024-01-01", "2024-01-02", "not_a_date", "2024-01-02", "2024-01-05"],
    })


# 1. Missing-Value Detection
def test_missing_value_detection(sample_sales_data):
    result = detect_missing_values(sample_sales_data)
    assert "summary_df" in result
    assert result["total_missing"] == 3  # Category (1), Price (2)
    assert "Price" in result["columns_with_missing"]
    assert "Category" in result["columns_with_missing"]
    assert "Order_ID" in result["complete_columns"]
    assert result["overall_missing_pct"] > 0


# 2. Mean Imputation
def test_mean_imputation(sample_sales_data):
    df_imputed, report = impute_missing_values(sample_sales_data, columns=["Price"], method="mean")
    assert df_imputed["Price"].isna().sum() == 0
    # Mean of [100, 300, 5000] is 5400 / 3 = 1800.0
    assert np.isclose(df_imputed.loc[1, "Price"], 1800.0)
    assert report["values_imputed_count"] == 2
    # Verify original unchanged
    assert sample_sales_data["Price"].isna().sum() == 2


# 3. Median Imputation
def test_median_imputation(sample_sales_data):
    df_imputed, report = impute_missing_values(sample_sales_data, columns=["Price"], method="median")
    assert df_imputed["Price"].isna().sum() == 0
    # Median of [100, 300, 5000] is 300.0
    assert np.isclose(df_imputed.loc[1, "Price"], 300.0)
    assert report["values_imputed_count"] == 2


# 4. Mode Imputation (Categorical and Numerical)
def test_mode_imputation(sample_sales_data):
    df_imputed, report = impute_missing_values(sample_sales_data, columns=["Category"], method="mode")
    assert df_imputed["Category"].isna().sum() == 0
    # Mode of Electronics(2), Furniture(2)
    assert df_imputed.loc[2, "Category"] in ["Electronics", "Furniture"]
    assert report["values_imputed_count"] == 1


def test_mean_imputation_non_numeric_error(sample_sales_data):
    with pytest.raises(ValueError, match="can only be applied to numerical columns"):
        impute_missing_values(sample_sales_data, columns=["Category"], method="mean")


# 5. Duplicate Detection
def test_duplicate_detection(sample_sales_data):
    result = detect_duplicates(sample_sales_data)
    # Row 1 and Row 3 are duplicates: ORD-2, Furniture, None, 5, 750.0, 2024-01-02
    assert result["duplicate_count"] == 1
    assert result["duplicate_percentage"] == 20.0
    assert len(result["duplicate_records"]) == 2  # Shows both instances


# 6. Duplicate Removal
def test_duplicate_removal(sample_sales_data):
    df_dedup, removed = remove_duplicates(sample_sales_data)
    assert removed == 1
    assert len(df_dedup) == 4
    assert df_dedup.duplicated().sum() == 0
    # Verify original unchanged
    assert len(sample_sales_data) == 5


# 7. Numeric Conversion
def test_numeric_conversion():
    df = pd.DataFrame({"Price_Str": ["10.5", "20.0", "bad_num", "40.2"]})
    df_conv, report = convert_column_type(df, "Price_Str", "numeric")
    assert report["success"] is True
    assert report["failed_count"] == 1
    assert "bad_num" in report["failed_samples"]
    assert pd.isna(df_conv.loc[2, "Price_Str"])
    assert df_conv["Price_Str"].dtype == np.float64


# 8. Datetime Conversion
def test_datetime_conversion(sample_sales_data):
    df_conv, report = convert_column_type(sample_sales_data, "Order_Date", "datetime")
    assert report["success"] is True
    assert report["failed_count"] == 1
    assert "not_a_date" in report["failed_samples"]
    assert pd.api.types.is_datetime64_any_dtype(df_conv["Order_Date"])


# 9. Invalid-Value Identification & Handling
def test_invalid_value_identification_and_handling(sample_sales_data):
    # Quantity cannot be negative in retail
    detection = detect_invalid_values(sample_sales_data, "Quantity", allow_negative=False, min_val=0)
    assert detection["invalid_count"] == 1
    assert 2 in detection["invalid_indices"]  # Row index 2 has -1
    assert "Negative value" in detection["reasons"][2]

    # Handle by replacing with NaN
    df_handled, count = handle_invalid_values(
        sample_sales_data, "Quantity", detection["invalid_indices"], action="replace_with_nan"
    )
    assert count == 1
    assert pd.isna(df_handled.loc[2, "Quantity"])
    # Original unchanged
    assert sample_sales_data.loc[2, "Quantity"] == -1


# 10. IQR Outlier Detection & Removal
def test_iqr_outlier_detection_and_removal():
    df = pd.DataFrame({"Val": [10.0, 11.0, 12.0, 10.5, 11.5, 12.5, 10.8, 11.2, 500.0]})  # 500 is outlier
    detection = detect_outliers_iqr(df, columns=["Val"])
    summary = detection["summary_df"]
    assert len(summary) == 1
    assert summary.loc[0, "outlier_count"] == 1
    assert 8 in detection["all_outlier_indices"]

    # Prune outliers
    df_pruned, removed = remove_outliers_iqr(df, columns=["Val"])
    assert removed == 1
    assert len(df_pruned) == 8
    assert 500.0 not in df_pruned["Val"].values
    # Original untouched
    assert len(df) == 9


# 11. StandardScaler
def test_standard_scaler():
    df = pd.DataFrame({"A": [1.0, 2.0, 3.0, 4.0, 5.0], "B": ["x", "y", "z", "w", "v"]})
    df_scaled, scaler, report = scale_features(df, columns=["A"], method="standard")
    assert report["method"] == "standard"
    assert "A" in report["scaled_columns"]
    # Mean of standard scaled should be ~0.0, std ~1.0
    assert np.isclose(df_scaled["A"].mean(), 0.0)
    assert np.isclose(df_scaled["A"].std(ddof=0), 1.0)
    # Non-selected column B preserved
    assert list(df_scaled["B"]) == ["x", "y", "z", "w", "v"]


# 12. MinMaxScaler
def test_minmax_scaler():
    df = pd.DataFrame({"A": [10.0, 20.0, 30.0, 40.0, 50.0]})
    df_scaled, scaler, report = scale_features(df, columns=["A"], method="minmax")
    assert report["method"] == "minmax"
    assert np.isclose(df_scaled["A"].min(), 0.0)
    assert np.isclose(df_scaled["A"].max(), 1.0)


# 13. Original Dataset Preservation (Immutability)
def test_immutability(sample_sales_data):
    original_copy = sample_sales_data.copy(deep=True)

    # Perform multiple operations
    df1, _ = impute_missing_values(sample_sales_data, ["Price"], method="mean")
    df2, _ = remove_duplicates(sample_sales_data)
    df3, _ = convert_column_type(sample_sales_data, "Price", "numeric")
    df4, _, _ = scale_features(sample_sales_data.dropna(subset=["Price"]), ["Price"], method="minmax")

    # Assert sample_sales_data is 100% identical to initial snapshot
    pd.testing.assert_frame_equal(sample_sales_data, original_copy)


# 14. Cleaned Dataset Updates and Audit Comparison
def test_cleaned_dataset_updates_and_comparison(sample_sales_data):
    orig = sample_sales_data.copy()
    cleaned = sample_sales_data.copy()

    # Step 1: Remove duplicates
    cleaned, rem = remove_duplicates(cleaned)
    # Step 2: Impute Price
    cleaned, _ = impute_missing_values(cleaned, ["Price"], method="mean")

    ops_log = [
        {"action": "remove_duplicates", "records_removed": rem},
        {"action": "impute_mean", "columns": ["Price"]},
    ]

    comp = get_dataset_comparison(orig, cleaned, ops_log)
    assert comp["original_rows"] == 5
    assert comp["cleaned_rows"] == 4
    assert comp["rows_removed"] == 1
    assert comp["operations_count"] == 2
    assert comp["duplicates_removed"] == 1

