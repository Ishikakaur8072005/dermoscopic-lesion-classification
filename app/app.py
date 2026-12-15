# app/app.py
# Entry point for DermoLens AI — run with: streamlit run app/app.py

import streamlit as st

st.set_page_config(
    page_title="DermoLens AI",
    page_icon=None,
    layout="wide",
)

pg = st.navigation([
    st.Page("pages/home.py", title="Home", default=True),
    st.Page("pages/try_it.py", title="Try It"),
    st.Page("pages/how_it_works.py", title="How It Works"),
    st.Page("pages/performance.py", title="Performance"),
    st.Page("pages/about.py", title="About"),
], position="top")

pg.run()
