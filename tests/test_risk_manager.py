
# VOLTEDGE - Risk Manager Test

from engine.risk_manager import (
    calculate_position_size,
    calculate_trade_levels,
    portfolio_risk_check
)


def main():

    capital = 20000
    entry = 1000
    atr = 20

    levels = calculate_trade_levels(
        entry_price=entry,
        atr=atr
    )

    position = calculate_position_size(
        capital=capital,
        entry_price=entry,
        stop_loss=levels["Stop_Loss"],
        risk_percent=1
    )

    exposure = portfolio_risk_check(
        capital=capital,
        current_exposure=0,
        proposed_trade_value=position["Capital_Required"]
    )

    print("\n⚡ VOLTEDGE RISK MANAGER")
    print("=" * 40)

    print("\nTrade levels:")
    for key, value in levels.items():
        print(f"{key}: {value}")

    print("\nPosition sizing:")
    for key, value in position.items():
        print(f"{key}: {value}")

    print("\nPortfolio exposure:")
    for key, value in exposure.items():
        print(f"{key}: {value}")

    assert position["Actual_Risk"] <= 200
    assert exposure["Approved"] is True

    print("\nRISK MANAGER VALIDATION: PASSED")


if __name__ == "__main__":
    main()
