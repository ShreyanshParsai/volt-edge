
# ⚡ VOLTEDGE - Scanner Test

from engine.scanner import scan_market


def main():

    # Start with 5 stocks to test the scanner.
    test_stocks = [
        "RELIANCE",
        "INFY",
        "HDFCBANK",
        "SBIN",
        "TCS"
    ]

    results = scan_market(test_stocks)

    print("\n" + "=" * 65)
    print("VOLTEDGE SCANNER RESULTS")
    print("=" * 65)

    if results.empty:
        print("No results returned. Check data availability.")
        return

    columns = [
        "Symbol",
        "Close",
        "RSI",
        "Volume_Ratio",
        "Score"
    ]

    print(results[columns].to_string(index=False))

    print("\nSCANNER VALIDATION")

    assert results["Score"].between(0, 5).all()
    assert results["Symbol"].is_unique

    print("Score validation: PASSED")
    print("Duplicate validation: PASSED")

    print("\nVOLTEDGE SCANNER READY")


if __name__ == "__main__":
    main()
