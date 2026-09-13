# app/styles.py
# Shared visual styling for the DermoLens AI app (dark theme).
# Import and call inject_custom_css() once at the top of app.py.

import streamlit as st


def inject_custom_css():
    st.markdown("""
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1100px;
        }

        h1 {
            font-weight: 800 !important;
            letter-spacing: -0.03em;
        }
        h2, h3 {
            font-weight: 700 !important;
            letter-spacing: -0.01em;
        }

        /* Pill-shaped top navigation */
        div[data-testid="stTabs"] button,
        [data-testid="stAppHeader"] button {
            border-radius: 999px !important;
        }

        /* Hero banner — dark gradient panel */
        .hero-banner {
            background: radial-gradient(circle at 30% 20%, #2a1f5e 0%, #0a0a0f 60%);
            border: 1px solid #232333;
            padding: 3rem 2.5rem;
            border-radius: 20px;
            margin-bottom: 2rem;
        }
        .hero-banner h1 {
            color: #f4f4f9 !important;
            font-size: 2.6rem;
            margin-bottom: 0.8rem;
        }
        .hero-banner p {
            color: #a3a3b8;
            font-size: 1.1rem;
            max-width: 640px;
            margin-bottom: 0;
        }

        /* Feature / stat cards */
        .info-card {
            background: #13131a;
            border: 1px solid #232333;
            border-radius: 16px;
            padding: 1.4rem;
            height: 100%;
            transition: border-color 0.2s ease;
        }
        .info-card:hover {
            border-color: #7c5cff60;
        }
        .info-card h4 {
            margin-top: 0;
            color: #f4f4f9;
            font-size: 1.05rem;
        }
        .info-card p {
            color: #a3a3b8;
            font-size: 0.92rem;
            margin-bottom: 0;
        }

        /* Risk tier badges */
        .risk-badge {
            display: inline-block;
            padding: 0.35rem 0.9rem;
            border-radius: 999px;
            font-weight: 600;
            font-size: 0.95rem;
        }

        /* Pill-shaped buttons everywhere */
        div[data-testid="stButton"] button {
            border-radius: 999px;
            border: 1px solid #232333;
        }

        /* Section dividers */
        hr {
            margin: 1.5rem 0;
            border-color: #232333;
        }

        /* Muted caption-style text helper */
        .muted {
            color: #6f6f85;
            font-size: 0.9rem;
        }
    </style>
    """, unsafe_allow_html=True)


def risk_badge_html(tier: str, color: str) -> str:
    """Returns an HTML pill badge for a severity tier."""
    return f'<span class="risk-badge" style="background:{color}25; color:{color}; border:1px solid {color}70;">{tier}</span>'