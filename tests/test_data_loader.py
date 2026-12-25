"""Dataset loading and validation tests (Member 3: data processing and dataset validation).

Checks the upload loader against every committed sample dataset, in both CSV and
Excel form, and pins the errors a user should see for a bad upload.
Run: python -m pytest tests/test_data_loader.py
"""
import io
from pathlib import Path

import pandas as pd
import pytest

from modules.data_processing.data_loader import get_dataset_info, load_dataset
from modules.dataset_management.dataset_validation import (
    check_analytics_readiness,
    check_dataset_readiness,
    validate_rules,
    validate_schema,
)

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "retail": ("datasets/retail/sample_sales.csv", "datasets/retail/sample_sales.xlsx"),
    "finance": (
        "datasets/finance/financial_transactions.csv",
        "datasets/finance/financial_transactions.xlsx",
    ),
    "supply_chain": (
        "datasets/supply_chain/supply_chain_shipments.csv",
        "datasets/supply_chain/supply_chain_shipments.xlsx",
    ),
    "inventory": (
        "datasets/inventory/inventory_management.csv",
        "datasets/inventory/inventory_management.xlsx",
    ),
}


class Upload(io.BytesIO):
    """Stand-in for a Streamlit/FastAPI upload: bytes plus a filename."""

    def __init__(self, path: Path):
        super().__init__(path.read_bytes())
        self.name = path.name


def test_every_sample_dataset_loads_from_csv():
    for domain, (csv_path, _) in FILES.items():
        frame = load_dataset(Upload(ROOT / csv_path))
        assert isinstance(frame, pd.DataFrame)
        assert not frame.empty, domain
        assert frame.shape[0] > 10, domain


def test_csv_and_excel_copies_agree():
    for domain, (csv_path, xlsx_path) in FILES.items():
        csv_frame = load_dataset(Upload(ROOT / csv_path))
        xlsx_frame = load_dataset(Upload(ROOT / xlsx_path))
        assert list(csv_frame.columns) == list(xlsx_frame.columns), domain
        assert csv_frame.shape == xlsx_frame.shape, domain


def test_unsupported_format_is_rejected(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("Region,Sales\nNorth,10\n")
    with pytest.raises(ValueError, match="Unsupported file format"):
        load_dataset(Upload(path))


def test_empty_dataset_is_rejected(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("Region,Sales\n")
    with pytest.raises(ValueError):
        load_dataset(Upload(path))


def test_missing_file_is_rejected():
    with pytest.raises(ValueError, match="Please upload a dataset"):
        load_dataset(None)


def test_dataset_info_matches_pandas():
    frame = load_dataset(Upload(ROOT / FILES["finance"][0]))
    info = get_dataset_info(frame)
    assert info["rows"] == len(frame)
    assert info["columns"] == len(frame.columns)
    assert info["column_names"] == list(frame.columns)
    assert info["missing_values"] == int(frame.isna().sum().sum())
    assert info["duplicate_rows"] == int(frame.duplicated().sum())


@pytest.mark.parametrize("domain", ["finance", "supply_chain", "inventory"])
def test_sample_datasets_pass_schema_and_rule_validation(domain):
    """The shipped demo datasets validate cleanly."""
    frame = load_dataset(Upload(ROOT / FILES[domain][0]))

    schema = validate_schema(frame, domain=domain)
    assert schema["domain"] == domain
    assert schema["is_valid"] is True
    assert not schema["missing_columns"]
    assert not schema["type_mismatches"]

    rules = validate_rules(frame, domain=domain)
    assert rules["is_valid"] is True, rules["errors"]
    assert rules["duplicate_count"] == 0
    assert rules["total_missing"] == 0


def test_retail_sample_keeps_the_cleaning_demo_issues():
    """Retail ships one missing value and one duplicate on purpose: the Data
    Cleaning page has to have something to clean in the demonstration.
    """
    frame = load_dataset(Upload(ROOT / FILES["retail"][0]))
    schema = validate_schema(frame, domain="retail")
    assert schema["is_valid"] is True

    rules = validate_rules(frame, domain="retail")
    assert rules["is_valid"] is False
    assert "Sales" in rules["column_violations"]
    assert rules["duplicate_count"] == 1
    assert rules["total_missing"] == 1


def test_schema_validation_flags_missing_columns():
    frame = pd.DataFrame({"Region": ["North"], "Sales": [10.0]})
    report = validate_schema(frame, domain="retail")
    assert report["is_valid"] is False
    assert "Product" in report["missing_columns"]


def test_rule_validation_reports_quality_problems():
    frame = pd.DataFrame(
        {
            "Product": ["Laptop", "Laptop", "Laptop"],
            "Category": ["Electronics", "Electronics", "Electronics"],
            "Sales": [10.0, -5.0, 20.0],
            "Quantity": [1, 2, 3],
            "Region": ["South", "South", "South"],
        }
    )
    report = validate_rules(frame, domain="retail")
    assert report["is_valid"] is False
    assert "Sales" in report["column_violations"]


def test_readiness_is_reported_for_a_clean_dataset():
    frame = load_dataset(Upload(ROOT / FILES["supply_chain"][0]))
    report = check_dataset_readiness(frame, domain="supply_chain")
    assert report["analytics_ready"] is True
    assert report["overall_ready"] is True, report["blocking_issues"]
    assert report["readiness_score"] > 0
    readiness = check_analytics_readiness(frame, domain="supply_chain")
    assert readiness["ready"] is True
    assert not readiness["blocking_issues"]


def test_readiness_flags_the_retail_sample_until_it_is_cleaned():
    frame = load_dataset(Upload(ROOT / FILES["retail"][0]))
    report = check_dataset_readiness(frame, domain="retail")
    assert report["analytics_ready"] is True
    assert report["ai_ready"] is False
    assert report["blocking_issues"]
