"""
Data Cleaning and Preprocessing Interface
=========================================
AI-Powered Visual Data Analytics and Business Intelligence Platform
Member 3: Data Cleaning and Preprocessing Studio (pages/cleaning.py)

A modern, high-performance Business Intelligence SaaS interface for comprehensive
data cleaning, validation, outlier treatment, and feature preprocessing.
"""

from datetime import datetime
import io
import os
from typing import Any, Dict, List
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# Import core preprocessing module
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

# ----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & STYLING
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Data Cleaning Studio | BI Platform",
    page_icon="🧹",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Premium SaaS Custom Styling
CUSTOM_CSS = """
<style>
    /* Global Typography & Background Accents */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Header Container */
    .bi-header-container {
        padding: 1.2rem 1.8rem;
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border-radius: 12px;
        margin-bottom: 1.5rem;
        border: 1px solid #334155;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    .bi-header-title {
        color: #f8fafc;
        font-size: 1.75rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.025em;
    }
    .bi-header-subtitle {
        color: #94a3b8;
        font-size: 0.95rem;
        margin-top: 0.35rem;
        margin-bottom: 0;
    }
    
    /* KPI Metric Cards */
    .bi-kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .bi-kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);
    }
    .bi-kpi-label {
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748b;
        margin-bottom: 0.4rem;
    }
    .bi-kpi-value {
        font-size: 1.85rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.1;
    }
    .bi-kpi-subtext {
        font-size: 0.8rem;
        color: #059669;
        margin-top: 0.3rem;
        font-weight: 500;
    }
    
    /* Section Headers */
    .bi-section-heading {
        font-size: 1.2rem;
        font-weight: 600;
        color: #1e293b;
        margin-top: 0.8rem;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Audit Log Badges */
    .bi-badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        font-size: 0.75rem;
        font-weight: 600;
        border-radius: 9999px;
        background-color: #e0e7ff;
        color: #3730a3;
    }
    
    /* Streamlit Tab Customization */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 8px 16px;
        border-radius: 8px 8px 0px 0px;
        font-weight: 500;
    }
    .stTabs [data-baseweb="tab"] {
    color: #1f2937 !important;
    background-color: #e5e7eb !important;
}

.stTabs [data-baseweb="tab"] p {
    color: #1f2937 !important;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background-color: #2563eb !important;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] p {
    color: white !important;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# 2. SESSION STATE INITIALIZATION & LOGGING
# ----------------------------------------------------------------------------

def init_session_state():
    """Ensure all required session-state keys are initialized."""
    if "original_df" not in st.session_state:
        st.session_state["original_df"] = None
    if "cleaned_df" not in st.session_state:
        st.session_state["cleaned_df"] = None
    if "cleaning_history" not in st.session_state:
        st.session_state["cleaning_history"] = []


def record_operation(action: str, description: str, details: Dict[str, Any] = None):
    """Log an operation to the audit trail in session state."""
    init_session_state()
    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action": action,
        "description": description,
        "details": details or {},
    }
    st.session_state["cleaning_history"].append(log_entry)


def reset_to_original():
    """Reset cleaned DataFrame to a fresh copy of original dataset."""
    if st.session_state.get("original_df") is not None:
        st.session_state["cleaned_df"] = st.session_state["original_df"].copy(deep=True)
        st.session_state["cleaning_history"] = []
        record_operation("Reset Dataset", "Restored cleaned dataset to the original uploaded state.")
        st.toast("Dataset successfully restored to original state!", icon="🔄")


def load_sample_dataset():
    """Load default sample dataset for testing when Member 2 upload is pending."""
    sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample_sales.csv")
    if os.path.exists(sample_path):
        df = pd.read_csv(sample_path)
    else:
        # Fallback in-memory dataset
        df = pd.DataFrame({
            "Order_ID": ["ORD-1001", "ORD-1002", "ORD-1003", "ORD-1002", "ORD-1004"],
            "Product": ["Laptop", "Mouse", "Desk Chair", "Mouse", "Monitor"],
            "Category": ["Electronics", "Electronics", "Furniture", "Electronics", None],
            "Price": [1200.0, 25.5, 150.0, 25.5, 300.0],
            "Quantity": [2, 5, -2, 5, 2],
            "Revenue": [2400.0, 127.5, -300.0, 127.5, 600.0],
            "Region": ["North", "East", "South", "East", "West"],
            "Order_Date": ["2024-01-10", "2024-01-11", "2024-01-12", "2024-01-11", "invalid_date"],
        })
    st.session_state["original_df"] = df.copy(deep=True)
    st.session_state["cleaned_df"] = df.copy(deep=True)
    st.session_state["cleaning_history"] = []
    record_operation("Loaded Sample Dataset", f"Loaded sample sales dataset with {len(df)} rows and {len(df.columns)} columns.")
    st.toast("Sample Sales Dataset loaded successfully!", icon="✅")


init_session_state()

# Receive dataset uploaded by Member 2
if st.session_state.get("uploaded_df") is not None:
    uploaded_df = st.session_state["uploaded_df"]

    if (
        st.session_state.get("original_df") is None
        or st.session_state.get("uploaded_filename")
        != st.session_state.get("cleaning_filename")
    ):
        st.session_state["original_df"] = uploaded_df.copy(deep=True)
        st.session_state["cleaned_df"] = uploaded_df.copy(deep=True)
        st.session_state["cleaning_history"] = []
        st.session_state["cleaning_filename"] = (
            st.session_state.get("uploaded_filename")
        )


# ----------------------------------------------------------------------------
# 3. TOP BANNER & ACTION BAR
# ----------------------------------------------------------------------------

header_col1, header_col2 = st.columns([3, 1])
with header_col1:
    st.markdown(
        """
        <div class="bi-header-container">
            <h1 class="bi-header-title">Data Cleaning & Preprocessing Studio</h1>
            <p class="bi-header-subtitle">
                Member 3 Responsibilities • Dynamic Pipeline • Missing Value Imputation • Outlier Detection • Feature Scaling
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with header_col2:
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    if st.button("🔄 Reset to Original", help="Reset all cleaned data and operations to original upload", use_container_width=True):
        reset_to_original()
        st.rerun()

    # Fallback loader if no dataset present
    if st.session_state["original_df"] is None:
        if st.button("📦 Load Sample Sales Data", type="primary", use_container_width=True):
            load_sample_dataset()
            st.rerun()


# ----------------------------------------------------------------------------
# 4. DATASET AVAILABILITY CHECK & FALLBACK
# ----------------------------------------------------------------------------

if st.session_state["original_df"] is None:
    st.info(
        """
        ### ℹ️ Awaiting Uploaded Dataset from Member 2
        
        The CSV/Excel upload module (`st.session_state['original_df']`) is managed by Member 2.
        
        To preview and test all data cleaning and preprocessing functions immediately:
        - Click **'Load Sample Sales Data'** above, or
        - Upload a temporary CSV/Excel file below for testing.
        """
    )
    temp_file = st.file_uploader("Upload test dataset (CSV or Excel)", type=["csv", "xlsx", "xls"])
    if temp_file is not None:
        try:
            if temp_file.name.endswith(".csv"):
                uploaded_df = pd.read_csv(temp_file)
            else:
                uploaded_df = pd.read_excel(temp_file)
            st.session_state["original_df"] = uploaded_df.copy(deep=True)
            st.session_state["cleaned_df"] = uploaded_df.copy(deep=True)
            st.session_state["cleaning_history"] = []
            record_operation("Uploaded Test File", f"Loaded file '{temp_file.name}' with {len(uploaded_df)} rows.")
            st.success(f"Successfully loaded '{temp_file.name}'!")
            st.rerun()
        except Exception as err:
            st.error(f"Error loading uploaded file: {str(err)}")
    st.stop()

# Ensure cleaned_df is available
if st.session_state["cleaned_df"] is None:
    st.session_state["cleaned_df"] = st.session_state["original_df"].copy(deep=True)

df_clean = st.session_state["cleaned_df"]
df_orig = st.session_state["original_df"]


# ----------------------------------------------------------------------------
# 5. HIGH-LEVEL KPI METRICS BAR
# ----------------------------------------------------------------------------

missing_info = detect_missing_values(df_clean)
dup_info = detect_duplicates(df_clean)

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
with kpi1:
    st.markdown(
        f"""
        <div class="bi-kpi-card">
            <div class="bi-kpi-label">Total Rows</div>
            <div class="bi-kpi-value">{len(df_clean):,}</div>
            <div class="bi-kpi-subtext">Original: {len(df_orig):,}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with kpi2:
    st.markdown(
        f"""
        <div class="bi-kpi-card">
            <div class="bi-kpi-label">Columns</div>
            <div class="bi-kpi-value">{len(df_clean.columns)}</div>
            <div class="bi-kpi-subtext">Features active</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with kpi3:
    st.markdown(
        f"""
        <div class="bi-kpi-card">
            <div class="bi-kpi-label">Missing Cells</div>
            <div class="bi-kpi-value">{missing_info['total_missing']:,}</div>
            <div class="bi-kpi-subtext">{missing_info['overall_missing_pct']}% of dataset</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with kpi4:
    st.markdown(
        f"""
        <div class="bi-kpi-card">
            <div class="bi-kpi-label">Duplicate Rows</div>
            <div class="bi-kpi-value">{dup_info['duplicate_count']:,}</div>
            <div class="bi-kpi-subtext">{dup_info['duplicate_percentage']}% duplicate</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with kpi5:
    st.markdown(
        f"""
        <div class="bi-kpi-card">
            <div class="bi-kpi-label">Pipeline Ops</div>
            <div class="bi-kpi-value">{len(st.session_state['cleaning_history'])}</div>
            <div class="bi-kpi-subtext">Cleaned state active</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# 6. MAIN APPLICATION TABS (THE 8 SECTIONS)
# ----------------------------------------------------------------------------

tabs = st.tabs([
    "1. Overview",
    "2. Missing Values",
    "3. Duplicates",
    "4. Data Types",
    "5. Invalid Values",
    "6. Outliers (IQR)",
    "7. Feature Scaling",
    "8. Audit & Export",
])


# ============================================================================
# SECTION 1: DATASET OVERVIEW
# ============================================================================
with tabs[0]:
    st.markdown('<div class="bi-section-heading">📊 Dataset Inspection & Previews</div>', unsafe_allow_html=True)

    view_col1, view_col2 = st.columns([1, 1])
    with view_col1:
        st.subheader("Current Cleaned Dataset")
        st.caption(f"Displaying top rows of active working dataset ({len(df_clean)} rows × {len(df_clean.columns)} columns)")
        st.dataframe(df_clean.head(15), use_container_width=True)

    with view_col2:
        st.subheader("Original Uploaded Dataset")
        st.caption(f"Immutable reference uploaded by Member 2 ({len(df_orig)} rows × {len(df_orig.columns)} columns)")
        st.dataframe(df_orig.head(15), use_container_width=True)

    st.markdown("---")
    st.subheader("Column Schema Summary")
    schema_df = get_column_types(df_clean)
    st.dataframe(schema_df, use_container_width=True)


# ============================================================================
# SECTION 2: MISSING VALUE ANALYSIS & IMPUTATION
# ============================================================================
with tabs[1]:
    st.markdown('<div class="bi-section-heading">🔍 Missing Value Detection & Imputation</div>', unsafe_allow_html=True)

    col_m1, col_m2 = st.columns([1, 1])

    with col_m1:
        st.subheader("Missing Value Summary")
        miss_summary = missing_info["summary_df"]
        st.dataframe(miss_summary, use_container_width=True)

    with col_m2:
        st.subheader("Missing Percentage by Feature")
        if not miss_summary.empty and miss_summary["missing_count"].sum() > 0:
            fig_miss = px.bar(
                miss_summary[miss_summary["missing_count"] > 0],
                x="column",
                y="missing_percentage",
                labels={"column": "Column", "missing_percentage": "Missing %"},
                title="Missing Value Distribution (%)",
                color="missing_percentage",
                color_continuous_scale="Reds",
            )
            fig_miss.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=320)
            st.plotly_chart(fig_miss, use_container_width=True)
        else:
            st.success("🎉 No missing values detected in the current dataset!")

    st.markdown("---")
    st.subheader("Missing Value Imputation Tool")
    st.caption("Apply Scikit-learn SimpleImputer with Mean, Median, Mode, or Constant filling.")

    available_missing_cols = missing_info["columns_with_missing"]
    if not available_missing_cols:
        st.info("All columns currently contain complete data. No imputation required.")
    else:
        imp_form_col1, imp_form_col2, imp_form_col3 = st.columns([2, 1, 1])

        with imp_form_col1:
            selected_imp_cols = st.multiselect(
                "Select column(s) to impute:",
                options=available_missing_cols,
                default=[available_missing_cols[0]] if available_missing_cols else [],
            )

        with imp_form_col2:
            impute_method = st.selectbox(
                "Imputation Strategy:",
                options=["Mean", "Median", "Mode", "Constant"],
                help="Mean/Median: Numerical only. Mode: Numerical and Categorical.",
            )

        fill_val = None
        with imp_form_col3:
            if impute_method == "Constant":
                fill_val = st.text_input("Custom Fill Value:", value="Unknown")
            else:
                st.write("")  # Spacing
                st.write("")

        if st.button("Apply Imputation", type="primary"):
            if not selected_imp_cols:
                st.warning("Please select at least one column to impute.")
            else:
                try:
                    updated_df, rep = impute_missing_values(
                        df_clean,
                        columns=selected_imp_cols,
                        method=impute_method.lower(),
                        fill_value=fill_val,
                    )
                    st.session_state["cleaned_df"] = updated_df
                    record_operation(
                        f"Imputed Missing Values ({impute_method})",
                        f"Imputed {rep['values_imputed_count']} values across {len(rep['imputed_columns'])} columns: {', '.join(rep['imputed_columns'])}.",
                        rep,
                    )
                    st.success(f"Successfully imputed {rep['values_imputed_count']} missing values in {rep['imputed_columns']}!")
                    if rep.get("warnings"):
                        for w in rep["warnings"]:
                            st.warning(w)
                    st.rerun()
                except Exception as ex:
                    st.error(f"Imputation Error: {str(ex)}")


# ============================================================================
# SECTION 3: DUPLICATE RECORDS
# ============================================================================
with tabs[2]:
    st.markdown('<div class="bi-section-heading">📑 Duplicate Record Detection & Pruning</div>', unsafe_allow_html=True)

    dup_eval = detect_duplicates(df_clean)
    st.write(f"**Duplicate Count:** `{dup_eval['duplicate_count']}` rows ({dup_eval['duplicate_percentage']}% of dataset)")

    if dup_eval["duplicate_count"] > 0:
        st.subheader("Identified Duplicate Records")
        st.dataframe(dup_eval["duplicate_records"], use_container_width=True)

        dup_action_col1, dup_action_col2 = st.columns([1, 2])
        with dup_action_col1:
            keep_rule = st.radio("Keep occurrence:", options=["First", "Last"], horizontal=True)

        with dup_action_col2:
            st.markdown("<div style='height: 25px;'></div>", unsafe_allow_html=True)
            if st.button("🗑️ Remove All Duplicate Records", type="primary"):
                df_dedup, rem_count = remove_duplicates(df_clean, keep=keep_rule.lower())
                st.session_state["cleaned_df"] = df_dedup
                record_operation(
                    "Removed Duplicates",
                    f"Dropped {rem_count} duplicate rows (retained {keep_rule.lower()} occurrence).",
                    {"removed_count": rem_count, "keep": keep_rule.lower()},
                )
                st.success(f"Pruned {rem_count} duplicate rows!")
                st.rerun()
    else:
        st.success("🎉 No duplicate records found in the current dataset.")


# ============================================================================
# SECTION 4: DATA TYPE CORRECTION
# ============================================================================
with tabs[3]:
    st.markdown('<div class="bi-section-heading">⚙️ Dynamic Data Type Correction</div>', unsafe_allow_html=True)

    type_summary = get_column_types(df_clean)
    st.dataframe(type_summary, use_container_width=True)

    st.markdown("---")
    st.subheader("Cast Column Type")

    dt_col1, dt_col2, dt_col3 = st.columns([2, 2, 1])

    with dt_col1:
        selected_type_col = st.selectbox("Select Column to Convert:", options=df_clean.columns.tolist())

    with dt_col2:
        target_dtype = st.selectbox(
            "Select Target Type:",
            options=["numeric", "integer", "datetime", "string", "boolean", "category"],
        )

    date_fmt = None
    if target_dtype == "datetime":
        date_fmt = st.text_input("Optional Date Format (e.g., %Y-%m-%d, leave empty for auto):", value="")
        if not date_fmt.strip():
            date_fmt = None

    with dt_col3:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("Convert Type", type="primary"):
            df_converted, conv_rep = convert_column_type(
                df_clean,
                column=selected_type_col,
                target_type=target_dtype,
                date_format=date_fmt,
            )
            if conv_rep["success"]:
                st.session_state["cleaned_df"] = df_converted
                record_operation(
                    f"Converted Type: {selected_type_col}",
                    conv_rep["message"],
                    conv_rep,
                )
                if conv_rep["failed_count"] > 0:
                    st.warning(
                        f"Converted with warnings: {conv_rep['failed_count']} unparseable values were set to NaN. "
                        f"Sample invalid values: {conv_rep['failed_samples']}"
                    )
                else:
                    st.success(f"Successfully converted '{selected_type_col}' to {conv_rep['new_type']}!")
                st.rerun()
            else:
                st.error(conv_rep["message"])


# ============================================================================
# SECTION 5: INVALID VALUE HANDLING
# ============================================================================
with tabs[4]:
    st.markdown('<div class="bi-section-heading">🛡️ Configurable Invalid Value Detection</div>', unsafe_allow_html=True)
    st.caption("Configurable domain validation. Negative numbers are NOT flagged unless business logic dictates.")

    inv_col1, inv_col2, inv_col3 = st.columns([2, 1, 1])

    with inv_col1:
        target_inv_col = st.selectbox("Select Feature to Validate:", options=df_clean.columns.tolist(), key="inv_col_select")

    col_is_num = pd.api.types.is_numeric_dtype(df_clean[target_inv_col])

    with inv_col2:
        disallow_neg = False
        if col_is_num:
            disallow_neg = st.checkbox("Disallow Negative Values", value=True, help="E.g. for Quantity, Price, Age")

    with inv_col3:
        min_threshold = None
        max_threshold = None
        if col_is_num:
            enable_range = st.checkbox("Enable Min/Max Range Check", value=False)
            if enable_range:
                min_threshold = st.number_input("Minimum Allowed Value:", value=0.0)
                max_threshold = st.number_input("Maximum Allowed Value:", value=100000.0)

    # Run detection
    inv_results = detect_invalid_values(
        df_clean,
        column=target_inv_col,
        allow_negative=not disallow_neg,
        min_val=min_threshold,
        max_val=max_threshold,
    )

    st.markdown("---")
    st.write(f"**Invalid Values Detected in `{target_inv_col}`:** `{inv_results['invalid_count']}` records")

    if inv_results["invalid_count"] > 0:
        st.subheader("Flagged Invalid Records")
        inv_preview = inv_results["invalid_records"].copy()
        inv_preview["Violation Reason"] = [inv_results["reasons"].get(idx, "Invalid") for idx in inv_preview.index]
        st.dataframe(inv_preview, use_container_width=True)

        st.subheader("Invalid Value Resolution")
        act_col1, act_col2 = st.columns([2, 1])
        with act_col1:
            inv_action = st.selectbox(
                "Select Resolution Action:",
                options=[
                    "Replace with NaN (Recommended for subsequent imputation)",
                    "Drop Invalid Rows",
                    "Replace with Custom Value",
                ],
            )
            custom_replacement = None
            if "Custom Value" in inv_action:
                custom_replacement = st.text_input("Enter replacement value:", value="0")

        with act_col2:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            if st.button("Apply Resolution", type="primary"):
                action_key = (
                    "replace_with_nan" if "NaN" in inv_action
                    else "drop_rows" if "Drop" in inv_action
                    else "replace_with_value"
                )
                df_fixed, fix_count = handle_invalid_values(
                    df_clean,
                    column=target_inv_col,
                    invalid_indices=inv_results["invalid_indices"],
                    action=action_key,
                    replace_value=custom_replacement,
                )
                st.session_state["cleaned_df"] = df_fixed
                record_operation(
                    f"Resolved Invalid Values in {target_inv_col}",
                    f"Applied action '{action_key}' to {fix_count} invalid records in '{target_inv_col}'.",
                    {"column": target_inv_col, "count": fix_count, "action": action_key},
                )
                st.success(f"Resolved {fix_count} invalid records in '{target_inv_col}'!")
                st.rerun()
    else:
        st.success(f"No invalid values detected in column '{target_inv_col}' according to current rules.")


# ============================================================================
# SECTION 6: OUTLIER DETECTION USING IQR
# ============================================================================
with tabs[5]:
    st.markdown('<div class="bi-section-heading">🎯 Outlier Detection (Interquartile Range Method)</div>', unsafe_allow_html=True)

    st.info(
        """
        **IQR Formula:**  
        $$\\text{IQR} = Q3 - Q1$$  
        $$\\text{Lower Bound} = Q1 - (k \\times \\text{IQR}) \\quad | \\quad \\text{Upper Bound} = Q3 + (k \\times \\text{IQR})$$  
        *Standard threshold: $k = 1.5$. Extreme outlier threshold: $k = 3.0$.*
        """
    )

    outlier_col1, outlier_col2 = st.columns([1, 2])
    with outlier_col1:
        iqr_k = st.slider("IQR Multiplier (k):", min_value=1.0, max_value=3.0, value=1.5, step=0.1)

    outlier_report = detect_outliers_iqr(df_clean, multiplier=iqr_k)

    st.subheader("Outlier Summary by Numerical Feature")
    st.dataframe(outlier_report["summary_df"], use_container_width=True)

    # Box Plot Visualization
    num_cols_available = df_clean.select_dtypes(include=[np.number]).columns.tolist()
    if num_cols_available:
        st.subheader("Box Plot Outlier Visualizer")
        selected_box_col = st.selectbox("Select numerical column to inspect:", options=num_cols_available)
        fig_box = px.box(
            df_clean,
            y=selected_box_col,
            points="outliers",
            title=f"Box Plot & Outliers for {selected_box_col}",
        )
        fig_box.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=350)
        st.plotly_chart(fig_box, use_container_width=True)

    st.markdown("---")
    st.subheader("Selective Outlier Removal")
    st.caption("Outliers should never be removed automatically. Prune only with explicit confirmation.")

    affected_cols = outlier_report["summary_df"][outlier_report["summary_df"]["outlier_count"] > 0]["column"].tolist()

    if affected_cols:
        cols_to_prune = st.multiselect("Select columns from which to drop outlier records:", options=affected_cols)
        confirm_prune = st.checkbox("I confirm that I want to permanently remove these outlier records from the cleaned dataset.")

        if st.button("Prune Selected Outliers", type="primary"):
            if not cols_to_prune:
                st.warning("Please select at least one column.")
            elif not confirm_prune:
                st.error("Please tick the confirmation checkbox before removing outliers.")
            else:
                df_pruned, dropped_count = remove_outliers_iqr(df_clean, columns=cols_to_prune, multiplier=iqr_k)
                st.session_state["cleaned_df"] = df_pruned
                record_operation(
                    "Removed Outliers (IQR)",
                    f"Pruned {dropped_count} outlier rows based on columns: {', '.join(cols_to_prune)} (IQR multiplier={iqr_k}).",
                    {"dropped_count": dropped_count, "columns": cols_to_prune, "k": iqr_k},
                )
                st.success(f"Successfully pruned {dropped_count} outlier rows!")
                st.rerun()
    else:
        st.success("No outliers detected across numerical columns at the current IQR multiplier.")


# ============================================================================
# SECTION 7: FEATURE SCALING
# ============================================================================
with tabs[6]:
    st.markdown('<div class="bi-section-heading">⚖️ Feature Scaling (StandardScaler & MinMaxScaler)</div>', unsafe_allow_html=True)

    st.warning(
        """
        **CRITICAL MACHINE LEARNING BEST PRACTICE NOTE:**  
        In production machine learning workflows, feature scalers must only be fitted on training data 
        (`scaler.fit_transform(X_train)`) and then used to transform validation/test sets (`scaler.transform(X_test)`). 
        Fitting scalers across the full dataset prior to train/test splitting causes **data leakage**.
        """
    )

    numeric_features = df_clean.select_dtypes(include=[np.number]).columns.tolist()

    if not numeric_features:
        st.info("No numerical features available for scaling.")
    else:
        scale_col1, scale_col2 = st.columns([2, 1])

        with scale_col1:
            selected_scale_cols = st.multiselect(
                "Select Numerical Columns to Scale:",
                options=numeric_features,
                default=[numeric_features[0]] if numeric_features else [],
            )

        with scale_col2:
            scale_algo = st.selectbox(
                "Scaling Technique:",
                options=["StandardScaler (Mean=0, Std=1)", "MinMaxScaler (Range [0, 1])"],
            )

        if st.button("Apply Feature Scaling", type="primary"):
            if not selected_scale_cols:
                st.warning("Please choose at least one numerical column to scale.")
            else:
                method_key = "standard" if "Standard" in scale_algo else "minmax"
                try:
                    df_scaled, fitted_scaler, scale_stats = scale_features(
                        df_clean,
                        columns=selected_scale_cols,
                        method=method_key,
                    )
                    st.session_state["cleaned_df"] = df_scaled
                    record_operation(
                        f"Feature Scaling ({scale_algo})",
                        f"Scaled {len(selected_scale_cols)} columns using {scale_algo}: {', '.join(selected_scale_cols)}.",
                        scale_stats,
                    )
                    st.success(f"Successfully applied {scale_algo} to {selected_scale_cols}!")

                    st.subheader("Pre- vs Post-Scaling Statistics")
                    stats_rows = []
                    for col, vals in scale_stats["statistics"].items():
                        stats_rows.append({
                            "Feature": col,
                            "Pre Mean": vals["before"]["mean"],
                            "Post Mean": vals["after"]["mean"],
                            "Pre Std": vals["before"]["std"],
                            "Post Std": vals["after"]["std"],
                            "Pre Min": vals["before"]["min"],
                            "Post Min": vals["after"]["min"],
                            "Pre Max": vals["before"]["max"],
                            "Post Max": vals["after"]["max"],
                        })
                    st.dataframe(pd.DataFrame(stats_rows), use_container_width=True)
                    st.rerun()
                except Exception as ex:
                    st.error(f"Scaling error: {str(ex)}")


# ============================================================================
# SECTION 8: BEFORE-AND-AFTER COMPARISON & AUDIT TRAIL
# ============================================================================
with tabs[7]:
    st.markdown('<div class="bi-section-heading">📈 Before-and-After Comparison & Audit Dashboard</div>', unsafe_allow_html=True)

    audit = get_dataset_comparison(df_orig, df_clean, st.session_state["cleaning_history"])

    # High-impact metric cards
    c_card1, c_card2, c_card3, c_card4 = st.columns(4)
    with c_card1:
        st.metric(
            label="Total Rows",
            value=f"{audit['cleaned_rows']:,}",
            delta=f"{audit['rows_removed'] * -1:,} rows removed",
            delta_color="inverse",
        )
    with c_card2:
        st.metric(
            label="Missing Values",
            value=f"{audit['cleaned_missing']:,}",
            delta=f"{audit['missing_resolved'] * -1:,} resolved",
            delta_color="inverse",
        )
    with c_card3:
        st.metric(
            label="Duplicate Rows",
            value=f"{audit['cleaned_duplicates']:,}",
            delta=f"{audit['duplicates_removed'] * -1:,} dropped",
            delta_color="inverse",
        )
    with c_card4:
        st.metric(
            label="Operations Applied",
            value=f"{audit['operations_count']}",
        )

    st.markdown("---")
    st.subheader("Operations Audit Trail")
    if audit["operations_log"]:
        audit_records = []
        for op in audit["operations_log"]:
            audit_records.append({
                "Timestamp": op.get("timestamp", "-"),
                "Action": op.get("action", "-"),
                "Description": op.get("description", "-"),
            })
        st.dataframe(pd.DataFrame(audit_records), use_container_width=True)
    else:
        st.info("No cleaning operations have been performed yet.")

    st.markdown("---")
    st.subheader("Export Cleaned Dataset")
    st.caption("Download the processed dataset for downstream analysis (Member 4 Profiling / Member 5 Visualization / Member 6 Dashboard).")

    dl_col1, dl_col2 = st.columns(2)

    with dl_col1:
        csv_bytes = df_clean.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Cleaned Dataset (CSV)",
            data=csv_bytes,
            file_name=f"cleaned_dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with dl_col2:
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            df_clean.to_excel(writer, index=False, sheet_name="CleanedData")
        excel_bytes = excel_buffer.getvalue()
        st.download_button(
            label="📥 Download Cleaned Dataset (Excel .xlsx)",
            data=excel_bytes,
            file_name=f"cleaned_dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

