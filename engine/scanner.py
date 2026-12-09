
# ⚡ VOLTEDGE - Stock Scanner

import pandas as pd

from data.market_data import download_history
from data.stock_universe import NIFTY_50
from engine.indicators import add_indicators


def analyze_stock(symbol):

    try:
        data = download_history(symbol, period="1y")

        df = add_indicators(data).dropna()

        if df.empty:
            return None

        latest = df.iloc[-1]

        close = float(latest["Close"])
        sma20 = float(latest["SMA_20"])
        sma50 = float(latest["SMA_50"])
        rsi = float(latest["RSI_14"])
        volume = float(latest["Volume"])
        avg_volume = float(latest["AVG_VOLUME_20"])
        atr = float(latest["ATR_14"])

        volume_ratio = (
            volume / avg_volume if avg_volume > 0 else 0
        )

        conditions = {
            "Above_SMA50": close > sma50,
            "SMA20_Above_SMA50": sma20 > sma50,
            "Above_SMA20": close > sma20,
            "RSI_Healthy": 50 <= rsi <= 65,
            "Volume_Confirmed": volume_ratio >= 1.2
        }

        score = sum(conditions.values())

        return {
            "Symbol": symbol,
            "Date": df.index[-1].strftime("%Y-%m-%d"),
            "Close": round(close, 2),
            "SMA20": round(sma20, 2),
            "SMA50": round(sma50, 2),
            "RSI": round(rsi, 2),
            "Volume_Ratio": round(volume_ratio, 2),
            "ATR": round(atr, 2),
            "Score": score,
            "Conditions": conditions
        }

    except Exception as error:
        print(f"Skipping {symbol}: {error}")
        return None


def scan_market(symbols=None):

    if symbols is None:
        symbols = NIFTY_50

    results = []

    print("\n⚡ VOLTEDGE MARKET SCANNER")
    print("=" * 50)

    for index, symbol in enumerate(symbols, start=1):

        print(
            f"Scanning {symbol} "
            f"({index}/{len(symbols)})..."
        )

        result = analyze_stock(symbol)

        if result is not None:
            results.append(result)

    if not results:
        return pd.DataFrame()

    output = pd.DataFrame(results)

    output = output.sort_values(
        by=["Score", "RSI"],
        ascending=[False, False]
    )

    return output.reset_index(drop=True)
