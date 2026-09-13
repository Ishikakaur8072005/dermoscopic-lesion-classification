# app/pages/home.py
import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css

inject_custom_css()

# ── Hero Banner ────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
    <h1>DermoLens AI</h1>
    <p>An explainable AI system that classifies skin lesions from dermoscopic
    images, shows exactly what it focused on to make that decision, and flags
    uncertain cases for specialist review instead of guessing.</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<p class="muted">Use the navigation above to try the model, see how it works, or check its performance.</p>', unsafe_allow_html=True)

st.divider()

# ── What it does ───────────────────────────────────────────
st.subheader("What this does")
st.markdown(
    "Upload a dermoscopic (close-up, magnified) image of a skin lesion. "
    "The model classifies it into one of 7 categories, shows a heatmap of "
    "which part of the image drove its decision, and grades how urgently "
    "it should be looked at by a specialist."
)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("""
    <div class="info-card">
        <h4>Classification</h4>
        <p>EfficientNet-B3, fine-tuned on the HAM10000 dataset, sorts the image
        into one of 7 disease categories.</p>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown("""
    <div class="info-card">
        <h4>Explainability</h4>
        <p>Grad-CAM highlights exactly which pixels the model paid attention to,
        so a decision isn't a black box.</p>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown("""
    <div class="info-card">
        <h4>Safety Net</h4>
        <p>Low-confidence or borderline melanoma cases are automatically flagged
        HIGH RISK, even if not the top guess.</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# ── The 7 classes ──────────────────────────────────────────
st.subheader("Diseases it recognizes")
st.markdown("""
| Code | Disease | Typical Risk |
|------|---------|---------------|
| `mel`   | Melanoma | High |
| `bcc`   | Basal Cell Carcinoma | Moderate |
| `akiec` | Actinic Keratosis | Moderate |
| `nv`    | Melanocytic Nevi | Low |
| `bkl`   | Benign Keratosis | Low |
| `df`    | Dermatofibroma | Low |
| `vasc`  | Vascular Lesions | Low |
""")

st.divider()

st.warning(
    "Research and educational project only. This is not a certified medical "
    "device and must not be used as a substitute for diagnosis by a qualified "
    "dermatologist."
)