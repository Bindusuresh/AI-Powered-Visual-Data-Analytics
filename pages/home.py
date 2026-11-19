
import streamlit as st

# --------------------------------------------------
# DATAVISTA — HOME PAGE
# --------------------------------------------------

st.markdown("""
<style>
    .welcome {
        color: #71809b;
        font-size: 14px;
        font-weight: 600;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .hero {
        background: linear-gradient(120deg, #142747, #244b80);
        border-radius: 20px;
        padding: 48px 45px;
        color: white;
        margin-top: 12px;
        margin-bottom: 30px;
    }

    .hero h1 {
        color: white;
        font-size: 43px;
        font-weight: 800;
        letter-spacing: -1.5px;
        margin-bottom: 12px;
    }

    .hero p {
        color: #d3e0f3;
        font-size: 16px;
        line-height: 1.8;
        max-width: 650px;
    }

    .hero-tag {
        display: inline-block;
        background: rgba(255,255,255,0.13);
        border: 1px solid rgba(255,255,255,0.2);
        border-radius: 30px;
        padding: 7px 15px;
        font-size: 12px;
        margin-bottom: 20px;
        color: #e2edff;
    }

    .section-heading {
        color: #172b4d;
        font-size: 23px;
        font-weight: 800;
        margin-top: 35px;
        margin-bottom: 5px;
    }

    .section-subtitle {
        color: #7c8aa3;
        font-size: 13px;
        margin-bottom: 22px;
    }

    .feature-card {
        background: white;
        border: 1px solid #e7ebf3;
        border-radius: 15px;
        padding: 22px;
        min-height: 170px;
        margin-bottom: 12px;
    }

    .feature-icon {
        font-size: 27px;
        margin-bottom: 13px;
    }

    .feature-title {
        color: #1b2e4d;
        font-size: 16px;
        font-weight: 700;
        margin-bottom: 8px;
    }

    .feature-description {
        color: #78869d;
        font-size: 12px;
        line-height: 1.7;
    }

    .workflow {
        background: white;
        border: 1px solid #e7ebf3;
        border-radius: 15px;
        padding: 25px;
        margin-top: 20px;
    }

    .workflow-step {
        text-align: center;
        padding: 12px 5px;
    }

    .workflow-number {
        color: #3769b2;
        font-size: 12px;
        font-weight: 800;
    }

    .workflow-name {
        color: #253b5e;
        font-size: 13px;
        font-weight: 700;
        margin-top: 7px;
    }

    .footer {
        color: #9aa6b8;
        font-size: 11px;
        text-align: center;
        margin-top: 55px;
        padding: 15px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# WELCOME SECTION
# --------------------------------------------------

st.markdown(
    '<div class="welcome">YOUR INTELLIGENT DATA WORKSPACE</div>',
    unsafe_allow_html=True
)

st.markdown("""
<div class="hero">
    <div class="hero-tag">✦ AI-POWERED ANALYTICS PLATFORM</div>
    <h1>Welcome to DataVista.</h1>
    <p>
        Turn complex datasets into clear insights.
        Explore, clean, analyze and visualize your data
        through one intelligent analytics workspace.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# WORKSPACE STATUS
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Your Workspace</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">Your analytics journey starts here.</div>',
    unsafe_allow_html=True
)

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Dataset Status", "Not loaded")

with c2:
    st.metric("Analysis Status", "Not started")

with c3:
    st.metric("Workspace", "Ready")


# --------------------------------------------------
# FEATURE CARDS
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">Explore Your Tools</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">'
    'Everything you need to transform raw data into insights.'
    '</div>',
    unsafe_allow_html=True
)

features = [
    (
        "📤",
        "Upload Data",
        "Import your CSV and Excel datasets to begin."
    ),
    (
        "🧹",
        "Data Cleaning",
        "Handle missing values, duplicates and inconsistencies."
    ),
    (
        "🔍",
        "Data Profiling",
        "Understand data distributions, structure and quality."
    ),
    (
        "📈",
        "Visualization",
        "Discover patterns through charts and visual analysis."
    ),
    (
        "📊",
        "Analytics Dashboard",
        "Explore key metrics and meaningful business insights."
    ),
    (
        "🤖",
        "AI Assistant",
        "Get intelligent assistance with your data."
    )
]

for start in range(0, len(features), 3):
    columns = st.columns(3)

    for column, feature in zip(
        columns,
        features[start:start + 3]
    ):
        icon, title, description = feature

        with column:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{icon}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-description">{description}</div>
            </div>
            """, unsafe_allow_html=True)



# --------------------------------------------------
# ANALYTICS WORKFLOW
# --------------------------------------------------

st.markdown(
    '<div class="section-heading">How DataVista Works</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-subtitle">'
    'A simple workflow from raw data to actionable insights.'
    '</div>',
    unsafe_allow_html=True
)

st.html("""
<div class="workflow">
    <div class="workflow-container">

        <div class="workflow-step">
            <div class="workflow-number">STEP 01</div>
            <div class="workflow-icon">📤</div>
            <div class="workflow-name">Upload</div>
        </div>

        <div class="workflow-arrow">→</div>

        <div class="workflow-step">
            <div class="workflow-number">STEP 02</div>
            <div class="workflow-icon">🧹</div>
            <div class="workflow-name">Clean</div>
        </div>

        <div class="workflow-arrow">→</div>

        <div class="workflow-step">
            <div class="workflow-number">STEP 03</div>
            <div class="workflow-icon">🔍</div>
            <div class="workflow-name">Analyze</div>
        </div>

        <div class="workflow-arrow">→</div>

        <div class="workflow-step">
            <div class="workflow-number">STEP 04</div>
            <div class="workflow-icon">📈</div>
            <div class="workflow-name">Visualize</div>
        </div>

        <div class="workflow-arrow">→</div>

        <div class="workflow-step">
            <div class="workflow-number">STEP 05</div>
            <div class="workflow-icon">💡</div>
            <div class="workflow-name">Insights</div>
        </div>

    </div>
</div>

<style>
.workflow-container {
    display: flex;
    align-items: center;
    justify-content: space-around;
    flex-wrap: wrap;
    gap: 12px;
    padding: 25px 10px;
}

.workflow-step {
    text-align: center;
    min-width: 100px;
}

.workflow-number {
    color: #3769b2;
    font-size: 11px;
    font-weight: 800;
}

.workflow-icon {
    font-size: 30px;
    margin: 12px 0;
}

.workflow-name {
    color: #253b5e;
    font-size: 14px;
    font-weight: 700;
}

.workflow-arrow {
    color: #a9b8ce;
    font-size: 24px;
    font-weight: 600;
}

.workflow {
    background: white;
    border: 1px solid #e7ebf3;
    border-radius: 15px;
    padding: 15px;
}
</style>
""")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer">
    DATAVISTA · AI-POWERED VISUAL DATA ANALYTICS<br>
    Transforming Data into Decisions.
</div>
""", unsafe_allow_html=True)
