
import streamlit as st
import pandas as pd
from datetime import datetime, timezone

from market_data_engine import get_all_market_data


st.set_page_config(
    page_title="GLOBAL MARKET AI ULTIMATE V3.0",
    page_icon="🌍",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #0b1020;
    color: #ffffff;
}
[data-testid="stMetric"] {
    background: #151d32;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #263653;
}
h1, h2, h3 {
    color: #e8bd58;
}
</style>
""", unsafe_allow_html=True)


st.title("🌍 GLOBAL MARKET AI")
st.subheader("ULTIMATE V3.0 | LIVE MARKET DASHBOARD")

st.caption(
    "Gold & Bitcoin | Live public market data | Analysis only"
)

with st.sidebar:
    st.header("⚙️ Dashboard Settings")

    timeframe = st.selectbox(
        "Market Timeframe",
        ["1m", "5m", "15m", "1h"],
        index=0
    )

    candle_limit = st.slider(
        "Bitcoin Candles",
        min_value=50,
        max_value=500,
        value=100,
        step=50
    )

    refresh_button = st.button(
        "🔄 REFRESH MARKET DATA",
        use_container_width=True
    )

    st.divider()
    st.caption("Version: V3.0")
    st.caption("No automatic trading or order execution.")


@st.cache_data(ttl=15, show_spinner=False)
def load_market_data(selected_timeframe, limit):
    return get_all_market_data(
        interval=selected_timeframe,
        limit=limit
    )


if refresh_button:
    load_market_data.clear()

try:
    with st.spinner("Connecting to public market data..."):
        market = load_market_data(timeframe, candle_limit)

    gold = market.get("gold", {})
    bitcoin = market.get("bitcoin", {})

    st.markdown("### 📊 LIVE MARKET OVERVIEW")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🥇 GOLD — XAUUSD PROXY")

        if gold.get("success"):
            st.metric(
                "Latest Gold Futures Price",
                f"${gold['price']:,.2f}"
            )
            st.success("Market data received")
            st.caption(gold.get("source", "Unknown source"))
            if gold.get("warning"):
                st.warning(gold["warning"])
        else:
            st.error("Gold data unavailable")
            st.caption(gold.get("error", "Unknown error"))

    with col2:
        st.markdown("#### ₿ BITCOIN — BTCUSDT")

        if bitcoin.get("success"):
            st.metric(
                "Latest Bitcoin Price",
                f"${bitcoin['price']:,.2f}"
            )
            st.success("Market data received")
            st.caption(bitcoin.get("source", "Unknown source"))
        else:
            st.error("Bitcoin data unavailable")
            st.caption(bitcoin.get("error", "Unknown error"))

    st.divider()

    st.markdown("### 📈 MARKET CHARTS")

    chart1, chart2 = st.columns(2)

    with chart1:
        st.markdown("#### GOLD PRICE")

        if gold.get("success") and gold.get("candles"):
            gold_df = pd.DataFrame(gold["candles"])
            gold_df["time"] = pd.to_datetime(gold_df["time"])
            gold_df = gold_df.set_index("time")

            st.line_chart(gold_df["close"])
            st.caption(f"Source: {gold.get('source')}")
        else:
            st.info("Gold chart will appear when data is available.")

    with chart2:
        st.markdown("#### BITCOIN PRICE")

        if bitcoin.get("success") and bitcoin.get("candles"):
            btc_df = pd.DataFrame(bitcoin["candles"])
            btc_df["time"] = pd.to_datetime(btc_df["time"])
            btc_df = btc_df.set_index("time")

            st.line_chart(btc_df["close"])
        else:
            st.info("Bitcoin chart will appear when data is available.")

    st.divider()

    st.markdown("### 🧠 AI MARKET DECISION")

    st.info(
        "WAIT — Technical and fundamental confirmation engine "
        "is not connected yet. No BUY or SELL signal is being generated."
    )

    st.markdown("### 🕒 DATA STATUS")

    st.write(
        "Selected timeframe:",
        timeframe
    )

    st.write(
        "Dashboard update:",
        datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    )

    st.caption(
        "Market data may be delayed or unavailable. "
        "Gold Futures (GC=F) is a proxy and is not the exact XM XAUUSD quote."
    )

except Exception as error:
    st.error("Dashboard loading error")
    st.code(str(error))

st.divider()

st.caption(
    "GLOBAL MARKET AI ULTIMATE V3.0 | "
    "Research and analysis dashboard | Not financial advice"
)
