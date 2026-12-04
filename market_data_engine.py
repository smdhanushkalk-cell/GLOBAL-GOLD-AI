
import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone


BINANCE_URL = "https://api.binance.com/api/v3/klines"
YAHOO_URL = "https://query1.finance.yahoo.com/v8/finance/chart/"


def request_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(req, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def format_candle(timestamp, values):
    return {
        "time": datetime.fromtimestamp(
            timestamp, timezone.utc
        ).isoformat(),
        "open": float(values[0]),
        "high": float(values[1]),
        "low": float(values[2]),
        "close": float(values[3]),
        "volume": float(values[4] or 0)
    }


def get_bitcoin_data(interval="1m", limit=100):
    try:
        params = urllib.parse.urlencode({
            "symbol": "BTCUSDT",
            "interval": interval,
            "limit": limit
        })

        data = request_json(f"{BINANCE_URL}?{params}")

        candles = [
            format_candle(
                int(row[0]) / 1000,
                [row[1], row[2], row[3], row[4], row[5]]
            )
            for row in data
        ]

        return {
            "success": True,
            "asset": "BITCOIN",
            "symbol": "BTCUSDT",
            "source": "Binance Public API",
            "interval": interval,
            "price": candles[-1]["close"] if candles else None,
            "candles": candles,
            "updated_at": datetime.now(timezone.utc).isoformat()
        }

    except Exception as error:
        return {
            "success": False,
            "asset": "BITCOIN",
            "error": str(error)
        }


def get_gold_data(interval="1m"):
    try:
        supported = {
            "1m": "1m",
            "5m": "5m",
            "15m": "15m",
            "1h": "1h"
        }

        if interval not in supported:
            raise ValueError("Unsupported Gold timeframe")

        symbol = urllib.parse.quote("GC=F", safe="")
        url = (
            f"{YAHOO_URL}{symbol}"
            f"?range=5d&interval={supported[interval]}"
        )

        data = request_json(url)

        result = data["chart"]["result"][0]
        timestamps = result["timestamp"]
        quote = result["indicators"]["quote"][0]

        candles = []

        for i, timestamp in enumerate(timestamps):
            values = [
                quote["open"][i],
                quote["high"][i],
                quote["low"][i],
                quote["close"][i],
                quote["volume"][i]
            ]

            if any(value is None for value in values[:4]):
                continue

            candles.append(
                format_candle(timestamp, values)
            )

        if not candles:
            raise ValueError("No Gold market data received")

        return {
            "success": True,
            "asset": "GOLD",
            "symbol": "GC=F",
            "source": "Yahoo Finance Gold Futures",
            "interval": interval,
            "price": candles[-1]["close"],
            "candles": candles,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "warning": "Gold Futures proxy, not XM XAUUSD price"
        }

    except Exception as error:
        return {
            "success": False,
            "asset": "GOLD",
            "error": str(error)
        }


def get_all_market_data(interval="1m", limit=100):
    return {
        "gold": get_gold_data(interval),
        "bitcoin": get_bitcoin_data(interval, limit),
        "generated_at": datetime.now(timezone.utc).isoformat()
    }
