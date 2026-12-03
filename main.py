
import streamlit as st
import yfinance as yf
from datetime import datetime, timezone

from news_engine import get_global_gold_news
from macro_engine import get_macro_data, get_macro_summary
from technical_engine import get_technical_analysis

st.set_page_config(
    page_title="GLOBAL GOLD AI",
    page_icon="🥇",
    layout="wide"
)

st.title("🥇 GLOBAL GOLD AI")
st.subheader("Global Gold Market Intelligence System")
st.caption("News • Macro • Technical Analysis • XAUUSD")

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


@st.cache_data(ttl=300)
def load_technical():
    return get_technical_analysis()


if st.button("🔄 Refresh All Data"):
    st.cache_data.clear()
    st.rerun()


gold = load_gold()
macro = load_macro()
news = load_news()
technical = load_technical()

st.header("🥇 Gold Market")

if gold is not None:
    price = float(gold["Close"].iloc[-1])
    st.metric("Gold Futures Price", f"${price:,.2f}")
    st.line_chart(gold["Close"])
else:
    st.warning("Gold price unavailable")


st.caption(
    "Dashboard time: "
    + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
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

st.info("Macro Assessment: " + get_macro_summary(macro))

st.divider()

st.header("📈 Technical Intelligence")

if "error" in technical:
    st.warning(technical["error"])
else:
    for timeframe in ["1H", "4H", "24H"]:
        result = technical.get(timeframe, {})

        with st.expander(
            f"{timeframe} Technical Analysis",
            expanded=True
        ):
            if result.get("status") != "AVAILABLE":
                st.warning(result.get("status", "Data unavailable"))
                continue

            a, b, c = st.columns(3)

            a.metric("Price", result["price"])
            b.metric("RSI", result["rsi"])
            c.metric("Technical Bias", result["technical_bias"])

            d, e, f = st.columns(3)

            d.metric("EMA 50", result["ema50"])
            e.metric("EMA 200", result["ema200"])
            f.metric("ATR", result["atr"])

            st.write("MACD:", result["macd"])
            st.write("Support:", result["support"])
            st.write("Resistance:", result["resistance"])

st.divider()

st.header("📰 Global News Intelligence")

if news:
    st.write(f"Articles collected: {len(news)}")

    for article in news[:20]:
        with st.expander(article["title"]):
            st.write("Assessment:", article["classification"])
            st.write("Source:", article["source"])
            st.write("Published:", article["published"])

            if article["link"]:
                st.link_button("Read Original News", article["link"])
else:
    st.warning("News temporarily unavailable")

st.divider()

st.header("🤖 Final Forecast Status")

x, y, z = st.columns(3)
x.metric("1 Hour", "WAIT")
y.metric("4 Hours", "WAIT")
z.metric("24 Hours", "WAIT")

st.warning(
    "The final decision engine is not yet implemented. "
    "Technical bias is not an approved trading signal."
)

st.caption("GLOBAL GOLD AI | Development Version 1.3")
