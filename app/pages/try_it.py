# app/pages/try_it.py
import base64
import hashlib
import io
import os
import sys
from html import escape
from pathlib import Path

import altair as alt
import pandas as pd
import requests
import streamlit as st
from PIL import Image

sys.path.append(str(Path(__file__).resolve().parent.parent.parent))
from config import API_PORT
sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css, risk_badge_html, risk_banner_html

inject_custom_css()

API_URL = os.environ.get("API_URL", f"http://localhost:{API_PORT}").rstrip("/")
SAMPLES_DIR = Path(__file__).resolve().parent.parent / "assets" / "sample_images"


def _mime_for_name(name: str) -> str:
    return "image/png" if name.lower().endswith(".png") else "image/jpeg"


def _image_key(name: str, data: bytes) -> str:
    return f"{name}:{hashlib.sha256(data).hexdigest()[:16]}"


def _build_probabilities_chart(all_probs: dict[str, float]) -> alt.Chart:
    sorted_items = sorted(all_probs.items(), key=lambda x: x[1], reverse=True)
    df = pd.DataFrame(sorted_items, columns=["Class", "Probability"])
    df["IsTop"] = [idx == 0 for idx in range(len(df))]
    df["Label"] = df["Probability"].map(lambda val: f"{val:.2f}%")

    base = alt.Chart(df).encode(
        x=alt.X(
            "Probability:Q",
            scale=alt.Scale(domain=[0, 114]),
            title="Probability (%)",
        ),
        y=alt.Y("Class:N", sort="-x", title=None),
    )

    bars = base.mark_bar(
        cornerRadiusTopRight=6,
        cornerRadiusBottomRight=6,
        size=24,
    ).encode(
        color=alt.condition(
            alt.datum.IsTop,
            alt.value("#0d9488"),
            alt.value("#cbd5e1"),
        ),
        tooltip=[
            alt.Tooltip("Class:N", title="Lesion type"),
            alt.Tooltip("Probability:Q", title="Probability (%)", format=".2f"),
        ],
    )

    labels = base.mark_text(
        align="left",
        baseline="middle",
        dx=6,
        color="#0f172a",
        fontSize=12,
        fontWeight="bold",
    ).encode(
        text=alt.Text("Label:N"),
    )

    return (
        (bars + labels)
        .properties(height=270, padding={"left": 4, "right": 20, "top": 8, "bottom": 8})
        .configure_view(stroke=None)
        .configure_axis(
            gridColor="#f1f5f9",
            domainColor="#e2e8f0",
            labelColor="#334155",
            titleColor="#64748b",
            labelFont="Plus Jakarta Sans, sans-serif",
            titleFont="Plus Jakarta Sans, sans-serif",
            labelFontSize=12,
        )
    )


st.html(
    """
<div class="page-header">
    <span class="eyebrow">Interactive Screening</span>
    <h1>Try DermoLens AI</h1>
    <p>Choose a sample dermoscopic image or upload your own JPG or PNG photo to review the score, risk tier, explanation, and attention map.</p>
</div>
"""
)

# ── Check API Health ───────────────────────────────────────
try:
    health = requests.get(f"{API_URL}/health", timeout=3)
    api_ok = health.status_code == 200
except Exception:
    api_ok = False

if not api_ok:
    st.html(
        f"""
<div class="server-offline-card">
    <h3>Model server is not running</h3>
    <p>The frontend connects to the FastAPI model server at <code>{escape(API_URL)}</code>. Start both services in two terminals from the project root, then refresh this page.</p>
    <div class="cmd-box">uvicorn app.main:app --reload</div>
    <div class="cmd-box">streamlit run app/app.py</div>
</div>
"""
    )
    st.stop()

st.html('<div class="status-pill"><span class="status-dot"></span>Model server ready</div>')

# ── Step 1: Pick an image ──────────────────────────────────
st.subheader("Step 1: Pick an image")

sample_files: list[Path] = []
if SAMPLES_DIR.exists():
    sample_files = sorted(
        p for p in SAMPLES_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )[:3]

if sample_files:
    sample_cols = st.columns(len(sample_files), gap="medium")
    for idx, sample_path in enumerate(sample_files, start=1):
        with sample_cols[idx - 1]:
            with st.container(border=True):
                st.image(str(sample_path), caption=f"Sample {idx}", width="stretch")
                if st.button("Use this image", key=f"sample_btn_{idx}", width="stretch"):
                    img_bytes = sample_path.read_bytes()
                    st.session_state["tryit_img_bytes"] = img_bytes
                    st.session_state["tryit_img_name"] = sample_path.name
                    st.session_state["tryit_img_label"] = f"Sample {idx}"
                    st.session_state["tryit_img_key"] = _image_key(sample_path.name, img_bytes)
else:
    st.info("No sample images found in app/assets/sample_images/. Upload an image below to test.")

st.html('<div style="height: 0.5rem;"></div>')
uploaded_file = st.file_uploader(
    "Or upload your own JPG or PNG image",
    type=["jpg", "jpeg", "png"],
    key="tryit_uploader",
)

if uploaded_file is not None:
    upload_sig = (uploaded_file.name, uploaded_file.size)
    if st.session_state.get("tryit_last_upload_sig") != upload_sig:
        img_bytes = uploaded_file.getvalue()
        st.session_state["tryit_last_upload_sig"] = upload_sig
        st.session_state["tryit_img_bytes"] = img_bytes
        st.session_state["tryit_img_name"] = uploaded_file.name
        st.session_state["tryit_img_label"] = uploaded_file.name
        st.session_state["tryit_img_key"] = _image_key(uploaded_file.name, img_bytes)
else:
    st.session_state["tryit_last_upload_sig"] = None

# ── Run / Cache Prediction ─────────────────────────────────
selected_bytes = st.session_state.get("tryit_img_bytes")
selected_name = st.session_state.get("tryit_img_name", "image.jpg")
selected_label = st.session_state.get("tryit_img_label", selected_name)
selected_key = st.session_state.get("tryit_img_key")

if selected_bytes is not None and selected_key is not None:
    if st.session_state.get("tryit_result_key") != selected_key:
        with st.spinner("Screening image and generating attention map..."):
            try:
                response = requests.post(
                    f"{API_URL}/predict",
                    files={
                        "file": (
                            selected_name,
                            selected_bytes,
                            _mime_for_name(selected_name),
                        )
                    },
                    timeout=60,
                )
                if response.status_code == 200:
                    st.session_state["tryit_result"] = response.json()
                    st.session_state["tryit_result_key"] = selected_key
                    st.session_state.pop("tryit_error", None)
                else:
                    detail = "Prediction failed."
                    try:
                        detail = response.json().get("detail", detail)
                    except Exception:
                        pass
                    st.session_state["tryit_error"] = f"Request error ({response.status_code}): {detail}"
                    st.session_state.pop("tryit_result", None)
            except requests.Timeout:
                st.session_state["tryit_error"] = "The request timed out after 60 seconds. Please try again."
                st.session_state.pop("tryit_result", None)
            except Exception as exc:
                st.session_state["tryit_error"] = f"Could not reach the model server: {exc}"
                st.session_state.pop("tryit_result", None)

    if st.session_state.get("tryit_error"):
        st.warning(st.session_state["tryit_error"])

    result = st.session_state.get("tryit_result")
    if result is not None and st.session_state.get("tryit_result_key") == selected_key:
        st.divider()
        st.subheader("Step 2: Screening results")

        confidence_val = float(result["confidence"])
        tier = result["severity_tier"]

        # Summary card: Predicted disease, confidence + progress bar, risk badge
        with st.container(border=True):
            top_left, top_right = st.columns([3.2, 1.3], vertical_alignment="center")
            with top_left:
                st.html(
                    f'<div class="metric-label">Predicted lesion type ({escape(selected_label)})</div>'
                    f'<div class="result-disease">{escape(result["predicted_fullname"])}</div>'
                )
            with top_right:
                st.html(
                    f'<div class="metric-label">Risk Tier</div>'
                    f'<div style="margin-top:0.35rem;">{risk_badge_html(tier)}</div>'
                )

            conf_left, conf_right = st.columns([1.2, 3.8], vertical_alignment="center")
            with conf_left:
                st.html(
                    f'<div class="metric-label">Confidence</div>'
                    f'<div class="metric-num" style="font-size:1.65rem;">{confidence_val:.2f}%</div>'
                )
            with conf_right:
                st.progress(min(max(confidence_val / 100.0, 0.0), 1.0))

        # Colored risk banner
        st.html(risk_banner_html(tier, result["severity_message"]))

        # Why this result + Probability chart
        col_explain, col_chart = st.columns([1.15, 1.0], gap="large")
        with col_explain:
            with st.container(border=True):
                st.markdown("#### Why this result")
                st.markdown(result["clinical_explanation"])

        with col_chart:
            with st.container(border=True):
                st.markdown("#### Probability across all 7 lesion types")
                chart = _build_probabilities_chart(result["all_probabilities"])
                st.altair_chart(chart, width="stretch")

        # Original vs Grad-CAM side by side
        with st.container(border=True):
            st.markdown("#### Visual attention check")
            orig_image = Image.open(io.BytesIO(selected_bytes))
            overlay_bytes = base64.b64decode(result["gradcam_overlay"])
            overlay_image = Image.open(io.BytesIO(overlay_bytes))

            col_orig, col_cam = st.columns(2, gap="medium")
            with col_orig:
                st.image(orig_image, caption="Original image", width="stretch")
            with col_cam:
                st.image(overlay_image, caption="Attention heatmap overlay", width="stretch")

            st.html(
                '<p class="muted" style="margin:0.5rem 0 0 0;">Legend: red = more attention from the model, blue = less attention.</p>'
            )

        st.html('<div class="screening-note">Screening aid only. Not a diagnosis.</div>')
