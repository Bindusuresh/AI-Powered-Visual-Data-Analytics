"""Tests for domain-specific analytics on the four sample datasets. Run: python -m pytest tests/test_domain_analytics.py"""
from pathlib import Path

import pandas as pd
import pytest

from modules.analytics.domain_analytics import detect_domain, domain_analytics

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "retail": "datasets/retail/sample_sales.csv",
    "finance": "datasets/finance/financial_transactions.csv",
    "supply_chain": "datasets/supply_chain/supply_chain_shipments.csv",
    "inventory": "datasets/inventory/inventory_management.csv",
}


@pytest.mark.parametrize("domain,path", FILES.items())
def test_detect_and_analyze(domain, path):
    df = pd.read_csv(ROOT / path)
    assert detect_domain(df) == domain
    out = domain_analytics(df)
    assert out["domain"] == domain
    assert out["rows"] == len(df)
    assert out["kpis"] and out["insights"]


def test_unknown_domain_rejected():
    with pytest.raises(ValueError):
        domain_analytics(pd.DataFrame({"a": [1]}), "unknown")
