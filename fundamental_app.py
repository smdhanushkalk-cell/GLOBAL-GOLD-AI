
import streamlit as st
from datetime import datetime, timezone

from fred_engine import get_fundamental_data

st.set_page_config(
    page_title="GLOBAL GOLD AI V2.0",
    page_icon="🥇",
    layout="wide"
)

st.title("🥇 GLOBAL GOLD AI V2.0")
st.subheader("Global Fundamental Intelligence")
st.caption(
    "FEDERAL RESERVE | INFLATION | EMPLOYMENT | "
    "TREASURY YIELDS"
)

st.divider()

st.info(
    "Fundamental analysis only. "
    "No technical indicators or trading strategies."
)


@st.cache_data(ttl=1800)
def load_fundamental_data():
    return get_fundamental_data()


if st.button("🔄 REFRESH ECONOMIC DATA"):
    st.cache_data.clear()
    st.rerun()


st.header("🌎 US ECONOMIC DATA")

try:
    data = load_fundamental_data()

    if not data:
        st.error("No economic data received.")

    else:
        available = 0

        for name, item in data.items():

            if item.get("success"):
                available += 1

        st.metric(
            "Economic Data Sources Connected",
            f"{available} / {len(data)}"
        )

        st.divider()

        groups = {
            "🏦 FEDERAL RESERVE & INTEREST RATES": [
                "Federal Funds Rate"
            ],
            "📊 INFLATION INTELLIGENCE": [
                "CPI Inflation",
                "PCE Inflation"
            ],
            "👷 EMPLOYMENT INTELLIGENCE": [
                "Unemployment Rate"
            ],
            "💵 US TREASURY YIELDS": [
                "US 2-Year Treasury Yield",
                "US 10-Year Treasury Yield"
            ]
        }

        for group_name, series_names in groups.items():

            st.subheader(group_name)

            columns = st.columns(2)

            for index, name in enumerate(series_names):

                item = data.get(name, {})
                column = columns[index % 2]

                with column:

                    if item.get("success"):

                        value = item["value"]
                        previous = item.get("previous_value")
                        change = item.get("change")

                        if "Inflation" in name:
                            display_value = f"{value:.2f}"
                            unit = "Index / Rate"
                        elif "Yield" in name or "Rate" in name:
                            display_value = f"{value:.2f}%"
                            unit = "Percent"
                        else:
                            display_value = f"{value:.2f}"
                            unit = ""

                        column.metric(
                            label=name,
                            value=display_value,
                            delta=(
                                f"{change:+.2f}"
                                if change is not None else None
                            )
                        )

                        st.caption(
                            f"Latest observation: {item['date']} | "
                            f"{unit}"
                        )

                    else:
                        column.warning(
                            f"{name}: "
                            + item.get("error", "Unavailable")
                        )

            st.divider()

        st.header("🧠 FUNDAMENTAL MARKET OUTLOOK")

        st.warning(
            "WAIT — Initial data integration stage. "
            "No verified BUY or SELL decision is available yet."
        )

        st.write(
            "The system will assess inflation, Federal Reserve "
            "policy, employment and Treasury yields together "
            "before generating a gold market outlook."
        )

        st.subheader("📅 Analysis Timeframes")

        a, b, c, d = st.columns(4)

        a.metric("1 HOUR", "Pending")
        b.metric("4 HOURS", "Pending")
        c.metric("24 HOURS", "Pending")
        d.metric("WEEKLY", "Pending")

        st.divider()

        st.header("📋 DATA TRANSPARENCY")

        st.write(
            "Source: Federal Reserve Bank of St. Louis (FRED)"
        )

        st.write(
            "Economic observations are displayed using their "
            "published observation dates. Release delays and "
            "reporting frequency must be considered."
        )

        st.caption(
            "Last dashboard refresh: "
            + datetime.now(timezone.utc).strftime(
                "%Y-%m-%d %H:%M UTC"
            )
        )

except Exception as error:
    st.error(f"Fundamental data error: {error}")

    st.info(
        "Check FRED API configuration and the fred_engine.py file."
    )

st.divider()

st.caption(
    "GLOBAL GOLD AI V2.0 | FUNDAMENTAL ONLY | DEVELOPMENT"
)
