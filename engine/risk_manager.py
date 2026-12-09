
# ⚡ VOLTEDGE - Risk Management Engine

def calculate_position_size(
    capital,
    entry_price,
    stop_loss,
    risk_percent=1.0
):
    """
    Calculate position size using fixed fractional risk.

    Returns quantity, risk amount and capital required.
    """

    if capital <= 0:
        raise ValueError("Capital must be positive")

    if entry_price <= 0:
        raise ValueError("Entry price must be positive")

    if stop_loss <= 0 or stop_loss >= entry_price:
        raise ValueError("Stop loss must be below entry price")

    if not 0 < risk_percent <= 100:
        raise ValueError("Invalid risk percentage")

    risk_amount = capital * risk_percent / 100

    risk_per_share = entry_price - stop_loss

    quantity_by_risk = int(
        risk_amount / risk_per_share
    )

    quantity_by_capital = int(
        capital // entry_price
    )

    quantity = min(
        quantity_by_risk,
        quantity_by_capital
    )

    capital_required = quantity * entry_price

    actual_risk = quantity * risk_per_share

    return {
        "Quantity": quantity,
        "Risk_Amount": round(risk_amount, 2),
        "Actual_Risk": round(actual_risk, 2),
        "Capital_Required": round(capital_required, 2),
        "Unused_Capital": round(
            capital - capital_required, 2
        )
    }


def calculate_trade_levels(
    entry_price,
    atr,
    stop_multiplier=1.5,
    reward_risk=2.0
):
    """Calculate ATR-based stop-loss and target."""

    if entry_price <= 0 or atr <= 0:
        raise ValueError("Price and ATR must be positive")

    stop_loss = entry_price - (
        stop_multiplier * atr
    )

    if stop_loss <= 0:
        raise ValueError("Calculated stop loss is invalid")

    risk = entry_price - stop_loss

    target = entry_price + (
        reward_risk * risk
    )

    return {
        "Entry": round(entry_price, 2),
        "Stop_Loss": round(stop_loss, 2),
        "Target": round(target, 2),
        "Risk_Per_Share": round(risk, 2),
        "Reward_Per_Share": round(
            target - entry_price, 2
        )
    }


def portfolio_risk_check(
    capital,
    current_exposure,
    proposed_trade_value,
    max_exposure_percent=80
):
    """Check whether a proposed position fits exposure limits."""

    if capital <= 0:
        raise ValueError("Capital must be positive")

    total_exposure = (
        current_exposure + proposed_trade_value
    )

    exposure_percent = (
        total_exposure / capital * 100
    )

    return {
        "Total_Exposure": round(total_exposure, 2),
        "Exposure_Percent": round(
            exposure_percent, 2
        ),
        "Approved": (
            exposure_percent <= max_exposure_percent
        )
    }
