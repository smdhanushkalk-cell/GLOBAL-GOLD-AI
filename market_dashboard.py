
import streamlit as st
import pandas as pd
from datetime import datetime, timezone

from market_data_engine import get_all_market_data
from technical_engine import analyze_technical
from fundamental_engine import get_fundamental_analysis
from news_engine import get_news_analysis
from signal_engine import generate_market_signals


# ---------------- PAGE STYLE ----------------

st.markdown("""
<style>
.stApp {
    background: #080D19;
    color: #E8EDF7;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #151F33, #101827);
    border: 1px solid #273650;
    padding: 18px;
    border-radius: 14px;
}

[data-testid="stMetricLabel"] {
    color: #AAB7CC;
}

[data-testid="stMetricValue"] {
    color: #F3C969;
}

h1, h2, h3 {
    color: #F3C969 !important;
}

[data-testid="stSidebar"] {
    background: #0E1728;
    border-right: 1px solid #263650;
}

.stButton button {
    background: linear-gradient(90deg, #B78B36, #F3D17B);
    color: #101827;
    border: none;
    border-radius: 9px;
    font-weight: 700;
    min-height: 42px;
}

.stButton button:hover {
    border: 1px solid #F3D17B;
    color: #FFFFFF;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #273650;
    border-radius: 14px;
}

hr {
    border-color: #263650;
}

.small-muted {
    color: #9AAAC1;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- DATA LOADERS ----------------

@st.cache_data(ttl=15, show_spinner=False)
def load_market_data(timeframe, limit):
    return get_all_market_data(
        interval=timeframe,
        limit=limit
    )


@st.cache_data(ttl=300, show_spinner=False)
def load_fundamental_data():
    return get_fundamental_analysis()


@st.cache_data(ttl=180, show_spinner=False)
def load_news_data():
    return get_news_analysis()


# ---------------- HELPERS ----------------

def candle_dataframe(asset):
    if not isinstance(asset, dict):
        return pd.DataFrame()

    if not asset.get("success"):
        return pd.DataFrame()

    candles = asset.get("candles", [])

    if not candles:
        return pd.DataFrame()

    df = pd.DataFrame(candles)

    if "time" in df.columns:
        df["time"] = pd.to_datetime(
            df["time"],
            errors="coerce"
        )
        df = df.dropna(subset=["time"])
        df = df.set_index("time")

    return df


def technical_analysis(asset):
    if not isinstance(asset, dict) or not asset.get("success"):
        return {
            "bias": "WAIT",
            "strength": 0,
            "error": "Market data unavailable"
        }

    candles = asset.get("candles", [])

    if len(candles) < 200:
        return {
            "bias": "WAIT",
            "strength": 0,
            "error": "Not enough candles. Minimum 200 required."
        }

    try:
        result = analyze_technical(candles)

        if not isinstance(result, dict):
            raise ValueError("Invalid technical result")

        return result

    except Exception as error:
        return {
            "bias": "WAIT",
            "strength": 0,
            "error": str(error)
        }


def show_signal_card(title, signal):
    decision = signal.get("decision", "WAIT")
    confidence = signal.get("confidence", 0)

    st.markdown(f"### {title}")

    if decision == "BUY":
        st.success("BUY")
    elif decision == "SELL":
        st.error("SELL")
    else:
        st.warning("WAIT")

    st.metric(
        "Analysis Strength",
        f"{confidence}/100"
    )

    st.caption("Strength score — not a win probability.")

    st.write(
        "Combined Score:",
        signal.get("combined_score", 0)
    )

    st.write(
        "Technical:",
        signal.get("technical_score", 0)
    )

    st.write(
        "Fundamental:",
        signal.get("fundamental_score", 0)
    )

    st.write(
        "News:",
        signal.get("news_score", 0)
    )

    st.caption(signal.get("note", ""))


# ---------------- MAIN DASHBOARD ----------------

def render_market_dashboard():

    st.markdown(
        "<div class='small-muted'>INTELLIGENT MARKET ANALYSIS PLATFORM</div>",
        unsafe_allow_html=True
    )

    st.title("🌍 GLOBAL MARKET AI")
    st.subheader("ULTIMATE V3.0  |  PREMIUM TRADING TERMINAL")

    st.caption(
        "GOLD • BITCOIN • TECHNICAL • FUNDAMENTAL • NEWS INTELLIGENCE"
    )

    # SIDEBAR
    with st.sidebar:
        st.title("⚙️ CONTROL CENTER")

        timeframe = st.selectbox(
            "Analysis Timeframe",
            ["1m", "5m", "15m", "1h"],
            index=0
        )

        candle_limit = st.slider(
            "Candle History",
            200,
            500,
            300,
            step=50
        )

        refresh = st.button(
            "↻ REFRESH ALL DATA",
            use_container_width=True
        )

        if refresh:
            load_market_data.clear()
            load_fundamental_data.clear()
            load_news_data.clear()

        st.divider()

        st.markdown("**SYSTEM MODULES**")
        st.caption("● Public Market Data")
        st.caption("● Technical Analysis")
        st.caption("● Macro Fundamentals")
        st.caption("● Market News")

        st.divider()
        st.caption("VERSION 3.0")
        st.caption("Analysis only • No auto trading")

    try:
        with st.spinner("Loading market intelligence..."):
            market = load_market_data(
                timeframe,
                candle_limit
            )

            fundamental = load_fundamental_data()
            news = load_news_data()

        gold = market.get("gold", {})
        bitcoin = market.get("bitcoin", {})

        # MARKET OVERVIEW
        st.markdown("## MARKET OVERVIEW")

        gold_col, btc_col = st.columns(2)

        with gold_col:
            with st.container(border=True):
                st.markdown("### 🥇 GOLD")
                if gold.get("success"):
                    st.metric(
                        "Gold Futures Proxy",
                        f"${gold['price']:,.2f}"
                    )
                    st.caption(
                        gold.get("source", "Public market data")
                    )
                    if gold.get("warning"):
                        st.warning(gold["warning"])
                else:
                    st.warning("Gold market data unavailable.")
                    st.caption(gold.get("error", ""))

        with btc_col:
            with st.container(border=True):
                st.markdown("### ₿ BITCOIN")
                if bitcoin.get("success"):
                    st.metric(
                        "BTCUSDT",
                        f"${bitcoin['price']:,.2f}"
                    )
                    st.caption(
                        bitcoin.get("source", "Public market data")
                    )
                else:
                    st.warning("Bitcoin market data unavailable.")
                    st.caption(bitcoin.get("error", ""))

        st.divider()

        # TECHNICAL ANALYSIS
        st.markdown("## PRICE ACTION & TECHNICAL ANALYSIS")

        gold_technical = technical_analysis(gold)
        btc_technical = technical_analysis(bitcoin)

        chart_gold, chart_btc = st.columns(2)

        with chart_gold:
            with st.container(border=True):
                st.markdown("### GOLD PRICE CHART")
                df = candle_dataframe(gold)

                if not df.empty and "close" in df.columns:
                    st.line_chart(df["close"], height=260)
                else:
                    st.info("Gold chart unavailable.")

                st.caption("Selected timeframe: " + timeframe)

        with chart_btc:
            with st.container(border=True):
                st.markdown("### BITCOIN PRICE CHART")
                df = candle_dataframe(bitcoin)

                if not df.empty and "close" in df.columns:
                    st.line_chart(df["close"], height=260)
                else:
                    st.info("Bitcoin chart unavailable.")

                st.caption("Selected timeframe: " + timeframe)

        tech_gold, tech_btc = st.columns(2)

        with tech_gold:
            with st.container(border=True):
                st.markdown("### GOLD TECHNICAL BIAS")
                st.subheader(
                    gold_technical.get("bias", "WAIT")
                )
                st.write(
                    "Strength:",
                    gold_technical.get(
                        "strength",
                        gold_technical.get("score", 0)
                    )
                )
                if gold_technical.get("error"):
                    st.warning(gold_technical["error"])

        with tech_btc:
            with st.container(border=True):
                st.markdown("### BITCOIN TECHNICAL BIAS")
                st.subheader(
                    btc_technical.get("bias", "WAIT")
                )
                st.write(
                    "Strength:",
                    btc_technical.get(
                        "strength",
                        btc_technical.get("score", 0)
                    )
                )
                if btc_technical.get("error"):
                    st.warning(btc_technical["error"])

        st.divider()

        # FUNDAMENTALS
        st.markdown("## MACRO & FUNDAMENTAL INTELLIGENCE")

        macro = fundamental.get("analysis", {})
        macro_data = fundamental.get("data", {})

        macro_gold, macro_btc = st.columns(2)

        with macro_gold:
            with st.container(border=True):
                st.markdown("### GOLD MACRO BIAS")
                st.subheader(
                    macro.get("gold_bias", "NEUTRAL")
                )
                st.metric(
                    "Macro Score",
                    macro.get("gold_score", 0)
                )

        with macro_btc:
            with st.container(border=True):
                st.markdown("### BITCOIN MACRO BIAS")
                st.subheader(
                    macro.get("bitcoin_bias", "NEUTRAL")
                )
                st.metric(
                    "Macro Score",
                    macro.get("bitcoin_score", 0)
                )

        with st.expander("VIEW ECONOMIC DATA"):
            for name, item in macro_data.items():
                value = item.get("value")
                date = item.get("date")

                st.write(
                    name.upper(),
                    value if value is not None else "Unavailable",
                    "| Date:",
                    date or "N/A"
                )

            for reason in macro.get("reasons", []):
                st.write("•", reason)

        st.divider()

        # NEWS
        st.markdown("## GLOBAL NEWS INTELLIGENCE")

        news_gold, news_btc = st.columns(2)

        with news_gold:
            with st.container(border=True):
                st.markdown("### 🥇 GOLD NEWS")
                gold_news = news.get("gold", {})

                st.subheader(
                    gold_news.get("bias", "NEUTRAL")
                )

                st.write(
                    "Headline strength:",
                    gold_news.get("strength", 0)
                )

                for article in gold_news.get("articles", [])[:5]:
                    title = article.get("title", "News")
                    link = article.get("link", "")
                    st.markdown(f"- [{title}]({link})")

        with news_btc:
            with st.container(border=True):
                st.markdown("### ₿ BITCOIN NEWS")
                btc_news = news.get("bitcoin", {})

                st.subheader(
                    btc_news.get("bias", "NEUTRAL")
                )

                st.write(
                    "Headline strength:",
                    btc_news.get("strength", 0)
                )

                for article in btc_news.get("articles", [])[:5]:
                    title = article.get("title", "News")
                    link = article.get("link", "")
                    st.markdown(f"- [{title}]({link})")

        st.divider()

        # COMBINED SIGNALS
        st.markdown("## 🧠 GLOBAL AI MARKET DECISION")

        technical_results = {
            "gold": gold_technical,
            "bitcoin": btc_technical
        }

        signals = generate_market_signals(
            technical_results,
            fundamental,
            news
        )

        signal_gold, signal_btc = st.columns(2)

        with signal_gold:
            with st.container(border=True):
                show_signal_card(
                    "🥇 GOLD SIGNAL",
                    signals.get("gold", {})
                )

        with signal_btc:
            with st.container(border=True):
                show_signal_card(
                    "₿ BITCOIN SIGNAL",
                    signals.get("bitcoin", {})
                )

        st.divider()

        # SYSTEM STATUS
        st.markdown("## SYSTEM STATUS")

        status1, status2, status3 = st.columns(3)

        with status1:
            st.metric("Selected Timeframe", timeframe)

        with status2:
            st.metric(
                "Gold Data",
                "AVAILABLE" if gold.get("success") else "OFFLINE"
            )

        with status3:
            st.metric(
                "Bitcoin Data",
                "AVAILABLE" if bitcoin.get("success") else "OFFLINE"
            )

        st.caption(
            "Last dashboard update: "
            + datetime.now(timezone.utc).strftime(
                "%Y-%m-%d %H:%M:%S UTC"
            )
        )

        st.info(
            "Gold GC=F is a futures proxy, not the exact XM XAUUSD quote. "
            "News sentiment is headline-based. Signals are preliminary, "
            "not verified trading recommendations."
        )

    except Exception as error:
        st.error("Dashboard loading error")
        st.exception(error)

    st.divider()

    st.caption(
        "GLOBAL MARKET AI ULTIMATE V3.0 | "
        "PREMIUM TRADING TERMINAL | ANALYSIS ONLY"
    )
