import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="DataVista | AI Data Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# GLOBAL STYLING
# --------------------------------------------------

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #F5F7FC;
    color: #14213D;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

/* Main content spacing */
.block-container {
    padding: 2rem 2.5rem 3rem 2.5rem;
    max-width: 1600px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101D38 0%, #14294B 100%);
    border-right: 1px solid #243858;
}

[data-testid="stSidebar"] * {
    color: #F4F7FC;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #D8E2F2;
}

/* Sidebar navigation */
[data-testid="stSidebarNav"] {
    padding-top: 1rem;
}

[data-testid="stSidebarNav"] a {
    border-radius: 10px;
    margin: 4px 0;
}

/* Buttons */
.stButton > button {
    border-radius: 10px;
    border: 1px solid #DCE5F2;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    border-color: #2563EB;
    color: #2563EB;
}

/* Primary buttons */
.stButton > button[kind="primary"] {
    background: #2563EB;
    border: none;
    color: white;
}

/* Headings */
h1, h2, h3 {
    color: #14213D;
    letter-spacing: -0.5px;
}

/* Cards */
.dv-card {
    background: #FFFFFF;
    border: 1px solid #E5EAF3;
    border-radius: 16px;
    padding: 22px;
    height: 100%;
    box-shadow: 0 4px 16px rgba(20, 33, 61, 0.04);
    transition: all 0.2s ease;
}

.dv-card:hover {
    border-color: #BBD2FF;
    box-shadow: 0 8px 24px rgba(37, 99, 235, 0.08);
    transform: translateY(-2px);
}

.dv-card h3 {
    font-size: 1.05rem;
    margin: 8px 0;
    color: #14213D;
}

.dv-card p {
    color: #64748B;
    font-size: 0.91rem;
    line-height: 1.55;
    margin-bottom: 0;
}

.dv-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 43px;
    height: 43px;
    border-radius: 12px;
    font-size: 21px;
    background: #EAF1FF;
}

.dv-muted {
    color: #64748B;
}

.dv-eyebrow {
    color: #2563EB;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 1.2px;
    text-transform: uppercase;
}

.dv-upload {
    background: linear-gradient(120deg, #EFF6FF, #F8FAFF);
    border: 1px solid #C9DCFF;
    border-radius: 18px;
    padding: 28px;
}

.dv-upload h2 {
    margin-top: 0;
}

.dv-divider {
    border: none;
    border-top: 1px solid #E5EAF3;
    margin: 24px 0;
}

[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border: 1px solid #E5EAF3;
    border-radius: 14px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR BRANDING
# --------------------------------------------------

with st.sidebar:
    st.markdown("""
    <div style="padding: 12px 4px 22px 4px;">
        <div style="font-size: 27px; font-weight: 800;">
            <span style="color:#60A5FA;">▥</span> DataVista
        </div>
        <div style="font-size: 12px; color:#B8C7DF;">
            AI DATA ANALYTICS PLATFORM
        </div>
    </div>
    <hr style="border-color:#304363;">
    """, unsafe_allow_html=True)

    st.caption("EXPLORE YOUR DATA")

    st.markdown("""
    <div style="font-size:12px; color:#AFC2DF; padding-top:18px;">
        Turn raw data into meaningful decisions.
    </div>
    """, unsafe_allow_html=True)


# --------------------------------------------------
# APPLICATION NAVIGATION
# --------------------------------------------------

pages = [
    st.Page(
        "pages/home.py",
        title="Overview",
        icon="🏠",
        default=True
    ),
    st.Page(
        "pages/upload.py",
        title="Upload Dataset",
        icon="📤"
    ),
    st.Page(
        "pages/cleaning.py",
        title="Data Cleaning",
        icon="🧹"
    ),
    st.Page(
        "pages/profiling.py",
        title="Data Profiling",
        icon="🔎"
    ),
    st.Page(
        "pages/dashboard.py",
        title="Visualisations",
        icon="📊"
    ),
    st.Page(
        "pages/prediction.py",
        title="Predictions",
        icon="🤖"
    ),
    st.Page(
        "pages/ai_assistant.py",
        title="AI Assistant",
        icon="💬"
    ),
    st.Page(
        "pages/reports.py",
        title="Reports",
        icon="📄"
    ),
]

navigation = st.navigation(pages)
navigation.run()