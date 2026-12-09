
# ⚡ VOLTEDGE - Technical Indicator Engine

import pandas as pd


def calculate_sma(data, period):
    """Calculate Simple Moving Average."""
    return data["Close"].rolling(
        window=period,
        min_periods=period
    ).mean()


def calculate_rsi(data, period=14):
    """Calculate RSI using Wilder-style smoothing."""

    delta = data["Close"].diff()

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

    rs = avg_gain / avg_loss

    rsi = 100 - (100 / (1 + rs))

    # Handle stocks with no losses or no price movement
    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain > 0), 100
    )
    rsi = rsi.mask(
        (avg_gain == 0) & (avg_loss == 0), 50
    )

    return rsi


def calculate_atr(data, period=14):
    """Calculate Average True Range."""

    previous_close = data["Close"].shift(1)

    true_range = pd.concat(
        [
            data["High"] - data["Low"],
            (data["High"] - previous_close).abs(),
            (data["Low"] - previous_close).abs()
        ],
        axis=1
    ).max(axis=1)

    return true_range.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False
    ).mean()


def add_indicators(data):
    """Add all technical indicators to market data."""

    df = data.copy()

    df["SMA_20"] = calculate_sma(df, 20)
    df["SMA_50"] = calculate_sma(df, 50)
    df["RSI_14"] = calculate_rsi(df, 14)

    df["AVG_VOLUME_20"] = (
        df["Volume"].rolling(20).mean()
    )

    df["ATR_14"] = calculate_atr(df, 14)

    return df


def get_latest_analysis(data):
    """Return the latest available indicator readings."""

    df = add_indicators(data)

    latest = df.dropna().iloc[-1]

    return {
        "Date": df.dropna().index[-1],
        "Close": round(float(latest["Close"]), 2),
        "SMA_20": round(float(latest["SMA_20"]), 2),
        "SMA_50": round(float(latest["SMA_50"]), 2),
        "RSI_14": round(float(latest["RSI_14"]), 2),
        "AVG_VOLUME_20": round(
            float(latest["AVG_VOLUME_20"]), 0
        ),
        "ATR_14": round(float(latest["ATR_14"]), 2)
    }
