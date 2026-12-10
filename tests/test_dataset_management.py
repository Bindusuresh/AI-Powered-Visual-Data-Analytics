"""
Unit and Integration Tests for Milestone 3 Dataset Management
===========================================================
Member 3:
1. Manage and prepare datasets across four business domains
2. Maintain schema, metadata and validation rules
3. Support consistent preprocessing and data pipelines
4. Check dataset readiness for analytics and AI workflows
"""

import pandas as pd
import pytest

from backend.app.api.datasets import (
    dataset_metadata,
    dataset_readiness,
    get_schema,
    list_datasets,
    list_domains,
)
from backend.app.api.preprocessing import run_registered_pipeline
from backend.app.schemas.dataset import PipelineRunRequest
from backend.app.services.dataset_service import DatasetService
from modules.data_processing.preprocessing import PipelineConfig, run_domain_pipeline
from modules.dataset_management import (
    DatasetRegistry,
    DatasetStorage,
    check_ai_readiness,
    check_analytics_readiness,
    check_dataset_readiness,
    compare_metadata,
    get_domain_schema,
    get_supported_domains,
    infer_dataset_metadata,
    validate_rules,
    validate_schema,
)


def test_registry_discovers_all_four_domains():
    registry = DatasetRegistry()
    domains = get_supported_domains()
    assert set(domains) == {"retail", "finance", "supply_chain", "inventory"}

    listed_domains = {d["domain"]: d for d in registry.list_domains()}
    assert set(listed_domains.keys()) == {"retail", "finance", "supply_chain", "inventory"}
    for domain, info in listed_domains.items():
        assert info["default_dataset_available"] is True
        df = registry.load_dataset(domain)
        assert not df.empty


def test_register_custom_dataset_auto_domain(tmp_path):
    csv_path = tmp_path / "custom_retail.csv"
    df = pd.DataFrame({
        "Product": ["Pen", "Notebook"],
        "Category": ["Stationery", "Stationery"],
        "Sales": [15.0, 40.0],
        "Quantity": [3, 2],
        "Region": ["East", "West"],
    })
    df.to_csv(csv_path, index=False)

    registry = DatasetRegistry()
    entry = registry.register_dataset("custom_retail", csv_path, domain="auto")
    assert entry.domain == "retail"
    assert entry.is_builtin is False
    loaded = registry.load_dataset("custom_retail")
    assert len(loaded) == 2


def test_storage_save_and_load_dataset_and_metadata(tmp_path):
    storage = DatasetStorage(storage_root=tmp_path)
    df = pd.DataFrame({"Product": ["A"], "Category": ["C"], "Sales": [10.0], "Quantity": [1], "Region": ["North"]})
    meta = infer_dataset_metadata(df, dataset_name="sample", domain="retail", stage="prepared")

    ds_path = storage.save_dataset(df, dataset_id="retail_test", domain="retail", stage="prepared")
    meta_path = storage.save_metadata(meta, dataset_id="retail_test", domain="retail", stage="prepared")

    assert ds_path.exists()
    assert meta_path.exists()

    reloaded_df = storage.load_dataset("retail_test", domain="retail", stage="prepared")
    reloaded_meta = storage.load_metadata("retail_test", domain="retail", stage="prepared")
    assert reloaded_df.equals(df)
    assert reloaded_meta["row_count"] == 1
    assert len(storage.list_stored_artifacts(domain="retail")) == 2


@pytest.mark.parametrize("domain", ["retail", "finance", "supply_chain", "inventory"])
def test_builtin_datasets_pass_schema_validation(domain):
    registry = DatasetRegistry()
    df = registry.load_dataset(domain)
    schema = get_domain_schema(domain)
    assert schema["domain"] == domain

    schema_res = validate_schema(df, domain=domain)
    assert schema_res["is_valid"] is True
    assert schema_res["missing_columns"] == []
    assert schema_res["type_mismatches"] == []


def test_schema_and_rule_validation_catches_violations():
    bad_finance = pd.DataFrame({
        "Transaction_ID": ["TXN1", "TXN1"],  # duplicate ID
        "Transaction_Date": ["2025-01-01", "not-a-date"],  # bad date
        "Customer_ID": ["C1", "C2"],
        "Transaction_Type": ["Debit", "Unknown"],  # invalid category
        "Category": ["Travel", "Food"],
        "Amount_INR": [-50.0, 100.0],  # negative amount
        "Payment_Method": ["UPI", "Card"],
        "Region": ["North", "South"],
        "Merchant_Risk_Score": [1.5, 0.2],  # > 1.0
        "Fraud_Flag": [0, 3],  # invalid flag
    })

    schema_res = validate_schema(bad_finance, domain="finance")
    assert schema_res["is_valid"] is False
    assert any(m["column"] == "Transaction_Date" for m in schema_res["type_mismatches"])

    rule_res = validate_rules(bad_finance, domain="finance")
    assert rule_res["is_valid"] is False
    assert "Transaction_ID" in rule_res["column_violations"]
    assert "Amount_INR" in rule_res["column_violations"]
    assert "Merchant_Risk_Score" in rule_res["column_violations"]
    assert "Fraud_Flag" in rule_res["column_violations"]


def test_supply_chain_date_ordering_rule():
    df = pd.DataFrame({
        "Shipment_ID": ["S1"],
        "Order_Date": ["2025-02-10"],
        "Delivery_Date": ["2025-02-05"],  # earlier than Order_Date
        "Region": ["North"],
        "Carrier": ["DTDC"],
        "Transport_Mode": ["Road"],
        "Distance_KM": [100],
        "Quantity": [10],
        "Unit_Cost": [20.0],
        "Freight_Cost": [150.0],
        "Delivery_Days": [2],
        "On_Time": [1],
    })
    rule_res = validate_rules(df, domain="supply_chain")
    assert rule_res["is_valid"] is False
    assert "Delivery_Date" in rule_res["column_violations"]


def test_consistent_pipeline_cleans_retail_sample_and_preserves_original():
    registry = DatasetRegistry()
    raw_retail = registry.load_dataset("retail")
    raw_snapshot = raw_retail.copy()

    prepared_df, report = run_domain_pipeline(
        raw_retail,
        domain="retail",
        config=PipelineConfig(scale_method="standard"),
    )

    # Original DataFrame remains untouched
    assert raw_retail.equals(raw_snapshot)
    assert report["domain"] == "retail"
    assert report["metadata_before"]["total_missing"] == 1
    assert report["metadata_before"]["duplicate_rows"] == 1
    assert report["metadata_after"]["total_missing"] == 0
    assert report["metadata_after"]["duplicate_rows"] == 0
    assert report["audit"]["missing_resolved"] == 1
    assert report["audit"]["duplicates_removed"] == 1
    assert report["scaler_fitted"] is True

    diff = compare_metadata(report["metadata_before"], report["metadata_after"])
    assert diff["missing_resolved"] == 1
    assert diff["duplicates_resolved"] == 1


def test_pipeline_standardizes_dates_for_other_domains():
    registry = DatasetRegistry()
    for domain in ["finance", "supply_chain", "inventory"]:
        df = registry.load_dataset(domain)
        prepared_df, report = run_domain_pipeline(df, domain=domain)
        assert report["schema_validation"]["is_valid"] is True
        assert report["rule_validation"]["is_valid"] is True
        assert report["analytics_readiness" if "analytics_readiness" in report else "readiness_after"]["analytics_ready"] is True


def test_readiness_checks_for_analytics_and_ai_workflows():
    registry = DatasetRegistry()

    # Finance classification readiness
    finance_df = registry.load_dataset("finance")
    fin_readiness = check_dataset_readiness(
        finance_df,
        domain="finance",
        task="classification",
        target="Fraud_Flag",
    )
    assert fin_readiness["overall_ready"] is True
    assert fin_readiness["status"] == "ready"
    assert fin_readiness["readiness_score"] >= 80

    # Leakage warning when ID column is passed in ML features
    leakage_check = check_ai_readiness(
        finance_df,
        task="classification",
        target="Fraud_Flag",
        features=["Transaction_ID", "Amount_INR"],
        domain="finance",
    )
    assert any("data leakage" in w.lower() for w in leakage_check["warnings"])

    # Supply chain regression readiness
    sc_df = registry.load_dataset("supply_chain")
    sc_readiness = check_ai_readiness(sc_df, task="regression", target="Delivery_Days", domain="supply_chain")
    assert sc_readiness["ready"] is True

    # Inventory forecasting readiness
    inv_df = registry.load_dataset("inventory")
    inv_readiness = check_ai_readiness(
        inv_df,
        task="forecasting",
        target="Units_Sold",
        date_column="Date",
        domain="inventory",
    )
    assert inv_readiness["ready"] is True

    # Dirty dataset fails AI readiness until cleaned
    retail_df = registry.load_dataset("retail")
    analytics_check = check_analytics_readiness(retail_df, domain="retail")
    assert analytics_check["ready"] is True
    assert len(analytics_check["warnings"]) >= 1

    dirty_ai = check_ai_readiness(retail_df, task="regression", target="Sales", domain="retail")
    assert dirty_ai["ready"] is False
    assert any("missing values" in issue.lower() for issue in dirty_ai["blocking_issues"])


def test_dataset_service_and_api_handlers(tmp_path):
    service = DatasetService(storage=DatasetStorage(storage_root=tmp_path))
    assert len(service.list_domains()) == 4
    assert len(service.list_datasets()) == 4

    pipeline_out = service.run_pipeline_for_registered("retail", save_prepared=True)
    assert pipeline_out["saved_path"] is not None
    assert pipeline_out["readiness_after"]["analytics_ready"] is True

    # Direct FastAPI endpoint handler checks
    assert len(list_domains()["domains"]) == 4
    assert get_schema("finance")["domain"] == "finance"
    assert len(list_datasets()["datasets"]) == 4
    assert dataset_metadata("inventory")["domain"] == "inventory"
    assert dataset_readiness("finance", task="classification", target="Fraud_Flag")["overall_ready"] is True

    api_pipe = run_registered_pipeline(PipelineRunRequest(dataset_id="finance", task="classification", target="Fraud_Flag"))
    assert api_pipe["readiness_after"]["overall_ready"] is True
