"""
Dataset Schema and Metadata Management
====================================
Member 3 (Milestone 3): Maintain schema definitions and metadata across the
four business domains (retail, finance, supply_chain, inventory).
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import pandas as pd


DOMAIN_SCHEMAS: Dict[str, Dict[str, Any]] = {
    "retail": {
        "domain": "retail",
        "display_name": "Retail Sales",
        "description": "Retail product sales, quantity, categories, and regional performance.",
        "default_file": "datasets/retail/sample_sales.csv",
        "id_columns": [],
        "date_columns": [],
        "target_candidates": ["Sales", "Quantity"],
        "columns": {
            "Product": {"type": "string", "required": True, "nullable": False},
            "Category": {"type": "string", "required": True, "nullable": False},
            "Sales": {"type": "numeric", "required": True, "nullable": False, "min": 0},
            "Quantity": {"type": "integer", "required": True, "nullable": False, "min": 1},
            "Region": {"type": "string", "required": True, "nullable": False},
        },
    },
    "finance": {
        "domain": "finance",
        "display_name": "Financial Transactions",
        "description": "Financial transactions, payment channels, merchant risk, and fraud flags.",
        "default_file": "datasets/finance/financial_transactions.csv",
        "id_columns": ["Transaction_ID", "Customer_ID"],
        "date_columns": ["Transaction_Date"],
        "target_candidates": ["Fraud_Flag", "Amount_INR"],
        "columns": {
            "Transaction_ID": {"type": "string", "required": True, "nullable": False, "unique": True},
            "Transaction_Date": {"type": "datetime", "required": True, "nullable": False},
            "Customer_ID": {"type": "string", "required": True, "nullable": False},
            "Transaction_Type": {
                "type": "string",
                "required": True,
                "nullable": False,
                "allowed_values": ["Credit", "Debit"],
            },
            "Category": {"type": "string", "required": True, "nullable": False},
            "Amount_INR": {"type": "numeric", "required": True, "nullable": False, "min": 0},
            "Payment_Method": {"type": "string", "required": True, "nullable": False},
            "Region": {"type": "string", "required": True, "nullable": False},
            "Merchant_Risk_Score": {"type": "numeric", "required": True, "nullable": False, "min": 0, "max": 1},
            "Fraud_Flag": {"type": "integer", "required": True, "nullable": False, "min": 0, "max": 1, "allowed_values": [0, 1]},
        },
    },
    "supply_chain": {
        "domain": "supply_chain",
        "display_name": "Supply Chain Shipments",
        "description": "Logistics shipments, carriers, transport modes, freight cost, and delivery punctuality.",
        "default_file": "datasets/supply_chain/supply_chain_shipments.csv",
        "id_columns": ["Shipment_ID"],
        "date_columns": ["Order_Date", "Delivery_Date"],
        "target_candidates": ["Delivery_Days", "On_Time", "Freight_Cost"],
        "columns": {
            "Shipment_ID": {"type": "string", "required": True, "nullable": False, "unique": True},
            "Order_Date": {"type": "datetime", "required": True, "nullable": False},
            "Delivery_Date": {"type": "datetime", "required": True, "nullable": False},
            "Region": {"type": "string", "required": True, "nullable": False},
            "Carrier": {"type": "string", "required": True, "nullable": False},
            "Transport_Mode": {"type": "string", "required": True, "nullable": False},
            "Distance_KM": {"type": "numeric", "required": True, "nullable": False, "min": 0},
            "Quantity": {"type": "integer", "required": True, "nullable": False, "min": 1},
            "Unit_Cost": {"type": "numeric", "required": True, "nullable": False, "min": 0},
            "Freight_Cost": {"type": "numeric", "required": True, "nullable": False, "min": 0},
            "Delivery_Days": {"type": "integer", "required": True, "nullable": False, "min": 0},
            "On_Time": {"type": "integer", "required": True, "nullable": False, "min": 0, "max": 1, "allowed_values": [0, 1]},
        },
    },
    "inventory": {
        "domain": "inventory",
        "display_name": "Inventory Management",
        "description": "Stock levels, units sold, reorder thresholds, supplier lead times, and stock status.",
        "default_file": "datasets/inventory/inventory_management.csv",
        "id_columns": ["Record_ID"],
        "date_columns": ["Date"],
        "target_candidates": ["Units_Sold", "Closing_Stock", "Stock_Status"],
        "columns": {
            "Record_ID": {"type": "string", "required": True, "nullable": False, "unique": True},
            "Date": {"type": "datetime", "required": True, "nullable": False},
            "Product": {"type": "string", "required": True, "nullable": False},
            "Category": {"type": "string", "required": True, "nullable": False},
            "Opening_Stock": {"type": "integer", "required": True, "nullable": False, "min": 0},
            "Stock_Received": {"type": "integer", "required": True, "nullable": False, "min": 0},
            "Units_Sold": {"type": "integer", "required": True, "nullable": False, "min": 0},
            "Closing_Stock": {"type": "integer", "required": True, "nullable": False, "min": 0},
            "Reorder_Level": {"type": "integer", "required": True, "nullable": False, "min": 0},
            "Unit_Price": {"type": "numeric", "required": True, "nullable": False, "min": 0},
            "Supplier_Lead_Time_Days": {"type": "integer", "required": True, "nullable": False, "min": 0},
            "Stock_Status": {"type": "string", "required": True, "nullable": False},
        },
    },
}


def get_supported_domains() -> List[str]:
    """Return the list of supported business domain identifiers."""
    return list(DOMAIN_SCHEMAS.keys())


def get_domain_schema(domain: str) -> Dict[str, Any]:
    """Return the schema definition for a supported business domain."""
    norm = (domain or "").strip().lower()
    if norm not in DOMAIN_SCHEMAS:
        raise ValueError(
            f"Unsupported domain '{domain}'. Supported domains: {get_supported_domains()}"
        )
    return DOMAIN_SCHEMAS[norm]


def infer_logical_type(series: pd.Series) -> str:
    """Infer a high-level logical column type compatible with pandas 2.x and 3.x."""
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_integer_dtype(series):
        return "integer"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    return "string"


def infer_dataset_metadata(
    df: pd.DataFrame,
    dataset_name: Optional[str] = None,
    domain: Optional[str] = None,
    source_path: Optional[str] = None,
    stage: str = "raw",
) -> Dict[str, Any]:
    """
    Generate structured metadata and inferred schema details for a DataFrame.
    """
    if df is None:
        raise ValueError("Cannot generate metadata for None DataFrame.")

    rows, cols = df.shape
    total_missing = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    memory_kb = round(float(df.memory_usage(deep=True).sum() / 1024), 2)

    column_metadata: Dict[str, Dict[str, Any]] = {}
    for col in df.columns:
        series = df[col]
        col_name = str(col)
        col_info: Dict[str, Any] = {
            "dtype": str(series.dtype),
            "logical_type": infer_logical_type(series),
            "missing_count": int(series.isna().sum()),
            "missing_pct": round(float(series.isna().mean() * 100), 2) if rows else 0.0,
            "unique_count": int(series.nunique(dropna=True)),
        }
        if pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series):
            non_null = series.dropna()
            if not non_null.empty:
                col_info["min"] = round(float(non_null.min()), 4)
                col_info["max"] = round(float(non_null.max()), 4)
                col_info["mean"] = round(float(non_null.mean()), 4)
        else:
            samples = [str(v) for v in series.dropna().unique()[:5]]
            col_info["sample_values"] = samples

        column_metadata[col_name] = col_info

    return {
        "dataset_name": dataset_name or "unnamed_dataset",
        "domain": domain,
        "stage": stage,
        "source_path": source_path,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "row_count": int(rows),
        "column_count": int(cols),
        "memory_kb": memory_kb,
        "total_missing": total_missing,
        "duplicate_rows": duplicate_rows,
        "columns": list(column_metadata.keys()),
        "column_metadata": column_metadata,
    }


def compare_metadata(before: Dict[str, Any], after: Dict[str, Any]) -> Dict[str, Any]:
    """Compare two dataset metadata snapshots (e.g., raw vs. prepared)."""
    return {
        "before_stage": before.get("stage"),
        "after_stage": after.get("stage"),
        "rows_before": before.get("row_count", 0),
        "rows_after": after.get("row_count", 0),
        "rows_delta": after.get("row_count", 0) - before.get("row_count", 0),
        "missing_before": before.get("total_missing", 0),
        "missing_after": after.get("total_missing", 0),
        "missing_resolved": before.get("total_missing", 0) - after.get("total_missing", 0),
        "duplicates_before": before.get("duplicate_rows", 0),
        "duplicates_after": after.get("duplicate_rows", 0),
        "duplicates_resolved": before.get("duplicate_rows", 0) - after.get("duplicate_rows", 0),
    }
