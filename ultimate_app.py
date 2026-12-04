import streamlit as st

st.set_page_config(
    page_title="GLOBAL MARKET AI ULTIMATE V3.0",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

from market_dashboard import render_market_dashboard

render_market_dashboard()
