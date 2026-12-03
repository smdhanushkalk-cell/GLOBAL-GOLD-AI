
import yfinance as yf
import pandas as pd


TICKER = "GC=F"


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

    rs = avg_gain / avg_loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + rs))

    return rsi


def calculate_indicators(data):
    df = data.copy()

    df["EMA50"] = df["Close"].ewm(
        span=50, adjust=False
    ).mean()

    df["EMA200"] = df["Close"].ewm(
        span=200, adjust=False
    ).mean()

    df["RSI"] = calculate_rsi(df["Close"])

    ema12 = df["Close"].ewm(
        span=12, adjust=False
    ).mean()

    ema26 = df["Close"].ewm(
        span=26, adjust=False
    ).mean()

    df["MACD"] = ema12 - ema26

    df["MACD_Signal"] = df["MACD"].ewm(
        span=9, adjust=False
    ).mean()

    previous_close = df["Close"].shift(1)

    true_range = pd.concat(
        [
            df["High"] - df["Low"],
            (df["High"] - previous_close).abs(),
            (df["Low"] - previous_close).abs()
        ],
        axis=1
    ).max(axis=1)

    df["ATR"] = true_range.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    df["Support"] = df["Low"].rolling(20).min()
    df["Resistance"] = df["High"].rolling(20).max()

    return df


def analyze_timeframe(data):
    if data is None or len(data) < 200:
        return {"status": "INSUFFICIENT DATA"}

    df = calculate_indicators(data)
    last = df.iloc[-1]

    required = [
        "EMA50", "EMA200", "RSI",
        "MACD", "MACD_Signal",
        "ATR", "Support", "Resistance"
    ]

    if any(pd.isna(last[key]) for key in required):
        return {"status": "INDICATORS NOT READY"}

    bullish = (
        last["Close"] > last["EMA50"]
        and last["EMA50"] > last["EMA200"]
        and last["RSI"] > 50
        and last["MACD"] > last["MACD_Signal"]
    )

    bearish = (
        last["Close"] < last["EMA50"]
        and last["EMA50"] < last["EMA200"]
        and last["RSI"] < 50
        and last["MACD"] < last["MACD_Signal"]
    )

    if bullish:
        signal = "BUY BIAS"
    elif bearish:
        signal = "SELL BIAS"
    else:
        signal = "WAIT / MIXED"

    return {
        "status": "AVAILABLE",
        "price": round(float(last["Close"]), 2),
        "ema50": round(float(last["EMA50"]), 2),
        "ema200": round(float(last["EMA200"]), 2),
        "rsi": round(float(last["RSI"]), 2),
        "macd": round(float(last["MACD"]), 4),
        "macd_signal": round(float(last["MACD_Signal"]), 4),
        "atr": round(float(last["ATR"]), 2),
        "support": round(float(last["Support"]), 2),
        "resistance": round(float(last["Resistance"]), 2),
        "technical_bias": signal
    }


def get_technical_analysis():
    try:
        data = yf.Ticker(TICKER).history(
            period="60d",
            interval="1h",
            auto_adjust=False
        )

        if data.empty:
            return {"error": "GOLD DATA UNAVAILABLE"}

        data = data[["Open", "High", "Low", "Close", "Volume"]]
        data = data.dropna()

        # Build 4-hour candles from hourly data
        four_hour = data.resample("4h").agg({
            "Open": "first",
            "High": "max",
            "Low": "min",
            "Close": "last",
            "Volume": "sum"
        }).dropna()

        # Build daily candles from hourly data
        daily = data.resample("1D").agg({
            "Open": "first",
            "High": "max",
            "Low": "min",
            "Close": "last",
            "Volume": "sum"
        }).dropna()

        return {
            "1H": analyze_timeframe(data),
            "4H": analyze_timeframe(four_hour),
            "24H": analyze_timeframe(daily)
        }

    except Exception as error:
        return {"error": str(error)}


if __name__ == "__main__":
    results = get_technical_analysis()

    for timeframe, result in results.items():
        print("\n", timeframe)
        print(result)
