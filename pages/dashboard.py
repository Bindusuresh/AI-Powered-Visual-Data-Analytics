"""Interactive analytics dashboard (Member 5).

Upload a CSV or pick one of the four sample business datasets to see
domain KPIs, descriptive statistics, the correlation heatmap, recommended
charts with interactive filters, and plain-language business insights.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

from modules.analytics.business_insights import generate_insights
from modules.analytics.correlation import heatmap_figure
from modules.analytics.domain_analytics import detect_domain, domain_analytics
from modules.analytics.statistics import descriptive_statistics
from modules.visualization.chart_recommender import recommend_charts
from modules.visualization.dashboard_filters import apply_filters, available_filters
from modules.visualization.visualization import build_chart

ROOT = Path(__file__).resolve().parent.parent

SAMPLE_DATASETS = {
    "Retail": "datasets/retail/sample_sales.csv",
    "Finance": "datasets/finance/financial_transactions.csv",
    "Inventory": "datasets/inventory/inventory_management.csv",
    "Supply Chain": "datasets/supply_chain/supply_chain_shipments.csv",
}


def load_data() -> pd.DataFrame:
    choice = st.selectbox("Sample dataset", ["Upload my own CSV"] + list(SAMPLE_DATASETS))
    if choice == "Upload my own CSV":
        uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
        if uploaded is None:
            st.info("Upload a CSV, or pick one of the sample datasets above.")
            st.stop()
        return pd.read_csv(uploaded)
    return pd.read_csv(ROOT / SAMPLE_DATASETS[choice])


def filter_controls(df: pd.DataFrame) -> dict:
    """Sidebar widgets built from the available filters; returns chosen filters."""
    chosen = {}
    controls = available_filters(df)
    if not controls:
        return chosen
    st.sidebar.subheader("Filters")
    for col, spec in controls.items():
        if spec["type"] == "select":
            picked = st.sidebar.multiselect(col, spec["options"])
            if picked:
                chosen[col] = picked
        elif spec["type"] == "range":
            lo, hi = float(spec["min"]), float(spec["max"])
            if lo < hi:
                val = st.sidebar.slider(col, lo, hi, (lo, hi))
                if val != (lo, hi):
                    chosen[col] = {"min": val[0], "max": val[1]}
    return chosen


def main():
    st.title("📊 Analytics Dashboard")
    st.caption("Intelligent analytics for Retail, Finance, Inventory and Supply Chain datasets.")

    df = load_data()
    domain = detect_domain(df)
    st.markdown(f"**{len(df)} rows × {len(df.columns)} columns**"
                + (f" · detected domain: **{domain.replace('_', ' ').title()}**" if domain
                   else " · domain not detected (generic analytics shown)"))

    filters = filter_controls(df)
    filtered = apply_filters(df, filters) if filters else df
    if filters:
        st.info(f"Filters active: showing {len(filtered)} of {len(df)} rows.")

    overview, charts, statistics = st.tabs(["Overview", "Recommended charts", "Statistics"])

    with overview:
        if domain:
            out = domain_analytics(filtered, domain)
            st.subheader("Key performance indicators")
            items = [(n, v) for n, v in out["kpis"].items() if isinstance(v, (int, float))]
            for i in range(0, len(items), 4):
                for col, (name, value) in zip(st.columns(4), items[i:i + 4]):
                    col.metric(name.replace("_", " ").title(), f"{value:,}")
            st.subheader("Business insights")
            for insight in out["insights"]:
                st.markdown(f"- {insight}")
        st.subheader("Data insights")
        for insight in generate_insights(filtered):
            st.markdown(f"- {insight}")

    with charts:
        recs = recommend_charts(filtered)
        if not recs:
            st.warning("No chart recommendations for this data.")
        else:
            labels = [f"{r['chart']}: {r['x'] or ''}{' vs ' + r['y'] if r['y'] else ''}"
                      for r in recs]
            pick = st.selectbox("Recommended charts", range(len(recs)),
                                format_func=lambda i: labels[i])
            rec = recs[pick]
            st.caption(rec["reason"])
            fig = build_chart(filtered, rec["chart"], rec["x"], rec["y"])
            if fig is not None:
                st.plotly_chart(fig, use_container_width=True)

    with statistics:
        stats = descriptive_statistics(filtered)
        if stats:
            st.subheader("Descriptive statistics")
            st.dataframe(pd.DataFrame(stats).T.round(3), use_container_width=True)
        fig = heatmap_figure(filtered)
        if fig is not None:
            st.subheader("Correlation heatmap")
            st.plotly_chart(fig, use_container_width=True)


main()
