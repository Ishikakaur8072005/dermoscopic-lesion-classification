# app/pages/performance.py
import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css

inject_custom_css()

st.title("Performance")
st.markdown("Model metrics, and an honest look at where it struggles.")
st.divider()

st.subheader("Headline numbers")
col1, col2, col3 = st.columns(3)
col1.metric("Test Accuracy", "84.63%")
col2.metric("Melanoma Recall (Raw Top-1)", "79%")
col3.metric("Melanoma Safety-Net Catch Rate", "94.6%")

st.markdown(
    '<p class="muted">Evaluated on HAM10000 (10,015 images), 70/15/15 split, '
    '1,503 test images. The final 300x300 model reaches 0.71 macro F1 and '
    '0.84 macro recall; the safety-net catch rate means 158 of 167 true '
    'melanomas were flagged HIGH RISK, using a confidence threshold of 0.35 '
    'and a melanoma-probability watch threshold of 0.30.</p>',
    unsafe_allow_html=True,
)

st.divider()

st.subheader("What went into getting here")
st.markdown("""
The first trained version reached 80% test accuracy but showed a clear
overfitting gap — 91.8% train accuracy vs 81.2% validation accuracy.
Adding weight decay, label smoothing, and gradient clipping closed that
gap (the final model's train accuracy is *below* its test accuracy, meaning
it generalizes rather than memorizes). Training at a higher input
resolution (300x300, matching EfficientNet-B3's native size) then pushed
test accuracy from about 80% to 84.63%.
""")

st.divider()

st.subheader("Known limitations")
st.markdown("""
- **Rare classes are hard to evaluate reliably.** Dermatofibroma (`df`) has
  only 17 test images and Vascular Lesions (`vasc`) has 22 — metrics on
  these classes carry much more uncertainty than the overall accuracy
  suggests.
- **HAM10000 is small and imbalanced** for a deep learning task — 6,705
  images of Melanocytic Nevi versus 115 of `df` in total. Class
  weighting helps, but doesn't fully close that gap.
- **Melanoma recall (79% raw top-1) is the number that matters most** for a screening
  tool, and it's the main reason the severity safety-net exists — to catch
  what the raw classifier misses.
- **The safety net deliberately over-flags.** 53.5% of all test images
  (804 of 1,503) are flagged HIGH RISK, including many non-melanoma lesions,
  which is an intentional trade-off because missing a melanoma is far more
  costly than sending a harmless lesion to a specialist.
""")

st.divider()

st.info(
    "A natural next step to improve these numbers further is combining "
    "HAM10000 with a larger public dataset such as ISIC 2019/2020 — noted "
    "here as future work rather than attempted in this version."
)