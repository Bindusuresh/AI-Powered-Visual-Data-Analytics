
import streamlit as st

# --------------------------------------------------
# DATAVISTA — MAIN APPLICATION
# --------------------------------------------------

st.set_page_config(
    page_title="DataVista | AI Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# GLOBAL STYLING
# --------------------------------------------------

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background-color: #f5f7fc;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101d38 0%, #172b4d 100%);
    }

    [data-testid="stSidebar"] * {
        color: #edf3ff;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #d3def0;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    .brand-title {
        font-size: 27px;
        font-weight: 800;
        color: white;
        letter-spacing: -1px;
    }

    .brand-subtitle {
        color: #9db2d2;
        font-size: 11px;
        letter-spacing: 2px;
    }

    .sidebar-note {
        color: #9db2d2;
        font-size: 12px;
        line-height: 1.6;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e7ebf3;
        padding: 18px;
        border-radius: 14px;
    }

    div.stButton > button {
        border-radius: 9px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# PLACEHOLDER PAGE GENERATOR
# --------------------------------------------------

def make_placeholder(title, description, icon):
    def page():
        st.title(f"{icon} {title}")
        st.write(description)

        st.divider()

        st.info(
            f"The {title} module is part of the DataVista workspace. "
            "This module is currently under development and will be available in a future release. "
        
        )

        st.markdown("### Module status")
        st.caption("Waiting for module implementation.")

    return page


# --------------------------------------------------
# PAGE REGISTRATION
# --------------------------------------------------

home = st.Page(
    "pages/home.py",
    title="Home",
    icon="🏠",
    url_path="home",
    default=True
)

upload = st.Page(
    make_placeholder(
        "Upload Dataset",
        "Import CSV and Excel files into your analytics workspace.",
        "📤"
    ),
    title="Upload",
    icon="📤",
    url_path="upload"
)

cleaning = st.Page(
    make_placeholder(
        "Data Cleaning",
        "Clean missing values, duplicates and inconsistent data.",
        "🧹"
    ),
    title="Cleaning",
    icon="🧹",
    url_path="cleaning"
)

profiling = st.Page(
    make_placeholder(
        "Data Profiling",
        "Explore dataset structure, statistics and data quality.",
        "🔍"
    ),
    title="Profiling",
    icon="🔍",
    url_path="profiling"
)

visualization = st.Page(
    make_placeholder(
        "Visualization",
        "Create charts, graphs and interactive visual reports.",
        "📈"
    ),
    title="Visualization",
    icon="📈",
    url_path="visualization"
)

dashboard = st.Page(
    make_placeholder(
        "Analytics Dashboard",
        "Explore key performance indicators and analytical insights.",
        "📊"
    ),
    title="Dashboard",
    icon="📊",
    url_path="dashboard"
)

reports = st.Page(
    make_placeholder(
        "Reports",
        "Generate and access analytical reports.",
        "📑"
    ),
    title="Reports",
    icon="📑",
    url_path="reports"
)

ai_assistant = st.Page(
    make_placeholder(
        "AI Assistant",
        "Get AI-powered assistance with your data analysis.",
        "🤖"
    ),
    title="AI Assistant",
    icon="🤖",
    url_path="ai-assistant"
)


# --------------------------------------------------
# SIDEBAR BRANDING
# --------------------------------------------------

st.sidebar.markdown(
    """
    <div style="padding: 12px 5px 25px 5px;">
        <div class="brand-title">▥ DataVista</div>
        <div class="brand-subtitle">AI DATA ANALYTICS PLATFORM</div>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()
st.sidebar.caption("YOUR WORKSPACE")


# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

navigation = st.navigation({
    "MAIN": [home],

    "DATA WORKSPACE": [
        upload,
        cleaning,
        profiling,
        visualization,
        dashboard
    ],

    "INTELLIGENCE": [
        ai_assistant,
        reports
    ]
})


# --------------------------------------------------
# SIDEBAR FOOTER
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.markdown(
    """
    <div class="sidebar-note">
        Transform raw data into meaningful decisions.<br><br>
        <b>DATAVISTA</b><br>
        AI-Powered Analytics Workspace
    </div>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

navigation.run()
