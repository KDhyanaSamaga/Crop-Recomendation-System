"""Streamlit interface for the crop recommendation API."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import streamlit as st


DEFAULT_API_URL = os.getenv("CROP_API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="Crop Recommendation System")
st.title("Crop Recommendation System")
st.write("Enter your field conditions to get a crop recommendation.")

with st.sidebar:
    st.subheader("Backend connection")
    api_url = st.text_input("API base URL", value=DEFAULT_API_URL).strip().rstrip("/")
    st.caption("Start the backend with `uvicorn backend:app --reload`.")

with st.form("crop_inputs"):
    st.subheader("Field conditions")
    col1, col2, col3 = st.columns(3)
    with col1:
        nitrogen = st.number_input("Nitrogen (N)", min_value=0.0, value=0.0, step=1.0)
        temperature = st.number_input("Temperature (degrees C)", value=25.0, step=0.5)
        soil_type = st.selectbox(
            "Soil type", ["Alluvial", "Black", "Laterite", "Loamy", "Red", "Sandy"]
        )
    with col2:
        phosphorus = st.number_input("Phosphorus (P)", min_value=0.0, value=0.0, step=1.0)
        humidity = st.number_input("Humidity (%)", min_value=0.0, max_value=100.0, value=50.0, step=1.0)
        season = st.selectbox("Season", ["Kharif", "Rabi", "Zaid"])
    with col3:
        potassium = st.number_input("Potassium (K)", min_value=0.0, value=0.0, step=1.0)
        ph = st.number_input("Soil pH", min_value=0.0, max_value=14.0, value=6.5, step=0.1)
        rainfall = st.number_input("Rainfall (mm)", min_value=0.0, value=100.0, step=1.0)

    region = st.selectbox(
        "Region",
        ["Coastal Karnataka", "Malnad", "North Karnataka", "South Karnataka"],
    )
    submitted = st.form_submit_button("Recommend crop", type="primary", use_container_width=True)

if submitted:
    if not api_url:
        st.error("Enter the backend API URL in the sidebar.")
    else:
        payload = {
            "nitrogen": nitrogen,
            "phosphorus": phosphorus,
            "potassium": potassium,
            "temperature": temperature,
            "humidity": humidity,
            "ph": ph,
            "rainfall": rainfall,
            "soil_type": soil_type,
            "season": season,
            "region": region,
        }
        request = Request(
            f"{api_url}/predict_crop",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )

        try:
            with st.spinner("Getting your crop recommendation..."):
                with urlopen(request, timeout=15) as response:
                    result = json.loads(response.read().decode("utf-8"))

            crop = result.get("predicted_crop") if isinstance(result, dict) else None
            if crop:
                st.success(f"Recommended crop: **{crop}**")
            else:
                st.error("The backend response did not include a crop recommendation.")
        except HTTPError as exc:
            try:
                detail = json.loads(exc.read().decode("utf-8")).get("detail", str(exc))
            except (json.JSONDecodeError, UnicodeDecodeError):
                detail = str(exc)
            st.error(f"The backend returned an error ({exc.code}): {detail}")
        except (URLError, TimeoutError, ConnectionError) as exc:
            st.error(
                "Could not reach the backend. Make sure it is running at "
                f"`{api_url}`. Details: {exc}"
            )
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            st.error(f"The backend returned an invalid JSON response: {exc}")
