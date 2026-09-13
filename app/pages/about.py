# app/pages/about.py
import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css

inject_custom_css()

st.title("About")
st.divider()

st.subheader("Tech stack")
col1, col2 = st.columns(2)
with col1:
    st.markdown("""
    <div class="info-card">
        <h4>Model</h4>
        <p>PyTorch, timm (EfficientNet-B3), Grad-CAM</p>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown("""
    <div class="info-card">
        <h4>App</h4>
        <p>FastAPI backend, Streamlit frontend, Docker</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

st.subheader("Dataset")
st.markdown("""
Trained on **HAM10000** ("Human Against Machine with 10000 training images"),
a public dataset of dermoscopic images spanning 7 diagnostic categories of
pigmented skin lesions.
""")

st.divider()

st.subheader("Project links")
st.markdown("""
- Source code: *add your GitHub repository link here*
- Model card / write-up: *add link here if you publish one*
""")

st.divider()

st.warning(
    "This project was built for research and educational purposes. It is "
    "not a certified medical device, has not been clinically validated, "
    "and must not be used as a substitute for diagnosis by a qualified "
    "dermatologist or other medical professional."
)