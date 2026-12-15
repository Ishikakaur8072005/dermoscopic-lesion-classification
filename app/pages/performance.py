# app/pages/performance.py
import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css

inject_custom_css()

st.html(
    """
<div class="page-header">
    <span class="eyebrow">Evaluation</span>
    <h1>Model Performance</h1>
    <p>Verified results on the 1,503-image held-out test split, plus an honest look at trade-offs and limits.</p>
</div>
"""
)

st.subheader("Headline numbers")
c1, c2, c3 = st.columns(3, gap="medium")
with c1:
    st.html(
        '<div class="metric-card">'
        '<div class="metric-label">Test Accuracy</div>'
        '<div class="metric-num">84.63%</div>'
        '</div>'
    )
with c2:
    st.html(
        '<div class="metric-card">'
        '<div class="metric-label">Melanoma Recall (Raw Top-1)</div>'
        '<div class="metric-num">79%</div>'
        '</div>'
    )
with c3:
    st.html(
        '<div class="metric-card">'
        '<div class="metric-label">Melanoma Safety-Net Catch Rate</div>'
        '<div class="metric-num" style="color:#0d9488;">94.6%</div>'
        '</div>'
    )

st.html(
    '<p class="muted" style="margin-top:0.85rem;">Evaluated on HAM10000 (10,015 images), '
    '70/15/15 split, 1,503 test images. The final 300x300 model reaches 0.71 macro F1 '
    'and 0.84 macro recall; the safety-net catch rate means 158 of 167 true melanomas '
    'were flagged HIGH RISK, using a confidence threshold of 0.35 and a '
    'melanoma-probability watch threshold of 0.30.</p>'
)

st.divider()

with st.container(border=True):
    st.subheader("How we got here")
    st.markdown(
        "The initial version reached 80% test accuracy with a clear overfitting gap: "
        "91.8% train accuracy versus 81.2% validation accuracy. Adding weight decay, "
        "label smoothing, and gradient clipping closed that gap (the final model's "
        "train accuracy sits below its test accuracy, showing generalization rather "
        "than memorization). Moving to 300x300 resolution — matching EfficientNet-B3's "
        "native input size — raised test accuracy from roughly 80% to 84.63%."
    )

st.html('<div style="height: 0.75rem;"></div>')

with st.container(border=True):
    st.subheader("Known limitations")
    st.markdown("""
- **Rare classes are hard to evaluate reliably.** Dermatofibroma (`df`) has only 17 test images and Vascular Lesions (`vasc`) has 22, so per-class scores on these rare categories carry high uncertainty.
- **HAM10000 is small and imbalanced.** The dataset includes 6,705 Melanocytic Nevi (`nv`) images versus 115 of `df`. Class weighting helps, but does not fully close that gap.
- **Raw melanoma recall (79%) is not enough alone.** Screening prioritizes catching high-risk lesions, which is why the severity safety net runs on top of the raw classifier.
- **The safety net deliberately over-flags.** 53.5% of all test images (804 of 1,503) are flagged HIGH RISK, including many non-melanoma lesions, which is an intentional trade-off because missing a melanoma is far more costly than sending a harmless lesion to a specialist.
""")

st.html(
    '<div class="screening-note">Future work: combine HAM10000 with larger public datasets such as ISIC 2019/2020 to improve generalization and rare-class evaluation.</div>'
)
