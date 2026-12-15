# app/pages/home.py
import base64
import io
import sys
from pathlib import Path
from PIL import Image
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))
from styles import inject_custom_css

inject_custom_css()

MARQUEE_DIR = Path(__file__).resolve().parent.parent / "assets" / "marquee"
TARGET_WIDTH = 320
JPEG_QUALITY = 80
MIN_ROW_ITEMS = 8


@st.cache_data(show_spinner=False)
def load_marquee_rows(marquee_dir_str: str) -> tuple[list[str], list[str]]:
    """Loads, resizes, and base64-encodes marquee images into two rows."""
    marquee_dir = Path(marquee_dir_str)
    if not marquee_dir.exists():
        return [], []

    image_paths = sorted(
        p for p in marquee_dir.iterdir()
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )
    if not image_paths:
        return [], []

    uris: list[str] = []
    for path in image_paths:
        try:
            with Image.open(path) as img:
                rgb = img.convert("RGB")
                w, h = rgb.size
                if w > TARGET_WIDTH:
                    new_h = max(1, round(h * (TARGET_WIDTH / w)))
                    rgb = rgb.resize((TARGET_WIDTH, new_h), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                rgb.save(buf, format="JPEG", quality=JPEG_QUALITY, optimize=True)
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                uris.append(f"data:image/jpeg;base64,{b64}")
        except Exception:
            continue

    if not uris:
        return [], []

    while len(uris) < MIN_ROW_ITEMS:
        uris = uris + uris

    row1 = uris[0::2] or uris[:]
    row2 = uris[1::2] or uris[:]

    while len(row1) < MIN_ROW_ITEMS:
        row1 = row1 + row1
    while len(row2) < MIN_ROW_ITEMS:
        row2 = row2 + row2

    return row1[: max(MIN_ROW_ITEMS, len(row1))], row2[: max(MIN_ROW_ITEMS, len(row2))]


def _render_marquee_track(uris: list[str], direction_cls: str) -> str:
    if uris:
        tiles = "".join(
            f'<div class="marquee-tile"><img src="{uri}" alt="Dermoscopic skin lesion sample" loading="lazy"></div>'
            for uri in uris
        )
    else:
        tiles = "".join(
            '<div class="marquee-tile"><div class="marquee-placeholder"></div></div>'
            for _ in range(MIN_ROW_ITEMS)
        )
    return f'<div class="marquee-row"><div class="marquee-track {direction_cls}">{tiles}{tiles}</div></div>'


# ── a) Hero ────────────────────────────────────────────────
st.html(
    """
<div class="hero-surface">
    <span class="eyebrow">Dermoscopic AI Screening Aid</span>
    <h1 class="hero-title">Screen skin lesions clearly, <span class="hero-accent">with visual proof.</span></h1>
    <p class="hero-sub">Upload a close-up dermoscopic photo to score 7 lesion types, inspect an attention heatmap, and flag high-risk cases fast.</p>
</div>
"""
)

cta_col1, cta_col2, _ = st.columns([0.85, 1.25, 5.9], gap="small", vertical_alignment="center")
with cta_col1:
    st.page_link("pages/try_it.py", label="Try it")
with cta_col2:
    st.html('<a class="cta-secondary" href="#how-it-works">How it works</a>')

# ── b) Dual-direction marquee ──────────────────────────────
row1_uris, row2_uris = load_marquee_rows(str(MARQUEE_DIR))
marquee_html = (
    '<div class="marquee-section" aria-label="Sample dermoscopic lesion gallery">'
    + _render_marquee_track(row1_uris, "rtl")
    + _render_marquee_track(row2_uris, "ltr")
    + "</div>"
)
st.html(marquee_html)

# ── c) Stats strip ─────────────────────────────────────────
st.html(
    """
<div class="stats-grid">
    <div class="stat-card">
        <div class="stat-value">84.63%</div>
        <div class="stat-label">Test accuracy on 1,503 unseen images</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">7</div>
        <div class="stat-label">Lesion types scored on every scan</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">94.6%</div>
        <div class="stat-label">Melanoma safety-net catch rate (158 of 167)</div>
    </div>
    <div class="stat-card">
        <div class="stat-value">100%</div>
        <div class="stat-label">Heatmap and written explanation for every result</div>
    </div>
</div>
"""
)

# ── d) Try it CTA band ─────────────────────────────────────
with st.container(border=True):
    band_left, band_right = st.columns([4.6, 1.15], vertical_alignment="center")
    with band_left:
        st.html(
            """
<div style="padding:0.25rem 0;">
    <h3 style="margin:0 0 0.25rem 0; font-size:1.3rem;">Ready to screen an image?</h3>
    <p class="muted" style="margin:0;">Pick a built-in sample or upload your own JPG or PNG photo to see the full breakdown in seconds.</p>
</div>
"""
        )
    with band_right:
        st.page_link("pages/try_it.py", label="Try it")

st.html('<div style="height: 1.5rem;"></div>')

# ── e) How it works ────────────────────────────────────────
st.html(
    """
<div id="how-it-works" class="section-heading">
    <h2>How it works</h2>
    <p>Four clear steps from image upload to a risk-graded screening summary.</p>
</div>
<div class="steps-grid">
    <div class="step-card">
        <div class="step-num">1</div>
        <h4>Upload an image</h4>
        <p>Choose a sample photo or upload a close-up JPG or PNG skin lesion image.</p>
    </div>
    <div class="step-card">
        <div class="step-num">2</div>
        <h4>Score 7 lesion types</h4>
        <p>The model checks the photo and assigns a probability to each of 7 skin lesion categories.</p>
    </div>
    <div class="step-card">
        <div class="step-num">3</div>
        <h4>See where it looked</h4>
        <p>A heatmap highlights the areas that mattered most, paired with a plain-language summary.</p>
    </div>
    <div class="step-card">
        <div class="step-num">4</div>
        <h4>Check the risk level</h4>
        <p>A clear risk tier shows whether routine monitoring is enough or a specialist should look.</p>
    </div>
</div>
"""
)

# ── f) Footer ──────────────────────────────────────────────
st.html(
    """
<div class="site-footer">
    <p style="margin:0 0 0.45rem 0;"><strong>Disclaimer:</strong> DermoLens AI is a screening aid built for education and research. It is not a medical device and does not replace evaluation or diagnosis by a qualified dermatologist.</p>
    <p style="margin:0;">Images from the HAM10000 dataset (Tschandl et al., CC BY-NC 4.0) &middot; <a href="https://github.com/Ishikakaur8072005/dermoscopic-lesion-classification" target="_blank" rel="noopener noreferrer">View project on GitHub</a></p>
</div>
"""
)
