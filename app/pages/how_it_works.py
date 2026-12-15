# app/pages/how_it_works.py
import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css

inject_custom_css()

st.html(
    """
<div class="page-header">
    <span class="eyebrow">Architecture</span>
    <h1>How DermoLens AI Works</h1>
    <p>Three coordinated layers turn a dermoscopic photo into a risk-graded screening summary with visual proof.</p>
</div>
"""
)

with st.container(border=True):
    st.html('<div class="step-num">1</div>')
    st.subheader("Classification — EfficientNet-B3")
    st.markdown(
        "The core classifier is **EfficientNet-B3**, pretrained on ImageNet and "
        "fine-tuned on 300x300 dermoscopic images from HAM10000. The backbone updates "
        "slowly to preserve general visual features while the classification head learns "
        "quickly from scratch.\n\n"
        "To generalize rather than memorize, training combines weight decay, label "
        "smoothing, gradient clipping, and early stopping on validation loss."
    )

st.html('<div style="height: 0.75rem;"></div>')

with st.container(border=True):
    st.html('<div class="step-num">2</div>')
    st.subheader("Visual Proof — Grad-CAM")
    st.markdown(
        "Grad-CAM (Gradient-weighted Class Activation Mapping) reveals which image "
        "regions pushed the model toward its top score.\n\n"
        "Using gradients from the final convolutional layer, it builds a transparent "
        "heatmap over the original photo: **red/yellow** marks high-attention areas and "
        "**blue/dark** marks low-attention areas. If the highlighted region misses the "
        "lesion itself, treat the score with extra caution."
    )

st.html('<div style="height: 0.75rem;"></div>')

with st.container(border=True):
    st.html('<div class="step-num">3</div>')
    st.subheader("Safety Net — Severity Grading")
    st.markdown(
        "A screening aid cannot rely on a raw top-1 pick alone. Two independent "
        "guardrails run on top of the model's 7-class probabilities:\n\n"
        "- **Low confidence guardrail (`< 0.35`):** Uncertain predictions are "
        "automatically escalated to **HIGH RISK** regardless of the top class.\n"
        "- **Melanoma watch rule (`>= 0.30`):** Even when another lesion wins top-1, "
        "if background melanoma probability reaches 0.30 or higher, the scan is "
        "flagged **HIGH RISK** so a specialist can rule melanoma out."
    )

st.html(
    '<div class="screening-note">DermoLens AI is a screening aid built for education and research. It is not a diagnostic tool and does not replace a dermatologist.</div>'
)
