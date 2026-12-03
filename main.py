
import streamlit as st
import yfinance as yf
from datetime import datetime
from news_engine import get_global_gold_news
from macro_engine import get_macro_data, get_macro_summary

st.set_page_config(
    page_title="GLOBAL GOLD AI",
    page_icon="🥇",
    layout="wide"
)

st.title("🥇 GLOBAL GOLD AI")
st.subheader("Global Gold Market Intelligence")
st.caption("XAUUSD | News Intelligence | Macro Intelligence")

st.divider()


@st.cache_data(ttl=300)
def load_gold():
    data = yf.Ticker("GC=F").history(
        period="5d",
        interval="15m"
    )
    return data if not data.empty else None


@st.cache_data(ttl=300)
def load_news():
    return get_global_gold_news()


@st.cache_data(ttl=900)
def load_macro():
    return get_macro_data()


if st.button("🔄 Refresh All Data"):
    st.cache_data.clear()
    st.rerun()

gold = load_gold()
macro = load_macro()

st.header("🥇 Gold Market")

if gold is not None:
    price = float(gold["Close"].iloc[-1])
    st.metric("Gold Futures Price", f"${price:,.2f}")
    st.line_chart(gold["Close"])
else:
    st.warning("Gold price data unavailable")

st.caption(
    "Market data source: Yahoo Finance | "
    + datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
)

st.divider()

st.header("🌎 Macro Intelligence")

cols = st.columns(3)

for col, name in zip(cols, [
    "US Dollar Index",
    "US 10Y Treasury Yield",
    "Gold Futures"
]):
    item = macro.get(name, {})
    value = item.get("price")
    change = item.get("change_percent")

    if value is None:
        col.metric(name, "Unavailable")
    else:
        col.metric(
            name,
            f"{value:.3f}",
            f"{change:+.2f}%" if change is not None else None
        )

st.info(
    "Macro Assessment: "
    + get_macro_summary(macro)
)

st.divider()

st.header("📰 Global News Intelligence")

news = load_news()

if news:
    st.write(f"Articles collected: {len(news)}")

    for article in news[:20]:
        with st.expander(article["title"]):
            st.write("Assessment:", article["classification"])
            st.write("Source:", article["source"])
            st.write("Published:", article["published"])

            if article["link"]:
                st.link_button(
                    "Read Original News",
                    article["link"]
                )
else:
    st.warning("News temporarily unavailable")

st.divider()

st.header("📊 Forecast Status")

c1, c2, c3 = st.columns(3)
c1.metric("1 Hour", "WAIT")
c2.metric("4 Hours", "WAIT")
c3.metric("24 Hours", "WAIT")

st.warning(
    "Forecast engine is still under development. "
    "No verified BUY or SELL signals are active."
)

st.caption("GLOBAL GOLD AI | Development Version 1.2")
