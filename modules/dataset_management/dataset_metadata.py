# Module implementation will be added during development.

import pandas as pd


def generate_dataset_metadata(df, dataset_name, domain):
    """
    Generate metadata for a dataset.
    """

    if df is None or df.empty:
        raise ValueError("Dataset is empty.")

    column_details = {}

    for column in df.columns:

        column_details[column] = {
            "data_type": str(df[column].dtype),
            "missing_values": int(df[column].isnull().sum()),
            "unique_values": int(df[column].nunique()),
            "missing_percentage": round(
                df[column].isnull().mean() * 100, 2
            )
        }

    metadata = {
        "dataset_name": dataset_name,
        "domain": domain,
        "total_rows": int(df.shape[0]),
        "total_columns": int(df.shape[1]),
        "column_details": column_details,
        "duplicate_rows": int(df.duplicated().sum())
    }

    return metadata


def display_metadata(metadata):
    """
    Display dataset metadata.
    """

    print("\n--- DATASET METADATA ---")

    for key, value in metadata.items():
        print(f"{key}: {value}")
