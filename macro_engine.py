
import yfinance as yf
import pandas as pd


TICKERS = {
    "Gold Futures": "GC=F",
    "US Dollar Index": "DX-Y.NYB",
    "US 10Y Treasury Yield": "^TNX"
}


def get_macro_data():
    results = {}

    for name, ticker in TICKERS.items():
        try:
            data = yf.download(
                ticker,
                period="5d",
                interval="1d",
                progress=False,
                auto_adjust=True
            )

            if data.empty:
                results[name] = {
                    "price": None,
                    "change_percent": None,
                    "status": "DATA UNAVAILABLE"
                }
                continue

            close = data["Close"]

            if isinstance(close, pd.DataFrame):
                close = close.iloc[:, 0]

            latest = float(close.iloc[-1])
            previous = (
                float(close.iloc[-2])
                if len(close) > 1 else latest
            )

            change = (
                ((latest - previous) / previous) * 100
                if previous else 0
            )

            results[name] = {
                "price": latest,
                "change_percent": change,
                "status": "AVAILABLE"
            }

        except Exception as error:
            results[name] = {
                "price": None,
                "change_percent": None,
                "status": "ERROR"
            }

    return results


def get_macro_summary(data):
    dollar = data.get("US Dollar Index", {})
    yield_10y = data.get("US 10Y Treasury Yield", {})

    if (
        dollar.get("change_percent") is None
        or yield_10y.get("change_percent") is None
    ):
        return "INSUFFICIENT DATA"

    dxy_change = dollar["change_percent"]
    yield_change = yield_10y["change_percent"]

    if dxy_change < 0 and yield_change < 0:
        return "POTENTIALLY GOLD SUPPORTIVE"

    if dxy_change > 0 and yield_change > 0:
        return "POTENTIALLY GOLD NEGATIVE"

    return "MIXED MACRO CONDITIONS"


if __name__ == "__main__":
    macro = get_macro_data()

    for name, values in macro.items():
        print(name, values)

    print("Macro Summary:", get_macro_summary(macro))
