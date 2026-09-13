# app/pages/how_it_works.py
import sys
from pathlib import Path
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css

inject_custom_css()

st.title("How It Works")
st.markdown("A look under the hood at the three pieces that make up this system.")
st.divider()

st.subheader("1. Classification — EfficientNet-B3")
st.markdown("""
The core model is **EfficientNet-B3**, pretrained on ImageNet and fine-tuned
on the HAM10000 dermoscopic image dataset. It was trained with a differential
learning rate — the pretrained backbone updates slowly (it already knows
general image features), while the new classification head learns faster
since it starts from scratch.

To keep it from memorizing the training set instead of generalizing,
training uses weight decay, label smoothing, gradient clipping, and early
stopping based on validation loss.
""")

st.divider()

st.subheader("2. Explainability — Grad-CAM")
st.markdown("""
Grad-CAM (Gradient-weighted Class Activation Mapping) answers the question:
*"Which pixels made the model reach this conclusion?"*

It works by looking at the gradients flowing into the model's final
convolutional layer for the predicted class, and uses them to build a
heatmap over the original image. Areas the model relied on most appear in
red/yellow; areas it mostly ignored appear in blue/dark. This turns the
model from a black box into something a clinician can sanity-check —
if the heatmap lights up on a lesion border, that's reassuring; if it
lights up on a random patch of skin, that's a red flag about the prediction.
""")

st.divider()

st.subheader("3. Safety Net — Severity Grading")
st.markdown("""
A raw classification isn't enough for a medical screening tool — a
confident-sounding percentage can still be wrong. The severity layer adds
two independent safety checks on top of the raw prediction:

- **Low overall confidence** (below a set threshold) automatically triggers
  a HIGH RISK flag, regardless of which class was predicted — an uncertain
  model should always defer to a human.
- **Melanoma probability watch** — even when melanoma isn't the model's
  top guess, if its probability is still meaningfully high in the background,
  the system flags HIGH RISK anyway. This catches the most dangerous failure
  mode: the model being confidently wrong about something else while still
  having picked up on real melanoma signal.
""")