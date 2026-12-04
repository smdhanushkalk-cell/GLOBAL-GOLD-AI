
import json
import urllib.parse
import urllib.request
import streamlit as st

FRED_API_URL = "https://api.stlouisfed.org/fred/series/observations"

FRED_SERIES = {
    "CPI Inflation": "CPIAUCSL",
    "PCE Inflation": "PCEPI",
    "Unemployment Rate": "UNRATE",
    "Federal Funds Rate": "FEDFUNDS",
    "US 2-Year Treasury Yield": "DGS2",
    "US 10-Year Treasury Yield": "DGS10",
}


def get_api_key():
    try:
        return st.secrets["FRED_API_KEY"]
    except Exception:
        return None


def fetch_fred_series(series_id, limit=2):
    api_key = get_api_key()

    if not api_key:
        return {
            "success": False,
            "error": "FRED API key not configured"
        }

    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "sort_order": "desc",
        "limit": limit,
    }

    url = FRED_API_URL + "?" + urllib.parse.urlencode(params)

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "GLOBAL-GOLD-AI/2.0"}
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))

        observations = [
            item for item in data.get("observations", [])
            if item.get("value") not in (None, ".", "")
        ]

        if not observations:
            return {
                "success": False,
                "error": "No observations available"
            }

        latest = observations[0]

        previous = observations[1] if len(observations) > 1 else None

        latest_value = float(latest["value"])
        previous_value = (
            float(previous["value"]) if previous else None
        )

        change = (
            latest_value - previous_value
            if previous_value is not None else None
        )

        return {
            "success": True,
            "series_id": series_id,
            "date": latest["date"],
            "value": latest_value,
            "previous_value": previous_value,
            "change": change,
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


def get_fundamental_data():
    results = {}

    for name, series_id in FRED_SERIES.items():
        results[name] = fetch_fred_series(series_id)

    return results
