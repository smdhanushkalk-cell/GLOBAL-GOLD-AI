import streamlit as st
import yfinance as yf
from datetime import datetime

st.set_page_config(
    page_title="GLOBAL GOLD AI",
    page_icon="🥇",
    layout="wide"
)

st.title("🥇 GLOBAL GOLD AI")
st.subheader("Global Gold Market Intelligence System")

st.caption("XAUUSD | AI Market Analysis | 1H • 4H • 24H")

st.divider()

@st.cache_data(ttl=60)
def get_gold_price():
    gold = yf.Ticker("GC=F")
    data = gold.history(period="5d", interval="15m")

    if data.empty:
        return None

    return data

data = get_gold_price()

if data is not None:
    price = float(data["Close"].iloc[-1])

    col1, col2 = st.columns(2)

    col1.metric("Gold Futures Price", f"${price:,.2f}")
    col2.metric("Data Updated", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    st.subheader("Gold Price Chart")
    st.line_chart(data["Close"])

else:
    st.warning("Gold price data is temporarily unavailable.")

st.divider()

st.subheader("GLOBAL GOLD AI Signal Engine")

col1, col2, col3 = st.columns(3)

col1.metric("1 Hour", "WAIT")
col2.metric("4 Hours", "WAIT")
col3.metric("24 Hours", "WAIT")

st.info(
    "Signal engine is under development. "
    "No live BUY or SELL prediction is active yet."
)

st.caption("GLOBAL GOLD AI | Development Version 1.0")
