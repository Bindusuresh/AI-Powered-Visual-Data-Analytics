import streamlit as st


if "selected_domain" not in st.session_state:
    st.session_state.selected_domain = "Retail & Sales"



left, right = st.columns([7, 2])

with left:
    st.markdown(
        '<div class="dv-eyebrow">YOUR ANALYTICS WORKSPACE</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        "# Your data. <span style='color:#2563EB;'>Clearer decisions.</span>",
        unsafe_allow_html=True
    )
    st.markdown(
        '<p class="dv-muted" style="font-size:16px;">'
        'A unified, AI-powered platform to explore, prepare, '
        'visualise and analyse data across business domains.'
        '</p>',
        unsafe_allow_html=True
    )

with right:
    st.write("")
    st.write("")
    st.page_link(
        "pages/upload.py",
        label="＋ Upload Dataset",
        icon="📤",
        use_container_width=True
    )

st.markdown('<hr class="dv-divider">', unsafe_allow_html=True)




st.markdown("### Select your business domain")
st.caption("Choose the domain you want to explore.")

domains = [
    ("🛍️", "Retail & Sales"),
    ("💳", "Finance"),
    ("🏥", "Healthcare"),
    ("📦", "Supply Chain")
]

domain_columns = st.columns(4)

for index, (emoji, domain) in enumerate(domains):
    with domain_columns[index]:
        is_selected = st.session_state.selected_domain == domain

        if st.button(
            f"{emoji}  {domain}",
            key=f"domain_{index}",
            type="primary" if is_selected else "secondary",
            use_container_width=True
        ):
            st.session_state.selected_domain = domain
            st.rerun()



st.write("")

st.markdown("""
<div class="dv-upload">
    <div class="dv-eyebrow">GET STARTED</div>
    <h2>Start with your dataset</h2>
    <p style="color:#526581; font-size:15px;">
        Upload your CSV or Excel file to discover patterns, identify
        data-quality issues and unlock meaningful insights.
    </p>
    <div style="
        background:#FFFFFF;
        border:1px dashed #78A7F8;
        border-radius:13px;
        padding:20px;
        margin-top:18px;
        text-align:center;
    ">
        <div style="font-size:30px;">☁️</div>
        <div style="font-weight:700; color:#1D4ED8;">
            Ready to explore your data?
        </div>
        <div style="font-size:13px; color:#64748B; margin-top:6px;">
            CSV • XLS • XLSX
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.write("")

upload_col, empty_col = st.columns([1, 3])

with upload_col:
    st.page_link(
        "pages/upload.py",
        label="Upload your dataset →",
        icon="📁",
        use_container_width=True
    )



st.markdown("### Explore the platform")
st.caption("Everything you need to move from raw data to useful insights.")

features = [
    {
        "icon": "🧹",
        "title": "Data Quality",
        "description": (
            "Detect missing values, duplicates, outliers "
            "and inconsistencies. Prepare clean, analysis-ready data."
        ),
        "page": "pages/cleaning.py"
    },
    {
        "icon": "📊",
        "title": "Interactive Visuals",
        "description": (
            "Explore patterns, relationships and trends "
            "through dynamic, interactive visualisations."
        ),
        "page": "pages/dashboard.py"
    },
    {
        "icon": "🧠",
        "title": "Predictive Analytics",
        "description": (
            "Explore forecasting, predictive models and "
            "anomaly detection when your data supports them."
        ),
        "page": "pages/prediction.py"
    },
    {
        "icon": "💬",
        "title": "AI Data Assistant",
        "description": (
            "Ask questions about your active dataset and "
            "receive evidence-based answers."
        ),
        "page": "pages/ai_assistant.py"
    }
]

feature_columns = st.columns(4)

for index, feature in enumerate(features):
    with feature_columns[index]:
        st.markdown(f"""
        <div class="dv-card">
            <div class="dv-icon">{feature["icon"]}</div>
            <h3>{feature["title"]}</h3>
            <p>{feature["description"]}</p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        st.page_link(
            feature["page"],
            label="Explore →",
            use_container_width=True
        )



st.write("")
st.markdown('<hr class="dv-divider">', unsafe_allow_html=True)

st.markdown("### Your workspace at a glance")

dataset_name = st.session_state.get("active_dataset_name")

if dataset_name:
    dataset_status = f"Active dataset: {dataset_name}"
else:
    dataset_status = "No dataset uploaded yet."

summary_columns = st.columns(3)

summary_cards = [
    {
        "icon": "🗄️",
        "title": "Dataset",
        "value": "Connected" if dataset_name else "—",
        "description": dataset_status
    },
    {
        "icon": "📈",
        "title": "Analyses",
        "value": str(st.session_state.get("analysis_count", "—")),
        "description": "Your analysis activity will appear here."
    },
    {
        "icon": "🕒",
        "title": "Recent activity",
        "value": "Workspace",
        "description": "Your recent actions will appear here."
    }
]

for index, card in enumerate(summary_cards):
    with summary_columns[index]:
        st.markdown(f"""
        <div class="dv-card">
            <div style="font-size:22px;">{card["icon"]}</div>
            <div style="
                color:#64748B;
                font-size:13px;
                font-weight:600;
                margin-top:8px;
            ">{card["title"]}</div>
            <div style="
                color:#14213D;
                font-size:27px;
                font-weight:800;
                margin:5px 0;
            ">{card["value"]}</div>
            <p>{card["description"]}</p>
        </div>
        """, unsafe_allow_html=True)



st.write("")
st.markdown("""
<div style="
    text-align:center;
    color:#94A3B8;
    font-size:12px;
    padding:20px 0 0 0;
">
    DATAVISTA · AI-POWERED VISUAL DATA ANALYTICS
</div>
""", unsafe_allow_html=True)
