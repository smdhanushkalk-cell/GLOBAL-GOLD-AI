
import os
import requests
from datetime import datetime, timezone


FRED_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"

SERIES = {
    "fed_rate": "FEDFUNDS",
    "cpi": "CPIAUCSL",
    "core_cpi": "CPILFESL",
    "unemployment": "UNRATE",
    "us_10y": "DGS10",
    "us_2y": "DGS2",
    "dollar_index": "DTWEXBGS",
    "pce": "PCEPI"
}


def get_api_key():
    try:
        import streamlit as st
        return st.secrets.get("FRED_API_KEY", "")
    except Exception:
        return os.getenv("FRED_API_KEY", "")


def fetch_fred_series(series_id, limit=3):
    api_key = get_api_key()

    if not api_key:
        return {
            "value": None,
            "previous": None,
            "date": None,
            "error": "FRED API key not configured"
        }

    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "desc",
        "limit": limit
    }

    try:
        response = requests.get(
            FRED_BASE_URL,
            params=params,
            timeout=15
        )
        response.raise_for_status()

        observations = response.json().get(
            "observations", []
        )

        valid = [
            item for item in observations
            if item.get("value") not in (None, ".")
        ]

        if not valid:
            return {
                "value": None,
                "previous": None,
                "date": None,
                "error": "No valid observations"
            }

        return {
            "value": float(valid[0]["value"]),
            "previous": (
                float(valid[1]["value"])
                if len(valid) > 1 else None
            ),
            "date": valid[0].get("date"),
            "error": None
        }

    except Exception as error:
        return {
            "value": None,
            "previous": None,
            "date": None,
            "error": str(error)
        }


def get_macro_data():
    result = {}

    for name, series_id in SERIES.items():
        result[name] = fetch_fred_series(series_id)

    return result


def calculate_macro_bias(data):
    gold_score = 0
    bitcoin_score = 0
    reasons = []

    fed = data.get("fed_rate", {}).get("value")
    dollar = data.get("dollar_index", {}).get("value")
    ten_year = data.get("us_10y", {}).get("value")
    two_year = data.get("us_2y", {}).get("value")

    # Higher interest rates can pressure Gold and Bitcoin.
    if fed is not None:
        if fed >= 4.0:
            gold_score -= 1
            bitcoin_score -= 1
            reasons.append("Higher policy rate may pressure risk assets")
        elif fed <= 2.0:
            gold_score += 1
            bitcoin_score += 1
            reasons.append("Lower policy rate may support risk assets")

    # Stronger USD can pressure Gold and Bitcoin.
    if dollar is not None:
        if dollar > 120:
            gold_score -= 1
            bitcoin_score -= 1
            reasons.append("Strong broad USD may create headwinds")
        elif dollar < 110:
            gold_score += 1
            bitcoin_score += 1
            reasons.append("Weak broad USD may provide support")

    # Higher Treasury yields increase opportunity cost for Gold.
    if ten_year is not None:
        if ten_year >= 4.5:
            gold_score -= 1
            reasons.append("Higher 10Y yield may pressure Gold")
        elif ten_year <= 3.0:
            gold_score += 1
            reasons.append("Lower 10Y yield may support Gold")

    # Yield curve context only; not a standalone trading signal.
    if ten_year is not None and two_year is not None:
        spread = ten_year - two_year
    else:
        spread = None

    return {
        "gold_score": gold_score,
        "bitcoin_score": bitcoin_score,
        "gold_bias": score_to_bias(gold_score),
        "bitcoin_bias": score_to_bias(bitcoin_score),
        "yield_curve_spread": spread,
        "reasons": reasons
    }


def score_to_bias(score):
    if score >= 2:
        return "BULLISH"
    if score <= -2:
        return "BEARISH"
    return "NEUTRAL"


def get_fundamental_analysis():
    data = get_macro_data()
    analysis = calculate_macro_bias(data)

    return {
        "data": data,
        "analysis": analysis,
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "source": "Federal Reserve Economic Data (FRED)"
    }
