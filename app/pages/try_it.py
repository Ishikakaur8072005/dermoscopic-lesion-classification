# app/pages/try_it.py
import sys
import os
from pathlib import Path
import streamlit as st
import requests
import base64
from PIL import Image
import io

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
from config import API_PORT
sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css, risk_badge_html

inject_custom_css()

API_URL = os.environ.get("API_URL", f"http://localhost:{API_PORT}")
SAMPLES_DIR = Path(__file__).resolve().parent.parent / "assets" / "sample_images"

st.title("Try It")
st.markdown("Upload your own dermoscopic image, or pick one of the samples below.")

with st.sidebar:
    st.header("About")
    st.markdown("""
    This system classifies dermoscopic skin lesion images into **7 categories**.

    **Model:** EfficientNet-B3 (300x300)
    **Dataset:** HAM10000 (10,015 images)
    **Test Accuracy:** 84.63%
    **Melanoma Recall:** 79%
    """)
    st.divider()
    st.warning(
        "Research and educational purposes only. "
        "Not a substitute for professional medical diagnosis."
    )

# ── Check API Health ───────────────────────────────────────
try:
    health = requests.get(f"{API_URL}/health", timeout=3)
    api_ok = health.status_code == 200
except Exception:
    api_ok = False

if not api_ok:
    st.error(
        "Cannot connect to the model server. "
        "Start FastAPI first: `uvicorn app.main:app --reload`"
    )
    st.stop()
else:
    st.success("Model server is running")

st.divider()

# ── Image Source: Upload or Sample Gallery ─────────────────
selected_image_bytes = None
selected_image_name = "uploaded_image.jpg"

tab_upload, tab_samples = st.tabs(["Upload Your Own", "Try a Sample"])

with tab_upload:
    uploaded_file = st.file_uploader("Choose a JPG or PNG image", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        selected_image_bytes = uploaded_file.getvalue()
        selected_image_name = uploaded_file.name

with tab_samples:
    if SAMPLES_DIR.exists() and any(SAMPLES_DIR.iterdir()):
        sample_files = sorted(SAMPLES_DIR.glob("*.jpg")) + sorted(SAMPLES_DIR.glob("*.png"))
        st.markdown("Click a sample image to test the model without uploading your own:")
        cols = st.columns(4)
        for i, sample_path in enumerate(sample_files):
            with cols[i % 4]:
                st.image(str(sample_path), use_container_width=True)
                if st.button("Use this", key=f"sample_{i}"):
                    selected_image_bytes = sample_path.read_bytes()
                    selected_image_name = sample_path.name
    else:
        st.info(
            "No sample images added yet. Drop a few .jpg files into "
            "app/assets/sample_images/ to enable this tab."
        )

# ── Run Prediction ──────────────────────────────────────────
if selected_image_bytes is not None:
    image = Image.open(io.BytesIO(selected_image_bytes))

    st.divider()
    st.image(image, caption="Selected Image", use_container_width=True)
    st.divider()

    with st.spinner("Analysing image..."):
        try:
            response = requests.post(
                f"{API_URL}/predict",
                files={"file": (selected_image_name, selected_image_bytes, "image/jpeg")},
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()

                st.subheader("Results")
                col1, col2, col3 = st.columns(3)
                col1.metric("Predicted Disease", result["predicted_fullname"])
                col2.metric("Confidence", f"{result['confidence']}%")
                with col3:
                    st.markdown(f"**Severity**<br>{risk_badge_html(result['severity_tier'], result['severity_color'])}",
                                unsafe_allow_html=True)

                tier = result["severity_tier"]
                if tier == "HIGH RISK":
                    st.error(f"**{tier}** — {result['severity_message']}")
                elif tier == "MODERATE RISK":
                    st.warning(f"**{tier}** — {result['severity_message']}")
                else:
                    st.success(f"**{tier}** — {result['severity_message']}")

                st.divider()

                st.subheader("Written Explanation")
                st.markdown(result["clinical_explanation"])

                st.divider()

                st.subheader("Confidence Across All Disease Classes")
                st.markdown(
                    "How confident the model was about **every** possible diagnosis, "
                    "not just the top pick. A close second-place guess is worth "
                    "noticing even when the top prediction looks confident."
                )
                all_probs = result["all_probabilities"]
                sorted_probs = dict(sorted(all_probs.items(), key=lambda x: x[1], reverse=True))
                st.bar_chart(sorted_probs)

                st.divider()

                st.subheader("How did the model decide?")
                st.markdown(
                    "The heatmap below shows **which part of the image the model "
                    "focused on** to reach this decision. Red/yellow = high "
                    "attention, blue/dark = low attention. If the highlighted area "
                    "doesn't line up with the actual lesion, treat the prediction "
                    "with extra caution."
                )

                overlay_bytes = base64.b64decode(result["gradcam_overlay"])
                overlay_image = Image.open(io.BytesIO(overlay_bytes))

                col_orig, col_cam = st.columns(2)
                with col_orig:
                    st.image(image, caption="Original Image", use_container_width=True)
                with col_cam:
                    st.image(overlay_image, caption="Grad-CAM Overlay", use_container_width=True)

                st.divider()
                st.info(
                    "This result is generated by an AI model trained on the HAM10000 "
                    "dataset. It is a screening aid only and does not replace clinical "
                    "diagnosis by a qualified dermatologist."
                )

            else:
                st.error(f"Prediction failed: {response.json().get('detail', 'Unknown error')}")

        except Exception as e:
            st.error(f"Something went wrong: {str(e)}")