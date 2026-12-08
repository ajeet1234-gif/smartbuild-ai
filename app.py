import streamlit as st
import pandas as pd
import joblib
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="SmartBuild AI | Cost Estimator",
    page_icon="🏗️",
    layout="wide"
)

# ---------------- MODERN UI STYLE ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

.stApp {
    background: linear-gradient(135deg, #F4F7F4 0%, #EAF1EC 100%);
    color: #1C3328;
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif;
    color: #173D2B;
}

.hero {
    background: linear-gradient(120deg, #173D2B 0%, #2D6548 100%);
    padding: 2.2rem 2.5rem;
    border-radius: 24px;
    color: white;
    margin-bottom: 1.5rem;
    box-shadow: 0 14px 35px rgba(23, 61, 43, 0.15);
}

.hero h1 {
    color: white;
    font-size: 2.3rem;
    margin-bottom: 0.35rem;
}

.hero p {
    color: #DCEBE1;
    font-size: 1.05rem;
    margin-bottom: 0;
}

.section-card {
    background: rgba(255, 255, 255, 0.88);
    border: 1px solid #DCE7DE;
    border-radius: 20px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 8px 24px rgba(31, 60, 43, 0.05);
}

div[data-testid="stForm"] {
    background: rgba(255, 255, 255, 0.9);
    border: 1px solid #DCE7DE;
    border-radius: 20px;
    padding: 1.5rem;
}

label, .stSelectbox label, .stNumberInput label {
    color: #294B38 !important;
    font-weight: 600 !important;
}

div[data-baseweb="select"] > div,
div[data-testid="stNumberInput"] input {
    border-radius: 10px;
    border-color: #C9D9CC;
    background-color: #FBFDFC;
}

div.stButton > button,
div[data-testid="stFormSubmitButton"] button {
    background: #24583B;
    color: white;
    border: 0;
    border-radius: 12px;
    min-height: 3rem;
    font-weight: 700;
    transition: 0.2s ease;
}

div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] button:hover {
    background: #173D2B;
    color: white;
    transform: translateY(-1px);
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #DCE7DE;
    border-radius: 18px;
    padding: 1.3rem;
}

div[data-testid="stMetricValue"] {
    color: #1C6B43;
    font-weight: 800;
}

hr {
    border-color: #DCE7DE;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD MODEL ----------------
MODEL_PATH = Path(__file__).parent / "smartbuild_cost_model.pkl"

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)

try:
    model = load_model()
except Exception as e:
    st.error(f"Model load nahi hua: {e}")
    st.stop()

# ---------------- DROPDOWN OPTIONS ----------------
# In values ko apne training dataset ki exact categories se match karna.
CITY_OPTIONS = [
    "Delhi",
    "Mumbai",
    "Bengaluru",
    "Hyderabad",
    "Chennai",
    "Pune",
    "Kolkata",
    "Ahmedabad",
    "Jaipur",
    "Lucknow"
]

BUILDING_OPTIONS = [
    "Residential",
    "Commercial",
    "Industrial"
]

CONSTRUCTION_OPTIONS = [
    "RCC",
    "Load Bearing",
    "Steel Frame",
    "Precast"
]

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>🏗️ SmartBuild AI</h1>
    <p>Intelligent construction cost estimation — plan smarter, build better.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("### Project details")
st.write("Apne project ki details select ya enter karein.")

# ---------------- INPUT FORM ----------------
with st.form("construction_form"):
    left, right = st.columns(2, gap="large")

    with left:
        st.markdown("#### 📍 Location & Building")
        city = st.selectbox("City", CITY_OPTIONS)
        building_type = st.selectbox("Building Type", BUILDING_OPTIONS)
        construction_type = st.selectbox(
            "Construction Type",
            CONSTRUCTION_OPTIONS
        )

        floors = st.number_input(
            "Number of Floors",
            min_value=1,
            max_value=100,
            value=2,
            step=1
        )

    with right:
        st.markdown("#### 📐 Area & Timeline")
        plot_area_sqft = st.number_input(
            "Plot Area (sq ft)",
            min_value=1,
            value=1000,
            step=100
        )

        builtup_area_sqft = st.number_input(
            "Built-up Area (sq ft)",
            min_value=1,
            value=2000,
            step=100
        )

        planned_duration_days = st.number_input(
            "Planned Duration (days)",
            min_value=1,
            value=180,
            step=10
        )

    submitted = st.form_submit_button(
        "Estimate Construction Cost",
        use_container_width=True
    )

# ---------------- PREDICTION ----------------
if submitted:
    input_data = pd.DataFrame([{
        "city": city,
        "building_type": building_type,
        "floors": floors,
        "plot_area_sqft": plot_area_sqft,
        "builtup_area_sqft": builtup_area_sqft,
        "construction_type": construction_type,
        "planned_duration_days": planned_duration_days
    }])

    st.markdown("---")
    st.markdown("### Your estimate")

    try:
        prediction = model.predict(input_data)[0]

        st.metric(
            label="Estimated Construction Cost",
            value=f"₹{prediction:,.0f}"
        )

        with st.expander("View submitted project details"):
            st.dataframe(input_data, use_container_width=True)

    except Exception as e:
        st.error(f"Prediction error: {e}")
        st.info(
            "Check that dropdown values match the categories used during "
            "model training, and that the saved model was retrained without "
            "planned_budget."
        )

st.markdown("---")
st.caption("SmartBuild AI • AI-assisted construction cost estimation")