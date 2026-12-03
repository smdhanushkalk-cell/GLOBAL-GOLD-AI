
import streamlit as st
import yfinance as yf
from datetime import datetime, timezone

from news_engine import get_global_gold_news
from macro_engine import get_macro_data, get_macro_summary
from technical_engine import get_technical_analysis
from institutional_engine import get_institutional_intelligence

st.set_page_config(
    page_title="GLOBAL GOLD AI",
    page_icon="🥇",
    layout="wide"
)

st.title("🥇 GLOBAL GOLD AI")
st.subheader("Global Gold Market Intelligence System")
st.caption("NEWS | MACRO | TECHNICAL | INSTITUTIONAL")
st.divider()


# DATA COLLECTION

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


@st.cache_data(ttl=21600)
def load_institutional():
    return get_institutional_intelligence()


# REFRESH BUTTON

if st.button("🔄 REFRESH ALL DATA"):
    st.cache_data.clear()
    st.rerun()


# GOLD MARKET

st.header("🥇 GOLD MARKET")

try:
    gold = load_gold()

    if gold is not None:
        price = float(gold["Close"].iloc[-1])
        st.metric("Gold Futures Price", f"${price:,.2f}")
        st.line_chart(gold["Close"])
    else:
        st.warning("Gold price data unavailable")

except Exception as error:
    st.error(f"Gold data error: {error}")


st.caption(
    "Dashboard Updated: "
    + datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
)

st.divider()


# MACRO INTELLIGENCE

st.header("🌎 MACRO INTELLIGENCE")

try:
    macro = load_macro()

    cols = st.columns(3)

    names = [
        "US Dollar Index",
        "US 10Y Treasury Yield",
        "Gold Futures"
    ]

    for col, name in zip(cols, names):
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

except Exception as error:
    st.warning(f"Macro data unavailable: {error}")


st.divider()


# TECHNICAL INTELLIGENCE

st.header("📈 TECHNICAL INTELLIGENCE")

try:
    technical = load_technical()

    if "error" in technical:
        st.warning(technical["error"])
    else:
        for timeframe in ["1H", "4H", "24H"]:

            result = technical.get(timeframe, {})

            with st.expander(
                f"{timeframe} ANALYSIS",
                expanded=True
            ):

                if result.get("status") != "AVAILABLE":
                    st.warning(
                        result.get("status", "Data unavailable")
                    )
                    continue

                a, b, c = st.columns(3)

                a.metric("Price", result["price"])
                b.metric("RSI", result["rsi"])
                c.metric(
                    "Technical Bias",
                    result["technical_bias"]
                )

                d, e, f = st.columns(3)

                d.metric("EMA 50", result["ema50"])
                e.metric("EMA 200", result["ema200"])
                f.metric("ATR", result["atr"])

                st.write("MACD:", result["macd"])
                st.write("Support:", result["support"])
                st.write("Resistance:", result["resistance"])

except Exception as error:
    st.warning(f"Technical analysis unavailable: {error}")


st.divider()


# GLOBAL NEWS INTELLIGENCE

st.header("📰 GLOBAL NEWS INTELLIGENCE")

try:
    news = load_news()

    if news:
        st.write(f"Articles collected: {len(news)}")

        for article in news[:20]:

            with st.expander(article["title"]):

                st.write(
                    "Assessment:",
                    article["classification"]
                )

                st.write("Source:", article["source"])
                st.write("Published:", article["published"])

                if article["link"]:
                    st.link_button(
                        "Read Original News",
                        article["link"]
                    )

    else:
        st.warning("News temporarily unavailable")

except Exception as error:
    st.warning(f"News service unavailable: {error}")


st.divider()


# INSTITUTIONAL INTELLIGENCE

st.header("🏦 INSTITUTIONAL INTELLIGENCE")

try:
    institutional = load_institutional()
    cot = institutional.get("COT", {})

    if cot.get("status") == "AVAILABLE":

        st.subheader("CFTC Managed Money Positioning")

        a, b, c = st.columns(3)

        a.metric(
            "Long Positions",
            f'{cot["managed_money_long"]:,}'
        )

        b.metric(
            "Short Positions",
            f'{cot["managed_money_short"]:,}'
        )

        c.metric(
            "Net Positions",
            f'{cot["managed_money_net"]:,}'
        )

        st.write("Report Date:", cot["report_date"])
        st.write("Net Position Change:", cot["net_change"])

        st.info(cot["institutional_bias"])

    else:
        st.warning(
            "CFTC data: " + cot.get("status", "Unavailable")
        )

    st.subheader("Gold ETF Flows")
    st.warning("ETF data integration pending")

    st.subheader("Central Bank Gold Demand")
    st.warning("World Gold Council integration pending")

except Exception as error:
    st.warning(f"Institutional data unavailable: {error}")


st.divider()


# FINAL FORECAST STATUS

st.header("🤖 GLOBAL GOLD AI FORECAST")

a, b, c = st.columns(3)

a.metric("1 HOUR", "WAIT")
b.metric("4 HOURS", "WAIT")
c.metric("24 HOURS", "WAIT")

st.warning(
    "Final AI Decision Engine is under development. "
    "No verified BUY or SELL signals are active."
)

st.caption(
    "GLOBAL GOLD AI | VERSION 1.4 | "
    "Development Dashboard"
)
