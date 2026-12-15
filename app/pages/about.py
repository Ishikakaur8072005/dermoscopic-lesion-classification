# app/pages/about.py
import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css

inject_custom_css()

st.html(
    """
<div class="page-header">
    <span class="eyebrow">Project Details</span>
    <h1>About DermoLens AI</h1>
    <p>An open-source skin lesion screening aid built with PyTorch, FastAPI, and Streamlit.</p>
</div>
"""
)

st.subheader("Tech stack")
col1, col2 = st.columns(2, gap="medium")
with col1:
    st.html(
        """
<div class="dl-card soft">
    <h4>Model &amp; Explainability</h4>
    <p>PyTorch, timm (EfficientNet-B3 at 300x300), and Grad-CAM attention overlays paired with rule-based clinical explanations.</p>
</div>
"""
    )
with col2:
    st.html(
        """
<div class="dl-card soft">
    <h4>Application &amp; Delivery</h4>
    <p>FastAPI REST backend, multi-page Streamlit frontend with Altair charts, and Docker-ready configuration.</p>
</div>
"""
    )

st.html('<div style="height: 1rem;"></div>')

with st.container(border=True):
    st.subheader("Dataset & credit")
    st.markdown(
        "Trained and evaluated on **HAM10000** (\"Human Against Machine with 10000 "
        "training images\"), a public collection of 10,015 dermoscopic images covering "
        "7 pigmented skin lesion categories.\n\n"
        "Dataset credit: **Tschandl et al., CC BY-NC 4.0**."
    )

st.html('<div style="height: 0.75rem;"></div>')

with st.container(border=True):
    st.subheader("Source code")
    st.markdown(
        "Explore the codebase, training notebooks, and evaluation artifacts on "
        "[GitHub](https://github.com/Ishikakaur8072005/dermoscopic-lesion-classification)."
    )

st.html(
    '<div class="screening-note">Screening aid for research and education only. This software is not a certified medical device, has not been clinically validated, and does not replace evaluation by a qualified dermatologist.</div>'
)
