
import streamlit as st
import yfinance as yf
from datetime import datetime
from news_engine import get_global_gold_news

st.set_page_config(
    page_title="GLOBAL GOLD AI",
    page_icon="🥇",
    layout="wide"
)

st.title("🥇 GLOBAL GOLD AI")
st.subheader("Global Gold Market Intelligence")

st.caption("XAUUSD | Global News | Macro | Technical Analysis")
st.divider()


@st.cache_data(ttl=60)
def get_gold_price():
    gold = yf.Ticker("GC=F")
    data = gold.history(period="5d", interval="15m")
    if data.empty:
        return None
    return data


col1, col2 = st.columns(2)

data = get_gold_price()

if data is not None:
    price = float(data["Close"].iloc[-1])
    col1.metric("Gold Futures Price", f"${price:,.2f}")
    st.line_chart(data["Close"])
else:
    col1.warning("Gold price data unavailable")

col2.metric(
    "Last Dashboard Update",
    datetime.now().strftime("%H:%M:%S")
)

st.divider()

st.header("🌍 Global News Intelligence")

if st.button("🔄 Refresh Global News"):
    st.cache_data.clear()

@st.cache_data(ttl=300)
def load_news():
    return get_global_gold_news()

with st.spinner("Collecting global gold news..."):
    news = load_news()

if news:
    st.success(f"{len(news)} news articles collected")

    for article in news:
        with st.expander(article["title"]):
            st.write("Classification:", article["classification"])
            st.write("Source:", article["source"])
            st.write("Published:", article["published"])
            if article["link"]:
                st.link_button("Read Original News", article["link"])
else:
    st.warning("News temporarily unavailable")

st.divider()

st.header("📊 Forecast Status")

c1, c2, c3 = st.columns(3)
c1.metric("1 Hour", "WAIT")
c2.metric("4 Hours", "WAIT")
c3.metric("24 Hours", "WAIT")

st.info(
    "Forecast engine is under development. "
    "No verified BUY or SELL signals are active."
)

st.caption("GLOBAL GOLD AI | Development Version 1.1")
