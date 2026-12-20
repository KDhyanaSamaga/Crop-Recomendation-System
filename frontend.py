"""Streamlit interface for the Karnataka crop recommendation API."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import streamlit as st


st.set_page_config(page_title="Karnataka Crop Advisor", layout="wide")

# Static CSS gives the app its own high-contrast palette in either OS theme.
st.markdown(
    """
    <style>
    :root {
        --ink: #1d2934;
        --navy: #26394b;
        --slate: #465761;
        --copper: #98634a;
        --copper-hover: #784832;
        --paper: #f3f0e8;
        --card: #fffefa;
        --line: #d9d3c7;
    }
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: var(--paper) !important;
        color: var(--ink) !important;
    }
    [data-testid="stHeader"] { background: var(--paper) !important; }
    [data-testid="stSidebar"] { background: #e8e3d9 !important; }
    .stApp h1, .stApp h2, .stApp h3 { color: var(--navy) !important; }
    .stApp p, .stApp li, .stApp label { color: var(--ink) !important; }
    div[data-testid="stCaptionContainer"],
    div[data-testid="stCaptionContainer"] * { color: var(--slate) !important; }
    .hero-panel {
        min-height: 285px;
        display: flex;
        align-items: flex-end;
        padding: 2rem 2.2rem;
        margin: 0.2rem 0 1.4rem;
        border: 1px solid rgba(255, 254, 250, 0.35);
        border-radius: 18px;
        overflow: hidden;
        background-image:
            linear-gradient(90deg, rgba(29, 41, 52, 0.92) 0%, rgba(29, 41, 52, 0.72) 48%, rgba(29, 41, 52, 0.16) 100%),
            url("https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=2000&q=85");
        background-position: center;
        background-size: cover;
        box-shadow: 0 12px 30px rgba(29, 41, 52, 0.12);
    }
    .hero-panel h1 {
        color: #fffefa !important;
        font-size: clamp(2rem, 4vw, 3.15rem);
        letter-spacing: -0.035em;
        margin: 0.25rem 0 0.65rem;
    }
    .hero-panel p { color: #fffefa !important; max-width: 650px; margin: 0; }
    .hero-panel .hero-kicker {
        color: #f0c6a8 !important;
        font-size: 0.78rem;
        font-weight: 750;
        letter-spacing: 0.13em;
        text-transform: uppercase;
    }
    div[data-testid="stMetric"] [data-testid="stMetricLabel"] {
        color: var(--slate) !important;
        font-size: 0.88rem;
        font-weight: 650;
    }
    .process-card {
        height: 100%;
        padding: 1rem 1.1rem;
        background: #e8e3d9;
        border: 1px solid var(--line);
        border-radius: 12px;
    }
    .process-card strong { color: var(--navy); }
    .process-card p { color: var(--slate) !important; margin: 0.45rem 0 0; }
    div[data-testid="stMarkdownContainer"] h4 {
        color: var(--navy) !important;
        font-size: 1.15rem;
        font-weight: 750;
        letter-spacing: 0.01em;
        background: #e8e3d9;
        border-left: 5px solid var(--copper);
        border-radius: 7px;
        padding: 0.55rem 0.75rem;
        margin: 0.3rem 0 0.8rem;
    }
    div[data-testid="stWidgetLabel"],
    div[data-testid="stWidgetLabel"] *,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stSelectbox"] [data-baseweb="select"] *,
    div[data-testid="stNumberInput"] button {
        color: var(--ink) !important;
        font-weight: 600;
        opacity: 1 !important;
    }
    div[data-testid="stNumberInput"] [data-baseweb="input"],
    div[data-testid="stNumberInput"] [data-baseweb="input"] > div,
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div,
    div[data-testid="stNumberInput"] input {
        background: var(--card) !important;
        border-color: var(--line) !important;
    }
    div.stButton > button, div[data-testid="stFormSubmitButton"] > button {
        background: #245f4a !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border: 1px solid #245f4a !important;
        border-radius: 10px;
        min-height: 2.8rem;
        font-weight: 650;
        opacity: 1 !important;
    }
    div.stButton > button *,
    div[data-testid="stFormSubmitButton"] > button * {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 1 !important;
    }
    div.stButton > button:hover,
    div[data-testid="stFormSubmitButton"] > button:hover,
    div.stButton > button:focus,
    div[data-testid="stFormSubmitButton"] > button:focus {
        background: #194638 !important;
        border-color: #194638 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    div[data-testid="stMetric"] {
        background: var(--card) !important;
        border: 1px solid var(--line) !important;
        border-radius: 14px;
        padding: 1rem 1.2rem;
        box-shadow: 0 5px 18px rgba(29, 41, 52, 0.08);
    }
    div[data-testid="stMetric"] *,
    div[data-testid="stAlert"] * {
        color: var(--ink) !important;
        opacity: 1 !important;
    }
    div[data-testid="stAlert"] {
        background: #eee9de !important;
        border: 1px solid var(--line) !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: var(--navy) !important;
        font-weight: 750;
    }
    div[data-testid="stForm"] {
        background: var(--card) !important;
        border: 1px solid var(--line) !important;
        border-radius: 16px;
        padding: 1.2rem;
    }
    a { color: var(--copper-hover) !important; }
    a:hover { color: var(--navy) !important; }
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
        .hero-panel {
            min-height: 245px;
            padding: 1.4rem;
            background-position: 58% center;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <section class="hero-panel" aria-label="Karnataka Crop Advisor introduction">
        <div>
            <p class="hero-kicker">Field planning, made clearer</p>
            <h1>Karnataka Crop Advisor</h1>
            <p>Explore a data-based crop suggestion using your soil readings, local conditions, and growing season.</p>
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)

overview_a, overview_b, overview_c = st.columns(3)
overview_a.metric("Crop categories", "39", help="Crop labels represented in the supplied dataset.")
overview_b.metric("Karnataka regions", "4", help="The dataset groups districts into four regions.")
overview_c.metric("Growing seasons", "3", help="Kharif, Rabi, and Zaid.")

st.markdown("### Build a field profile")
st.write(
    "Enter measured nutrient and climate values, then choose the soil type, season, and region that best match your field."
)

with st.form("crop_inputs"):
    st.subheader("Field conditions")
    nutrient_col, climate_col, field_col = st.columns(3)

    with nutrient_col:
        st.markdown("#### Soil nutrients")
        nitrogen = st.number_input("Nitrogen (N)", min_value=0.0, max_value=300.0, value=0.0)
        phosphorus = st.number_input("Phosphorus (P)", min_value=0.0, max_value=120.0, value=0.0)
        potassium = st.number_input("Potassium (K)", min_value=0.0, max_value=250.0, value=0.0)

    with climate_col:
        st.markdown("#### Climate and soil")
        temperature = st.number_input("Temperature (degrees C)", min_value=-0.0, max_value=50.0, value=25.0)
        humidity = st.number_input("Humidity (%)", min_value=0.0, max_value=100.0, value=50.0)
        ph = st.number_input("Soil pH", min_value=0.0, max_value=14.0, value=7.0)
        rainfall = st.number_input("Rainfall (mm)", min_value=0.0, max_value=4000.0, value=152.4)

    with field_col:
        st.markdown("#### Field details")
        region = st.selectbox(
            "Region", ["North Karnataka", "South Karnataka", "Malnad", "Coastal Karnataka"]
        )
        soil_type = st.selectbox(
            "Soil type", ["Red", "Loamy", "Black", "Laterite", "Sandy", "Alluvial"]
        )
        season = st.selectbox("Season", ["Kharif", "Rabi", "Zaid"])

    submitted = st.form_submit_button(
        "Get crop recommendation", type="primary", use_container_width=True
    )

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
            st.caption("This result is based on the values submitted above.")
        else:
            st.error("The recommendation service returned an unexpected response.")
    except HTTPError as exc:
        st.error(f"The recommendation service returned an error (HTTP {exc.code}). Please try again.")
    except (URLError, TimeoutError, ConnectionError):
        st.error("Could not reach the recommendation service. Please try again later.")
    except (json.JSONDecodeError, UnicodeDecodeError):
        st.error("The recommendation service returned an unreadable response. Please try again.")

st.markdown("### How to use the result")
step_a, step_b, step_c = st.columns(3)
with step_a:
    st.markdown(
        '<div class="process-card"><strong>01 - Describe the field</strong><p>Use recent soil readings and the closest matching region, soil, and season.</p></div>',
        unsafe_allow_html=True,
    )
with step_b:
    st.markdown(
        '<div class="process-card"><strong>02 - Review the model output</strong><p>The service compares your profile with patterns learned from the supplied dataset.</p></div>',
        unsafe_allow_html=True,
    )
with step_c:
    st.markdown(
        '<div class="process-card"><strong>03 - Check local conditions</strong><p>Consider water, soil tests, weather, crop rotation, and local expertise.</p></div>',
        unsafe_allow_html=True,
    )

st.divider()
st.caption("Developed by K Dhyana Samaga")
st.markdown(
    "Dataset: [Karnataka Crop Dataset on Kaggle](https://www.kaggle.com/datasets/rmeghaganesh/karnataka-crop-dataset-for-ml-models)  \n"
    "Developer: [GitHub - KDhyanaSamaga](https://github.com/KDhyanaSamaga) | "
    "Hero photo: [Unsplash](https://unsplash.com/license)"
)
st.warning(
    "This is a prediction only. Please consult an agricultural expert before making crop decisions."
)
