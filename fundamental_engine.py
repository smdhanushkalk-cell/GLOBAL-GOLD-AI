
import os
import requests
from datetime import datetime, timezone


FRED_URL = "https://api.stlouisfed.org/fred/series/observations"


# Latest economic series used by the engine
FRED_SERIES = {
    "FED_RATE": "FEDFUNDS",
    "CPI": "CPIAUCSL",
    "CORE_CPI": "CPILFESL",
    "UNEMPLOYMENT": "UNRATE",
    "TREASURY_10Y": "DGS10",
    "TREASURY_2Y": "DGS2",
    "DXY_PROXY": "DTWEXBGS",
    "PCE": "PCEPI"
}


def get_fred_latest(series_id, api_key):
    try:
        params = {
            "series_id": series_id,
            "api_key": api_key,
            "file_type": "json",
            "sort_order": "desc",
            "limit": 2
        }

        response = requests.get(
            FRED_URL,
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
            return None

        latest = valid[0]

        return {
            "value": float(latest["value"]),
            "date": latest["date"]
        }

    except Exception:
        return None


def get_fred_data():
    api_key = os.getenv("FRED_API_KEY")

    if not api_key:
        return {
            "success": False,
            "error": "FRED_API_KEY is missing from environment."
        }

    results = {}

    for name, series_id in FRED_SERIES.items():
        results[name] = get_fred_latest(
            series_id,
            api_key
        )

    available = sum(
        value is not None for value in results.values()
    )

    return {
        "success": available > 0,
        "data": results,
        "available_series": available,
        "total_series": len(FRED_SERIES),
        "updated_at": datetime.now(
            timezone.utc
        ).isoformat()
    }


def calculate_fundamental_bias(data):
    if not data or not data.get("success"):
        return {
            "gold": "WAIT",
            "bitcoin": "WAIT",
            "reason": "Economic data unavailable."
        }

    values = data.get("data", {})

    gold_score = 0
    bitcoin_score = 0
    reasons = []

    # Higher interest rates can pressure Gold and risk assets.
    fed = values.get("FED_RATE")

    if fed:
        if fed["value"] >= 4.0:
            gold_score -= 1
            bitcoin_score -= 1
            reasons.append("Relatively high Fed rate")

        elif fed["value"] <= 2.0:
            gold_score += 1
            bitcoin_score += 1
            reasons.append("Relatively low Fed rate")

    # Higher Treasury yields can pressure non-yielding Gold.
    yield10 = values.get("TREASURY_10Y")

    if yield10:
        if yield10["value"] >= 4.5:
            gold_score -= 1
            reasons.append("High 10Y Treasury yield")

        elif yield10["value"] <= 3.0:
            gold_score += 1
            reasons.append("Low 10Y Treasury yield")

    # Broad dollar strength can pressure Gold.
    dollar = values.get("DXY_PROXY")

    if dollar:
        if dollar["value"] >= 120:
            gold_score -= 1
            reasons.append("Strong broad US dollar index")

        elif dollar["value"] <= 110:
            gold_score += 1
            reasons.append("Weak broad US dollar index")

    # Inflation level alone is not a reliable directional signal.
    cpi = values.get("CPI")
    pce = values.get("PCE")

    if cpi:
        reasons.append(
            "Latest CPI index: " + str(cpi["value"])
        )

    if pce:
        reasons.append(
            "Latest PCE index: " + str(pce["value"])
        )

    def label(score):
        if score >= 2:
            return "BULLISH BIAS"

        if score <= -2:
            return "BEARISH BIAS"

        return "NEUTRAL / WAIT"

    return {
        "gold": label(gold_score),
        "bitcoin": label(bitcoin_score),
        "gold_score": gold_score,
        "bitcoin_score": bitcoin_score,
        "reasons": reasons,
        "warning": (
            "Macro indicators are context, not trade signals. "
            "Check actual-versus-forecast releases and market reaction."
        )
    }


def get_fundamental_analysis():
    data = get_fred_data()

    return {
        "economic_data": data,
        "bias": calculate_fundamental_bias(data)
    }


if __name__ == "__main__":
    print(get_fundamental_analysis())
