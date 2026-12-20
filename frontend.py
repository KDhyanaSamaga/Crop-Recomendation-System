"""Streamlit interface for the Karnataka crop recommendation API."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import streamlit as st


st.set_page_config(
    page_title="Karnataka Crop Advisor",
    page_icon="🌾",
    layout="wide",
)

# Static CSS only; prediction data is always rendered with Streamlit's text APIs.
st.markdown(
    """
    <style>
    :root {
        --primary: #1f6b45;
        --deep: #123d2b;
        --surface: #f4f8f1;
        --ink: #1b3024;
    }
    .stApp {
        background: linear-gradient(160deg, #f2f8ee 0%, #fbfcf8 52%, #edf5e9 100%);
        color: var(--ink);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stSidebar"] { background: #e7f1e4; }
    h1, h2, h3 { color: var(--deep); }
    div[data-testid="stMarkdownContainer"] h4 {
        color: #123d2b !important;
        font-size: 1.15rem;
        font-weight: 750;
        letter-spacing: 0.01em;
        background: #e3f0df;
        border-left: 5px solid #1f6b45;
        border-radius: 7px;
        padding: 0.55rem 0.75rem;
        margin: 0.3rem 0 0.8rem;
    }
    div[data-testid="stWidgetLabel"],
    div[data-testid="stWidgetLabel"] *,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stSelectbox"] [data-baseweb="select"] * {
        color: #111111 !important;
        font-weight: 600;
        opacity: 1 !important;
    }
    div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background: var(--primary);
        color: white;
        border: 0;
        border-radius: 10px;
        min-height: 2.8rem;
        font-weight: 650;
    }
    div.stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {
        background: var(--deep);
        color: white;
        border: 0;
    }
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #d9e7d5;
        border-radius: 14px;
        padding: 1rem 1.2rem;
        box-shadow: 0 5px 18px rgba(25, 67, 42, 0.07);
    }
    div[data-testid="stMetric"] *,
    div[data-testid="stAlert"] * {
        color: #111111 !important;
        opacity: 1 !important;
    }
    div[data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.88);
        border: 1px solid #d9e7d5;
        border-radius: 16px;
        padding: 1.2rem;
    }
    a { color: #17613d !important; }
    @media (max-width: 768px) {
        [data-testid="stAppViewContainer"] .main .block-container {
            padding: 1rem 0.8rem 2rem;
        }
        div[data-testid="stHorizontalBlock"] {
            flex-direction: column;
            gap: 0.65rem;
        }
        div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
            width: 100% !important;
            flex: 1 1 auto !important;
        }
        div[data-testid="stForm"] { padding: 0.8rem; }
        h1 { font-size: 1.8rem !important; }
        div[data-testid="stMetric"] { padding: 0.85rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌾 Karnataka Crop Advisor")
st.write(
    "Get a crop recommendation based on your field conditions, soil, season, and region."
)
st.caption("Designed for agricultural conditions across Karnataka, India.")

with st.form("crop_inputs"):
    st.subheader("Your field conditions")
    nutrient_col, climate_col, field_col = st.columns(3)

    with nutrient_col:
        st.markdown("#### Soil nutrients")
        nitrogen = st.number_input("Nitrogen (N)",min_value=0.0)
        phosphorus = st.number_input("Phosphorus (P)",min_value=0.0)
        potassium = st.number_input("Potassium (K)",min_value=0.0)

    with climate_col:
        st.markdown("#### Climate and soil")
        temperature = st.number_input("Temperature (°C)",min_value=-50.0)
        humidity = st.number_input("Humidity (%)",min_value=0.0)
        ph = st.number_input("Soil pH",min_value=0.0,max_value=14.0)
        rainfall = st.number_input("Rainfall (mm)",min_value=0.0)

    with field_col:
        st.markdown("#### Field details")
        region = st.selectbox(
            "Region", ["North Karnataka", "South Karnataka", "Malnad", "Coastal Karnataka"]
        )
        soil_type = st.selectbox("Soil type", ["Red", "Loamy", "Black", "Laterite", "Sandy","Alluvial"])
        season = st.selectbox("Season", ["Kharif", "Rabi", "Zaid"])

    submitted = st.form_submit_button("Get crop recommendation", type="primary", use_container_width=True)

if submitted:
    input_data = {
        "nitrogen": nitrogen,
        "phosphorus": phosphorus,
        "potassium": potassium,
        "temperature": temperature,
        "humidity": humidity,
        "ph": ph,
        "rainfall": rainfall,
        "region": region,
        "soil_type": soil_type,
        "season": season,
    }
    request = Request(
        "https://crop-recomendation-system-tc1k.onrender.com/predict_crop",
        data=json.dumps(input_data, allow_nan=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8", "Accept": "application/json"},
        method="POST",
    )

    try:
        with st.spinner("Finding a suitable crop..."):
            with urlopen(request, timeout=15) as response:
                result = json.loads(response.read().decode("utf-8"))

        crop = result.get("predicted_crop") if isinstance(result, dict) else None
        if isinstance(crop, str) and crop.strip():
            st.subheader("Your recommendation")
            st.metric(label="Recommended crop", value=crop.strip().title())
            st.caption("Use this as a starting point and consider local agronomy advice.")
        else:
            st.error("The recommendation service returned an unexpected response.")
    except HTTPError as exc:
        # Avoid displaying server internals or request details in the interface.
        st.error(f"The recommendation service returned an error (HTTP {exc.code}). Please try again.")
    except (URLError, TimeoutError, ConnectionError):
        st.error("Could not reach the recommendation service. Check that the backend is running.")
    except (json.JSONDecodeError, UnicodeDecodeError):
        st.error("The recommendation service returned an unreadable response. Please try again.")

st.divider()
st.caption("Developed by K Dhyana Samaga")
st.markdown(
    "Dataset: [Karnataka Crop Dataset on Kaggle](https://www.kaggle.com/datasets/rmeghaganesh/karnataka-crop-dataset-for-ml-models)  \n"
    "Developer: [GitHub — KDhyanaSamaga](https://github.com/KDhyanaSamaga)"
)
