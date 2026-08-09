# app/streamlit_app.py
# Streamlit frontend — user facing web interface
# Run with: streamlit run app/streamlit_app.py

import sys
from pathlib import Path
import streamlit as st
import requests
import base64
from PIL import Image
import io

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import API_PORT

# ── Page Config ────────────────────────────────────────────
st.set_page_config(
    page_title = "DermoLens AI",
    page_icon  = "🔬",
    layout     = "centered"
)

# ── API URL ────────────────────────────────────────────────
API_URL = f"http://localhost:{API_PORT}"

# ── Header ─────────────────────────────────────────────────
st.title("🔬 DermoLens AI")
st.markdown(
    "**Explainable skin lesion classification** using EfficientNet-B3, "
    "Grad-CAM visual explanations, and automated severity grading."
)
st.divider()

# ── Sidebar ────────────────────────────────────────────────
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This system classifies dermoscopic skin lesion images into **7 categories**:
    
    | Code | Disease |
    |------|---------|
    | nv   | Melanocytic Nevi |
    | mel  | Melanoma |
    | bkl  | Benign Keratosis |
    | bcc  | Basal Cell Carcinoma |
    | akiec| Actinic Keratosis |
    | vasc | Vascular Lesions |
    | df   | Dermatofibroma |
    
    ---
    **Model:** EfficientNet-B3  
    **Dataset:** HAM10000 (10,015 images)  
    **Test Accuracy:** 80.17%  
    **Melanoma Recall:** 75%
    """)

    st.divider()
    st.warning(
        "⚠️ This tool is for research and educational purposes only. "
        "It is not a substitute for professional medical diagnosis."
    )

# ── Check API Health ───────────────────────────────────────
try:
    health = requests.get(f"{API_URL}/health", timeout=3)
    if health.status_code == 200:
        st.success("✅ Model server is running")
    else:
        st.error("❌ Model server returned an error")
except Exception:
    st.error(
        "❌ Cannot connect to the model server. "
        "Please start FastAPI first: `uvicorn app.main:app --reload`"
    )
    st.stop()

st.divider()

# ── Image Upload ───────────────────────────────────────────
st.subheader("📤 Upload a Dermoscopic Image")
uploaded_file = st.file_uploader(
    "Choose a JPG or PNG image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    # Show uploaded image
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image", use_container_width=True)

    st.divider()

    # ── Run Prediction ─────────────────────────────────────
    with st.spinner("🔄 Analysing image..."):
        try:
            # Send image to FastAPI backend
            uploaded_file.seek(0)
            response = requests.post(
                f"{API_URL}/predict",
                files={"file": (uploaded_file.name, uploaded_file, uploaded_file.type)},
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()

                # ── Results ───────────────────────────────
                st.subheader("📊 Results")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        label = "Predicted Disease",
                        value = result["predicted_fullname"]
                    )
                with col2:
                    st.metric(
                        label = "Confidence",
                        value = f"{result['confidence']}%"
                    )
                with col3:
                    st.metric(
                        label = "Severity",
                        value = result["severity_tier"]
                    )

                # ── Severity Message ───────────────────────
                tier  = result["severity_tier"]
                color = result["severity_color"]

                if tier == "HIGH RISK":
                    st.error(f"🔴 **{tier}** — {result['severity_message']}")
                elif tier == "MODERATE RISK":
                    st.warning(f"🟡 **{tier}** — {result['severity_message']}")
                else:
                    st.success(f"🟢 **{tier}** — {result['severity_message']}")

                st.divider()

                # ── Grad-CAM ───────────────────────────────
                st.subheader("🧠 Grad-CAM Visual Explanation")
                st.markdown(
                    "The heatmap below shows **which part of the image "
                    "the model focused on** to make its decision. "
                    "Red = high attention, Blue = low attention."
                )

                # Decode base64 image from API response
                overlay_bytes = base64.b64decode(result["gradcam_overlay"])
                overlay_image = Image.open(io.BytesIO(overlay_bytes))

                col_orig, col_cam = st.columns(2)
                with col_orig:
                    st.image(image, caption="Original Image", use_container_width=True)
                with col_cam:
                    st.image(overlay_image, caption="Grad-CAM Overlay", use_container_width=True)

                st.divider()

                # ── Disclaimer ─────────────────────────────
                st.info(
                    "📌 This result is generated by an AI model trained on the HAM10000 "
                    "dataset. It is intended as a screening aid only and should not replace "
                    "clinical diagnosis by a qualified dermatologist."
                )

            else:
                st.error(f"Prediction failed: {response.json().get('detail', 'Unknown error')}")

        except Exception as e:
            st.error(f"Something went wrong: {str(e)}")