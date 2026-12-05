"""Domain-specific analytics for Retail, Finance, Supply Chain and Inventory.

Each domain has a small KPI set plus plain-language insights, built on top of the
generic profiling/statistics modules. The domain is detected from column names, or
it can be passed in explicitly.
"""
import pandas as pd

DOMAIN_COLUMNS = {
    "retail": {"Sales", "Quantity", "Product", "Category", "Region"},
    "finance": {"Amount_INR", "Transaction_Type", "Fraud_Flag", "Payment_Method"},
    "supply_chain": {"Freight_Cost", "Delivery_Days", "On_Time", "Carrier", "Transport_Mode"},
    "inventory": {"Opening_Stock", "Closing_Stock", "Reorder_Level", "Units_Sold", "Stock_Status"},
}
DOMAINS = list(DOMAIN_COLUMNS)


def detect_domain(df: pd.DataFrame):
    """Return the domain whose signature columns match best, or None."""
    cols = {str(c) for c in df.columns}
    scores = {d: len(sig & cols) for d, sig in DOMAIN_COLUMNS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] >= 3 else None


def _r(x, n=2):
    return None if pd.isna(x) else round(float(x), n)


def _top(df, group, value, agg="sum", n=3):
    s = df.groupby(group)[value].agg(agg).sort_values(ascending=False).head(n)
    return {str(k): _r(v) for k, v in s.items()}


def retail_analytics(df: pd.DataFrame) -> dict:
    total = df["Sales"].sum()
    kpis = {
        "total_sales": _r(total),
        "total_units": int(df["Quantity"].sum()),
        "avg_order_value": _r(df["Sales"].mean()),
        "avg_price_per_unit": _r(total / df["Quantity"].sum()) if df["Quantity"].sum() else None,
        "top_products": _top(df, "Product", "Sales"),
        "sales_by_category": _top(df, "Category", "Sales", n=10),
        "sales_by_region": _top(df, "Region", "Sales", n=10),
    }
    cat, reg = next(iter(kpis["sales_by_category"])), next(iter(kpis["sales_by_region"]))
    insights = [
        f"Total sales are {kpis['total_sales']:,} from {kpis['total_units']} units sold.",
        f"'{cat}' is the top category, with {kpis['sales_by_category'][cat] / total:.0%} of sales.",
        f"'{reg}' is the strongest region, with {kpis['sales_by_region'][reg] / total:.0%} of sales.",
        f"Best selling product by revenue: {next(iter(kpis['top_products']))}.",
    ]
    return {"kpis": kpis, "insights": insights}


def finance_analytics(df: pd.DataFrame) -> dict:
    amt = df["Amount_INR"]
    by_type = df.groupby("Transaction_Type")["Amount_INR"].sum()
    fraud = df["Fraud_Flag"].fillna(0).astype(int) == 1
    kpis = {
        "total_transactions": int(len(df)),
        "total_amount": _r(amt.sum()),
        "avg_transaction": _r(amt.mean()),
        "amount_by_type": {str(k): _r(v) for k, v in by_type.items()},
        "net_flow": _r(by_type.get("Credit", 0) - by_type.get("Debit", 0)),
        "fraud_count": int(fraud.sum()),
        "fraud_rate_pct": _r(fraud.mean() * 100),
        "fraud_amount": _r(amt[fraud].sum()),
        "avg_risk_score": _r(df["Merchant_Risk_Score"].mean()) if "Merchant_Risk_Score" in df else None,
        "top_categories": _top(df, "Category", "Amount_INR"),
        "payment_method_share_pct": {str(k): _r(v * 100, 1) for k, v in
                                     df["Payment_Method"].value_counts(normalize=True).items()},
    }
    insights = [
        f"{kpis['total_transactions']} transactions worth {kpis['total_amount']:,} INR in total.",
        f"{kpis['fraud_count']} transactions ({kpis['fraud_rate_pct']}%) are flagged as fraud, "
        f"worth {kpis['fraud_amount']:,} INR.",
        f"Net flow (credit minus debit) is {kpis['net_flow']:,} INR.",
        f"Highest spending category: {next(iter(kpis['top_categories']))}.",
        f"Most used payment method: {next(iter(kpis['payment_method_share_pct']))}.",
    ]
    if kpis["fraud_count"] and "Merchant_Risk_Score" in df:
        hi, lo = df.loc[fraud, "Merchant_Risk_Score"].mean(), df.loc[~fraud, "Merchant_Risk_Score"].mean()
        if hi > lo:
            insights.append(f"Fraud cases have a higher merchant risk score ({hi:.2f} vs {lo:.2f}).")
    return {"kpis": kpis, "insights": insights}


def supply_chain_analytics(df: pd.DataFrame) -> dict:
    on_time = df["On_Time"].fillna(0).astype(int) == 1
    by_carrier = df.groupby("Carrier").agg(on_time_pct=("On_Time", "mean"), avg_days=("Delivery_Days", "mean"))
    by_mode = df.groupby("Transport_Mode")["Freight_Cost"].mean().sort_values()
    kpis = {
        "total_shipments": int(len(df)),
        "on_time_rate_pct": _r(on_time.mean() * 100),
        "avg_delivery_days": _r(df["Delivery_Days"].mean()),
        "total_freight_cost": _r(df["Freight_Cost"].sum()),
        "avg_freight_per_unit": _r(df["Freight_Cost"].sum() / df["Quantity"].sum()) if df["Quantity"].sum() else None,
        "carrier_performance": {str(k): {"on_time_pct": _r(v.on_time_pct * 100), "avg_days": _r(v.avg_days)}
                                for k, v in by_carrier.iterrows()},
        "avg_freight_by_mode": {str(k): _r(v) for k, v in by_mode.items()},
        "late_shipments_by_region": {str(k): int(v) for k, v in
                                     df[~on_time].groupby("Region").size().sort_values(ascending=False).items()},
    }
    best = by_carrier["on_time_pct"].idxmax()
    worst = by_carrier["on_time_pct"].idxmin()
    insights = [
        f"{kpis['on_time_rate_pct']}% of {kpis['total_shipments']} shipments were on time; "
        f"average delivery takes {kpis['avg_delivery_days']} days.",
        f"Best carrier on punctuality: {best} ({by_carrier.loc[best, 'on_time_pct']:.0%}); "
        f"weakest: {worst} ({by_carrier.loc[worst, 'on_time_pct']:.0%}).",
        f"Cheapest transport mode on average freight: {by_mode.index[0]} ({by_mode.iloc[0]:,.2f}).",
    ]
    if kpis["late_shipments_by_region"]:
        insights.append(f"Most late shipments come from the {next(iter(kpis['late_shipments_by_region']))} region.")
    return {"kpis": kpis, "insights": insights}


def inventory_analytics(df: pd.DataFrame) -> dict:
    below = df["Closing_Stock"] < df["Reorder_Level"]
    stockout = df["Closing_Stock"] <= 0
    opening_avg = (df["Opening_Stock"] + df["Closing_Stock"]) / 2
    turnover = df["Units_Sold"].sum() / opening_avg.sum() if opening_avg.sum() else None
    value = (df["Closing_Stock"] * df["Unit_Price"]).sum() if "Unit_Price" in df else None
    kpis = {
        "total_records": int(len(df)),
        "total_units_sold": int(df["Units_Sold"].sum()),
        "stock_turnover_ratio": _r(turnover),
        "closing_stock_value": _r(value) if value is not None else None,
        "below_reorder_level": int(below.sum()),
        "below_reorder_pct": _r(below.mean() * 100),
        "stockouts": int(stockout.sum()),
        "avg_supplier_lead_time_days": _r(df["Supplier_Lead_Time_Days"].mean())
        if "Supplier_Lead_Time_Days" in df else None,
        "stock_status_counts": {str(k): int(v) for k, v in df["Stock_Status"].value_counts().items()},
        "units_sold_by_category": _top(df, "Category", "Units_Sold", n=10) if "Category" in df else {},
        "products_to_reorder": [str(p) for p in
                                df[below].groupby("Product").size().sort_values(ascending=False).head(5).index]
        if "Product" in df else [],
    }
    insights = [
        f"{kpis['below_reorder_level']} of {kpis['total_records']} records ({kpis['below_reorder_pct']}%) "
        f"closed below the reorder level.",
        f"Stock turnover ratio is {kpis['stock_turnover_ratio']}.",
    ]
    if kpis["stockouts"]:
        insights.append(f"{kpis['stockouts']} record(s) show a stockout.")
    if kpis["products_to_reorder"]:
        insights.append("Products most often below reorder level: " + ", ".join(kpis["products_to_reorder"]) + ".")
    if kpis["units_sold_by_category"]:
        insights.append(f"Fastest moving category: {next(iter(kpis['units_sold_by_category']))}.")
    return {"kpis": kpis, "insights": insights}


ANALYZERS = {
    "retail": retail_analytics,
    "finance": finance_analytics,
    "supply_chain": supply_chain_analytics,
    "inventory": inventory_analytics,
}


def domain_analytics(df: pd.DataFrame, domain: str = "auto") -> dict:
    """Run the domain KPIs and insights. domain: 'auto' or one of DOMAINS."""
    if domain in (None, "", "auto"):
        detected = detect_domain(df)
        if detected is None:
            raise ValueError("Could not detect the domain from the columns. Pass domain=" + "|".join(DOMAINS))
    elif domain in ANALYZERS:
        detected = domain
    else:
        raise ValueError(f"Unknown domain '{domain}'. Use auto or one of: {', '.join(DOMAINS)}")
    missing = sorted(DOMAIN_COLUMNS[detected] - {str(c) for c in df.columns})
    if missing and detected != "retail":
        raise ValueError(f"Missing columns for {detected}: {', '.join(missing)}")
    if detected == "retail" and not {"Sales", "Quantity", "Product", "Category", "Region"} <= set(df.columns):
        raise ValueError("Missing columns for retail: " + ", ".join(sorted(DOMAIN_COLUMNS["retail"] - set(df.columns))))
    result = ANALYZERS[detected](df)
    return {"domain": detected, "rows": int(len(df)), **result}
