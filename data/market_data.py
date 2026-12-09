
# VOLTEDGE - Market Data Engine

import yfinance as yf
import pandas as pd

from data.stock_universe import get_yahoo_ticker

REQUIRED_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def download_history(symbol, period="1y", interval="1d"):
    """Download and validate historical NSE stock data."""

    ticker = get_yahoo_ticker(symbol)

    try:
        df = yf.download(
            ticker,
            period=period,
            interval=interval,
            auto_adjust=True,
            progress=False,
            threads=False,
            timeout=20
        )

        if df.empty:
            raise ValueError(f"No data available for {ticker}")

        # Handle Yahoo Finance multi-level columns
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        missing = [
            col for col in REQUIRED_COLUMNS
            if col not in df.columns
        ]

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        df = df[REQUIRED_COLUMNS].copy()
        df = df.dropna()
        df.index.name = "Date"

        if (df["Close"] <= 0).any():
            raise ValueError("Invalid closing prices")

        return df

    except Exception as error:
        raise RuntimeError(
            f"Could not download {ticker}: {error}"
        ) from error


if __name__ == "__main__":

    data = download_history("RELIANCE")

    print("\n⚡ VOLTEDGE MARKET DATA ENGINE")
    print("=" * 45)

    print("\nLatest 5 observations:")
    print(data.tail())

    print("\nTotal observations:", len(data))
    print("\nData validation: PASSED")
