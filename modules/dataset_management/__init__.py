"""
Dataset Management Package
==========================
Member 3 (Milestone 3): Dataset registry, schema/metadata management,
validation rules, readiness checks, and managed storage across four
business domains (retail, finance, supply_chain, inventory).
"""

from modules.dataset_management.dataset_metadata import (
    DOMAIN_SCHEMAS,
    compare_metadata,
    get_domain_schema,
    get_supported_domains,
    infer_dataset_metadata,
    infer_logical_type,
)
from modules.dataset_management.dataset_registry import (
    DatasetEntry,
    DatasetRegistry,
    load_dataframe_from_path,
    resolve_domain,
)
from modules.dataset_management.dataset_storage import DatasetStorage
from modules.dataset_management.dataset_validation import (
    check_ai_readiness,
    check_analytics_readiness,
    check_dataset_readiness,
    validate_rules,
    validate_schema,
)

__all__ = [
    "DOMAIN_SCHEMAS",
    "DatasetEntry",
    "DatasetRegistry",
    "DatasetStorage",
    "get_supported_domains",
    "get_domain_schema",
    "infer_logical_type",
    "infer_dataset_metadata",
    "compare_metadata",
    "load_dataframe_from_path",
    "resolve_domain",
    "validate_schema",
    "validate_rules",
    "check_analytics_readiness",
    "check_ai_readiness",
    "check_dataset_readiness",
]
