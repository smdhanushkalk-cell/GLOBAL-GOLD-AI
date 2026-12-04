
import pandas as pd
import numpy as np


TIMEFRAMES = ["1m", "5m", "15m", "1h", "4h", "1d"]


def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    return (100 - 100 / (1 + rs)).fillna(50)


def calculate_indicators(data):
    df = pd.DataFrame(data).copy()

    required = ["open", "high", "low", "close", "volume"]

    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=required).copy()

    close = df["close"]
    high = df["high"]
    low = df["low"]

    df["ema9"] = close.ewm(span=9, adjust=False).mean()
    df["ema21"] = close.ewm(span=21, adjust=False).mean()
    df["ema50"] = close.ewm(span=50, adjust=False).mean()
    df["ema200"] = close.ewm(span=200, adjust=False).mean()

    df["rsi"] = calculate_rsi(close)

    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()

    df["macd"] = ema12 - ema26
    df["macd_signal"] = df["macd"].ewm(
        span=9, adjust=False
    ).mean()

    previous_close = close.shift(1)

    true_range = pd.concat(
        [
            high - low,
            (high - previous_close).abs(),
            (low - previous_close).abs()
        ],
        axis=1
    ).max(axis=1)

    df["atr"] = true_range.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    df["support"] = low.rolling(20).min().shift(1)
    df["resistance"] = high.rolling(20).max().shift(1)

    df["volume_avg"] = df["volume"].rolling(20).mean()

    return df


def analyze_technical(candles):
    try:
        if not candles or len(candles) < 200:
            return {
                "success": False,
                "signal": "WAIT",
                "reason": "At least 200 candles required."
            }

        df = calculate_indicators(candles)

        if len(df) < 200:
            return {
                "success": False,
                "signal": "WAIT",
                "reason": "Insufficient valid candle data."
            }

        last = df.iloc[-1]

        fields = [
            "ema9", "ema21", "ema50", "ema200",
            "rsi", "macd", "macd_signal", "atr",
            "support", "resistance", "volume_avg"
        ]

        if any(pd.isna(last[field]) for field in fields):
            return {
                "success": False,
                "signal": "WAIT",
                "reason": "Indicators are not ready."
            }

        score = 0
        reasons = []

        if last["ema9"] > last["ema21"]:
            score += 1
            reasons.append("Short-term bullish EMA")

        else:
            score -= 1
            reasons.append("Short-term bearish EMA")

        if last["ema50"] > last["ema200"]:
            score += 2
            reasons.append("Major bullish trend")

        else:
            score -= 2
            reasons.append("Major bearish trend")

        if last["close"] > last["ema50"]:
            score += 1
            reasons.append("Price above EMA50")

        else:
            score -= 1
            reasons.append("Price below EMA50")

        if last["macd"] > last["macd_signal"]:
            score += 1
            reasons.append("MACD bullish")

        else:
            score -= 1
            reasons.append("MACD bearish")

        if last["rsi"] > 50:
            score += 1
            reasons.append("RSI bullish")

        else:
            score -= 1
            reasons.append("RSI bearish")

        if last["rsi"] >= 75:
            reasons.append("Overbought - caution")

        if last["rsi"] <= 25:
            reasons.append("Oversold - caution")

        if score >= 4 and last["rsi"] < 75:
            signal = "BUY BIAS"

        elif score <= -4 and last["rsi"] > 25:
            signal = "SELL BIAS"

        else:
            signal = "WAIT"

        strength = min(100, round(abs(score) / 6 * 100))

        return {
            "success": True,
            "signal": signal,
            "score": score,
            "strength": strength,
            "price": round(float(last["close"]), 5),
            "ema9": round(float(last["ema9"]), 5),
            "ema21": round(float(last["ema21"]), 5),
            "ema50": round(float(last["ema50"]), 5),
            "ema200": round(float(last["ema200"]), 5),
            "rsi": round(float(last["rsi"]), 2),
            "macd": round(float(last["macd"]), 5),
            "macd_signal": round(float(last["macd_signal"]), 5),
            "atr": round(float(last["atr"]), 5),
            "support": round(float(last["support"]), 5),
            "resistance": round(float(last["resistance"]), 5),
            "volume": float(last["volume"]),
            "volume_average": float(last["volume_avg"]),
            "reasons": reasons,
            "candles_analyzed": len(df),
            "warning": "Technical bias only. Not a confirmed entry."
        }

    except Exception as error:
        return {
            "success": False,
            "signal": "WAIT",
            "reason": str(error)
        }


def analyze_multiple_timeframes(market_data):
    results = {}

    for timeframe in TIMEFRAMES:
        candles = market_data.get(timeframe, [])
        results[timeframe] = analyze_technical(candles)

    return results


def combine_timeframe_bias(results):
    buy = 0
    sell = 0
    available = 0

    for timeframe, result in results.items():
        if not result.get("success"):
            continue

        available += 1

        weight = {
            "1m": 1,
            "5m": 1,
            "15m": 2,
            "1h": 3,
            "4h": 4,
            "1d": 5
        }.get(timeframe, 1)

        if result["signal"] == "BUY BIAS":
            buy += weight

        elif result["signal"] == "SELL BIAS":
            sell += weight

    if available == 0:
        return {
            "signal": "WAIT",
            "reason": "No valid timeframe data."
        }

    if buy >= 8 and buy > sell * 1.5:
        decision = "BUY BIAS"

    elif sell >= 8 and sell > buy * 1.5:
        decision = "SELL BIAS"

    else:
        decision = "WAIT"

    return {
        "signal": decision,
        "buy_weight": buy,
        "sell_weight": sell,
        "available_timeframes": available,
        "reason": "Multi-timeframe technical confirmation only."
    }
