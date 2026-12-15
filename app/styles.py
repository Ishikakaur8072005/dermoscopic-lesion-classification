# app/styles.py
# Shared visual styling for the DermoLens AI light-theme SaaS interface.

from html import escape
import streamlit as st

RISK_COLORS = {
    "HIGH RISK": "#dc2626",
    "MODERATE RISK": "#d97706",
    "LOW RISK": "#16a34a",
}


def get_risk_color(tier: str, fallback: str = "#64748b") -> str:
    """Returns the design-system hex color for a severity tier."""
    return RISK_COLORS.get(tier, fallback)


def risk_badge_html(tier: str, color: str | None = None) -> str:
    """Returns an HTML pill badge for a severity tier."""
    c = color or get_risk_color(tier)
    safe_tier = escape(tier)
    return (
        f'<span class="risk-badge" '
        f'style="background:{c}16; color:{c}; border:1px solid {c}45;">'
        f'{safe_tier}</span>'
    )


def risk_banner_html(tier: str, message: str) -> str:
    """Returns a styled alert banner matching the risk tier color."""
    c = get_risk_color(tier)
    safe_tier = escape(tier)
    safe_msg = escape(message)
    return (
        f'<div class="risk-banner" '
        f'style="background:{c}0d; border:1px solid {c}35; border-left:4px solid {c};">'
        f'<div class="risk-banner-title" style="color:{c};">{safe_tier}</div>'
        f'<div class="risk-banner-msg">{safe_msg}</div>'
        f'</div>'
    )


def inject_custom_css():
    """Injects Google Font and SaaS light-theme CSS cleanly via st.html."""
    st.html(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #ffffff;
    --surface: #f6f8fb;
    --surface-teal: #f0fdfa;
    --text: #0f172a;
    --muted: #64748b;
    --border: #e2e8f0;
    --accent: #0d9488;
    --accent-hover: #0f766e;
    --risk-high: #dc2626;
    --risk-mod: #d97706;
    --risk-low: #16a34a;
    --radius-lg: 16px;
    --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.04), 0 6px 20px rgba(15, 23, 42, 0.04);
    --shadow-hover: 0 10px 28px rgba(15, 23, 42, 0.08);
}

html, body, [class*="css"], .stApp, [data-testid="stAppViewContainer"], .stMain {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
    background-color: var(--bg);
    color: var(--text);
    max-width: 100% !important;
    overflow-x: hidden !important;
}

/* Hide Streamlit chrome while keeping top navigation bar intact */
#MainMenu,
footer,
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stToolbarActions"],
[data-testid="stMainMenu"],
[data-testid="stAppDeployButton"],
.stDeployButton {
    display: none !important;
    visibility: hidden !important;
}

header[data-testid="stHeader"] {
    background: rgba(255, 255, 255, 0.90) !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
}

/* Top navigation bar pills */
[data-testid="stHeader"] a,
[data-testid="stHeader"] button,
[data-testid="stTopNavLink"] {
    border-radius: 999px !important;
    font-weight: 600 !important;
    transition: background-color 0.15s ease, color 0.15s ease;
}

[data-testid="stHeader"] a[aria-current="page"],
[data-testid="stTopNavLink"][aria-current="page"] {
    background: rgba(13, 148, 136, 0.10) !important;
    color: var(--accent-hover) !important;
}

.block-container {
    max-width: 1120px !important;
    width: 100% !important;
    padding-top: 4.5rem !important;
    padding-bottom: 4rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    overflow-x: hidden !important;
}

[data-testid="stHtml"],
.stHtml,
[data-testid="stVerticalBlock"],
[data-testid="stElementContainer"],
[data-testid="stMainBlockContainer"],
[data-testid="stLayoutWrapper"],
section[data-testid="stMain"],
.element-container {
    max-width: 100% !important;
    min-width: 0 !important;
    box-sizing: border-box !important;
}

h1, h2, h3, h4 {
    color: var(--text) !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

h1 {
    font-weight: 800 !important;
    letter-spacing: -0.035em !important;
    line-height: 1.08 !important;
}

h2 {
    font-weight: 700 !important;
    letter-spacing: -0.02em !important;
}

h3 {
    font-weight: 700 !important;
    letter-spacing: -0.015em !important;
}

p, li {
    color: var(--text);
    line-height: 1.6;
}

.muted {
    color: var(--muted) !important;
    font-size: 0.95rem;
}

.eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--accent-hover);
    background: rgba(13, 148, 136, 0.09);
    border: 1px solid rgba(13, 148, 136, 0.24);
    padding: 0.32rem 0.85rem;
    border-radius: 999px;
    margin-bottom: 1rem;
}

.page-header {
    background: radial-gradient(70% 110% at 15% 0%, rgba(13, 148, 136, 0.08) 0%, rgba(255, 255, 255, 0) 70%);
    padding: 1rem 0 1.4rem;
    border-bottom: 1px solid var(--border);
    margin-bottom: 1.75rem;
}

.page-header h1 {
    font-size: clamp(2rem, 4vw, 2.75rem) !important;
    margin: 0 0 0.5rem 0 !important;
}

.page-header p {
    color: var(--muted);
    font-size: 1.06rem;
    margin: 0;
    max-width: 680px;
}

/* Hero */
.hero-surface {
    background: radial-gradient(65% 95% at 20% 0%, rgba(13, 148, 136, 0.10) 0%, rgba(246, 248, 251, 0.55) 55%, rgba(255, 255, 255, 0) 100%);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 2.5rem 2.25rem 2rem;
    margin-bottom: 0.9rem;
    box-shadow: var(--shadow-sm);
}

.hero-title {
    font-size: clamp(2.2rem, 4.6vw, 3.45rem) !important;
    font-weight: 800 !important;
    letter-spacing: -0.04em !important;
    line-height: 1.06 !important;
    color: var(--text) !important;
    margin: 0 0 0.9rem 0 !important;
    max-width: 760px;
}

.hero-accent {
    color: var(--accent);
}

.hero-sub {
    font-size: clamp(1.02rem, 1.7vw, 1.18rem);
    color: var(--muted);
    line-height: 1.55;
    margin: 0;
    max-width: 640px;
}

/* Primary st.page_link styled as teal pill CTA */
div[data-testid="stPageLink"] a {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    background: var(--accent) !important;
    color: #ffffff !important;
    border: 1px solid var(--accent) !important;
    border-radius: 999px !important;
    padding: 0 1.6rem !important;
    font-weight: 600 !important;
    font-size: 0.96rem !important;
    text-decoration: none !important;
    height: 46px !important;
    min-height: 46px !important;
    white-space: nowrap !important;
    width: auto !important;
    box-shadow: 0 4px 14px rgba(13, 148, 136, 0.24);
    transition: transform 0.18s ease, background-color 0.18s ease, box-shadow 0.18s ease;
}

div[data-testid="stPageLink"] a p,
div[data-testid="stPageLink"] a span {
    color: #ffffff !important;
    font-weight: 600 !important;
    margin: 0 !important;
}

div[data-testid="stPageLink"] a:hover {
    background: var(--accent-hover) !important;
    border-color: var(--accent-hover) !important;
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(13, 148, 136, 0.30);
}

/* Secondary anchor button */
a.cta-secondary {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: var(--bg);
    color: var(--text) !important;
    border: 1px solid #cbd5e1;
    border-radius: 999px;
    padding: 0 1.45rem;
    font-weight: 600;
    font-size: 0.96rem;
    text-decoration: none !important;
    height: 46px;
    min-height: 46px;
    white-space: nowrap;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    transition: transform 0.18s ease, border-color 0.18s ease, background-color 0.18s ease;
}

a.cta-secondary:hover {
    background: var(--surface);
    border-color: var(--accent);
    color: var(--accent-hover) !important;
    transform: translateY(-2px);
}

/* Marquee */
.marquee-section {
    margin: 1.75rem 0 2.5rem;
    width: 100%;
    max-width: 100%;
    contain: inline-size;
    overflow: hidden;
    -webkit-mask-image: linear-gradient(to right, transparent 0%, #000 7%, #000 93%, transparent 100%);
    mask-image: linear-gradient(to right, transparent 0%, #000 7%, #000 93%, transparent 100%);
}

.marquee-row {
    overflow: hidden;
    width: 100%;
    padding: 0.45rem 0;
}

.marquee-track {
    display: flex;
    gap: 1rem;
    width: max-content;
    will-change: transform;
}

.marquee-track.rtl {
    animation: marquee-rtl 40s linear infinite;
}

.marquee-track.ltr {
    animation: marquee-ltr 52s linear infinite;
}

.marquee-row:hover .marquee-track {
    animation-play-state: paused;
}

.marquee-tile {
    width: 224px;
    height: 154px;
    border-radius: 16px;
    overflow: hidden;
    border: 1px solid var(--border);
    padding: 4px;
    background: #ffffff;
    box-shadow: var(--shadow-sm);
    flex-shrink: 0;
    transition: transform 0.2s ease, border-color 0.2s ease;
}

.marquee-tile:hover {
    transform: translateY(-2px);
    border-color: rgba(13, 148, 136, 0.45);
}

.marquee-tile img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    border-radius: 12px;
}

.marquee-placeholder {
    width: 100%;
    height: 100%;
    border-radius: 12px;
    background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
}

@keyframes marquee-rtl {
    0% { transform: translateX(0); }
    100% { transform: translateX(-50%); }
}

@keyframes marquee-ltr {
    0% { transform: translateX(-50%); }
    100% { transform: translateX(0); }
}

@media (prefers-reduced-motion: reduce) {
    .marquee-track.rtl,
    .marquee-track.ltr {
        animation: none !important;
        transform: translateX(0) !important;
    }
}

/* Stats & Step Grids */
.stats-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    margin: 0.75rem 0 2.25rem;
}

.stat-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-top: 3px solid var(--accent);
    border-radius: var(--radius-lg);
    padding: 1.4rem 1.35rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.stat-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
    border-color: #cbd5e1;
    border-top-color: var(--accent);
}

.stat-value {
    font-size: clamp(1.75rem, 2.6vw, 2.25rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--text);
    line-height: 1.15;
    margin-bottom: 0.45rem;
    font-variant-numeric: tabular-nums;
}

.stat-label {
    font-size: 0.92rem;
    color: var(--muted);
    line-height: 1.45;
}

.section-heading {
    margin: 0.5rem 0 1.25rem;
}

.section-heading h2 {
    margin: 0 0 0.35rem 0 !important;
    font-size: clamp(1.55rem, 2.8vw, 2rem) !important;
}

.section-heading p {
    color: var(--muted);
    margin: 0;
    font-size: 1rem;
}

.steps-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1rem;
    margin: 1rem 0 2.5rem;
}

.step-card {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 1.45rem 1.35rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.step-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
    border-color: rgba(13, 148, 136, 0.4);
}

.step-num {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 34px;
    height: 34px;
    border-radius: 999px;
    background: rgba(13, 148, 136, 0.11);
    color: var(--accent-hover);
    font-weight: 800;
    font-size: 0.85rem;
    margin-bottom: 0.9rem;
}

.step-card h4 {
    margin: 0 0 0.45rem 0 !important;
    font-size: 1.05rem !important;
    font-weight: 700 !important;
}

.step-card p {
    margin: 0;
    font-size: 0.92rem;
    color: var(--muted);
    line-height: 1.5;
}

.dl-card {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 1.5rem;
    box-shadow: var(--shadow-sm);
    height: 100%;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.dl-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
    border-color: #cbd5e1;
}

.dl-card.soft {
    background: var(--surface);
}

.dl-card h4 {
    margin: 0 0 0.5rem 0 !important;
    font-size: 1.08rem !important;
    font-weight: 700 !important;
}

.dl-card p {
    margin: 0;
    color: var(--muted);
    font-size: 0.94rem;
}

.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 1.35rem 1.4rem;
    box-shadow: var(--shadow-sm);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-hover);
}

.metric-label {
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
    margin-bottom: 0.35rem;
}

.metric-num {
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--text);
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
}

/* Try It styles */
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.38rem 0.9rem;
    border-radius: 999px;
    font-size: 0.85rem;
    font-weight: 600;
    background: rgba(22, 163, 74, 0.10);
    color: #15803d;
    border: 1px solid rgba(22, 163, 74, 0.28);
    margin-bottom: 1rem;
}

.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background: #16a34a;
    display: inline-block;
}

.server-offline-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 1.75rem;
    box-shadow: var(--shadow-sm);
    margin: 1rem 0;
}

.server-offline-card h3 {
    margin: 0 0 0.5rem 0 !important;
    font-size: 1.25rem !important;
}

.server-offline-card p {
    color: var(--muted);
    margin: 0 0 1rem 0;
}

.cmd-box {
    background: #ffffff;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.88rem;
    color: var(--text);
    margin-bottom: 0.65rem;
    overflow-x: auto;
}

.result-disease {
    font-size: clamp(1.5rem, 3vw, 2.1rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--text);
    line-height: 1.15;
    margin: 0.2rem 0 0.75rem 0;
}

.risk-badge {
    display: inline-block;
    padding: 0.38rem 0.95rem;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.84rem;
    letter-spacing: 0.04em;
}

.risk-banner {
    border-radius: var(--radius-lg);
    padding: 1.1rem 1.25rem;
    margin: 1rem 0 1.25rem;
}

.risk-banner-title {
    font-weight: 800;
    font-size: 0.86rem;
    letter-spacing: 0.04em;
    margin-bottom: 0.25rem;
}

.risk-banner-msg {
    color: var(--text);
    font-size: 0.98rem;
    line-height: 1.5;
}

.screening-note {
    font-size: 0.88rem;
    color: var(--muted);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.85rem 1.1rem;
    margin-top: 1.25rem;
}

/* Streamlit Buttons, Progress, File Uploader, Bordered Containers */
div[data-testid="stButton"] button {
    border-radius: 999px !important;
    border: 1px solid #cbd5e1 !important;
    background: #ffffff !important;
    color: var(--text) !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.25rem !important;
    min-height: 42px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    transition: transform 0.18s ease, border-color 0.18s ease, background-color 0.18s ease, box-shadow 0.18s ease;
}

div[data-testid="stButton"] button:hover {
    border-color: var(--accent) !important;
    color: var(--accent-hover) !important;
    background: var(--surface-teal) !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(13, 148, 136, 0.14);
}

[data-testid="stProgress"] > div > div > div > div {
    background-color: var(--accent) !important;
}

[data-testid="stFileUploader"] section {
    background: var(--surface) !important;
    border: 1.5px dashed #cbd5e1 !important;
    border-radius: var(--radius-lg) !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: var(--radius-lg) !important;
    border-color: var(--border) !important;
    box-shadow: var(--shadow-sm);
    background: #ffffff;
}

hr {
    border: none;
    border-top: 1px solid var(--border);
    margin: 2rem 0;
}

/* Footer */
.site-footer {
    margin-top: 2.5rem;
    padding: 1.75rem 0 0.5rem;
    border-top: 1px solid var(--border);
    color: var(--muted);
    font-size: 0.88rem;
    line-height: 1.6;
}

.site-footer a {
    color: var(--accent-hover);
    text-decoration: none;
    font-weight: 600;
}

.site-footer a:hover {
    text-decoration: underline;
}

/* Responsive */
@media (max-width: 900px) {
    .stats-grid,
    .steps-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 640px) {
    .block-container,
    [data-testid="stMainBlockContainer"] {
        max-width: 100% !important;
        padding-top: 4rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    .marquee-section {
        max-width: 100% !important;
        width: 100% !important;
    }

    .hero-surface {
        padding: 1.5rem 1.15rem 1.35rem;
        border-radius: 16px;
    }

    .hero-title {
        font-size: 1.9rem !important;
    }

    .stats-grid,
    .steps-grid {
        grid-template-columns: 1fr;
    }

    .marquee-tile {
        width: 170px;
        height: 118px;
    }
}
</style>
        """
    )
