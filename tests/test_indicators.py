
# ⚡ VOLTEDGE - Indicator Test

from data.market_data import download_history
from engine.indicators import (
    add_indicators,
    get_latest_analysis
)


def main():

    print("\nVOLTEDGE TECHNICAL ANALYSIS")
    print("=" * 45)

    data = download_history("RELIANCE")

    result = add_indicators(data)

    print("\nLatest indicator values:")
    print(result.tail(5).to_string())

    print("\nLatest analysis:")
    analysis = get_latest_analysis(data)

    for key, value in analysis.items():
        print(f"{key}: {value}")

    print("\nIndicator validation:")

    required = [
        "SMA_20",
        "SMA_50",
        "RSI_14",
        "AVG_VOLUME_20",
        "ATR_14"
    ]

    for column in required:
        assert column in result.columns
        assert result[column].notna().any()
        print(f"{column}: PASSED")

    print("\nVOLTEDGE INDICATOR ENGINE READY")


if __name__ == "__main__":
    main()
