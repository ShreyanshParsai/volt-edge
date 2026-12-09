
# VOLTEDGE - Historical Backtesting Engine

import pandas as pd

from engine.indicators import add_indicators


def run_backtest(
    data,
    initial_capital=20000,
    risk_per_trade=0.01,
    stop_atr=1.5,
    reward_risk=2.0,
    max_holding_days=15,
    cost_bps=30
):
    """
    Long-only swing strategy.

    Signal: calculated using completed daily candle.
    Entry: next trading day's open.
    Exit: stop, target, or maximum holding period.

    cost_bps represents estimated total round-trip
    trading friction in basis points.
    """

    df = add_indicators(data).dropna().copy()

    trades = []
    capital = float(initial_capital)
    i = 0

    while i < len(df) - 1:

        signal = df.iloc[i]

        # Entry conditions known at the signal-day close
        conditions = (
            signal["Close"] > signal["SMA_20"]
            and signal["SMA_20"] > signal["SMA_50"]
            and 50 <= signal["RSI_14"] <= 65
            and signal["Volume"] >=
                1.2 * signal["AVG_VOLUME_20"]
        )

        if not conditions:
            i += 1
            continue

        # Enter on the next trading day's open
        entry_index = i + 1
        entry_bar = df.iloc[entry_index]

        entry_price = float(entry_bar["Open"])
        atr = float(signal["ATR_14"])

        if entry_price <= 0 or atr <= 0:
            i += 1
            continue

        stop_distance = stop_atr * atr

        stop_price = entry_price - stop_distance
        target_price = (
            entry_price + reward_risk * stop_distance
        )

        if stop_price <= 0:
            i += 1
            continue

        # Position size: risk 1% of current capital
        risk_amount = capital * risk_per_trade

        quantity = int(risk_amount / stop_distance)

        # Do not use more capital than available
        quantity = min(
            quantity,
            int(capital // entry_price)
        )

        if quantity <= 0:
            i += 1
            continue

        last_index = min(
            entry_index + max_holding_days - 1,
            len(df) - 1
        )

        exit_price = None
        exit_index = None
        exit_reason = None

        for j in range(entry_index, last_index + 1):

            bar = df.iloc[j]

            open_price = float(bar["Open"])
            low_price = float(bar["Low"])
            high_price = float(bar["High"])

            # Handle opening gaps conservatively
            if open_price <= stop_price:
                exit_price = open_price
                exit_reason = "Stop loss gap"
                exit_index = j
                break

            if open_price >= target_price:
                exit_price = target_price
                exit_reason = "Target"
                exit_index = j
                break

            # If both levels are touched, assume stop first
            if low_price <= stop_price:
                exit_price = stop_price
                exit_reason = "Stop loss"
                exit_index = j
                break

            if high_price >= target_price:
                exit_price = target_price
                exit_reason = "Target"
                exit_index = j
                break

        # Exit at closing price if neither level was hit
        if exit_price is None:
            exit_index = last_index
            exit_price = float(df.iloc[last_index]["Close"])
            exit_reason = "Time exit"

        gross_pnl = (
            exit_price - entry_price
        ) * quantity

        transaction_cost = (
            entry_price * quantity
            + exit_price * quantity
        ) * cost_bps / 10000

        net_pnl = gross_pnl - transaction_cost

        capital_before = capital
        capital += net_pnl

        trades.append({
            "Entry_Date": df.index[entry_index],
            "Exit_Date": df.index[exit_index],
            "Entry_Price": round(entry_price, 2),
            "Exit_Price": round(exit_price, 2),
            "Quantity": quantity,
            "Stop_Loss": round(stop_price, 2),
            "Target": round(target_price, 2),
            "Exit_Reason": exit_reason,
            "Gross_PnL": round(gross_pnl, 2),
            "Costs": round(transaction_cost, 2),
            "Net_PnL": round(net_pnl, 2),
            "Return_Percent": round(
                net_pnl / (entry_price * quantity) * 100,
                2
            ),
            "Capital_Before": round(capital_before, 2),
            "Capital_After": round(capital, 2)
        })

        # Prevent overlapping positions
        i = exit_index + 1

    
    trades_df = pd.DataFrame(trades)

    if trades_df.empty:
        summary = {
            "Initial_Capital": initial_capital,
            "Final_Capital": initial_capital,
            "Total_Trades": 0,
            "Win_Rate": 0,
            "Net_PnL": 0,
            "Return_Percent": 0,
            "Gross_Profit": 0,
            "Gross_Loss": 0,
            "Profit_Factor": None,
            "Average_Win": 0,
            "Average_Loss": 0,
            "Expectancy": 0,
            "Max_Drawdown_Percent": 0
        }

    else:
        wins_df = trades_df[trades_df["Net_PnL"] > 0]
        losses_df = trades_df[trades_df["Net_PnL"] < 0]

        wins = len(wins_df)
        total_trades = len(trades_df)

        gross_profit = wins_df["Net_PnL"].sum()
        gross_loss = abs(losses_df["Net_PnL"].sum())

        # Profit factor
        if gross_loss > 0:
            profit_factor = gross_profit / gross_loss
        else:
            profit_factor = None

        # Average winning and losing trade
        average_win = (
            wins_df["Net_PnL"].mean() if wins > 0 else 0
        )

        average_loss = (
            losses_df["Net_PnL"].mean()
            if len(losses_df) > 0 else 0
        )

        # Expectancy: average net P&L per trade
        expectancy = trades_df["Net_PnL"].mean()

        # Trade-based equity curve
        equity = pd.Series(
            [initial_capital] +
            trades_df["Capital_After"].tolist()
        )

        running_peak = equity.cummax()

        drawdown = (
            (equity - running_peak) / running_peak
        ) * 100

        max_drawdown = abs(drawdown.min())

        summary = {
            "Initial_Capital": initial_capital,
            "Final_Capital": round(capital, 2),
            "Total_Trades": total_trades,
            "Win_Rate": round(
                wins / total_trades * 100, 2
            ),
            "Net_PnL": round(
                trades_df["Net_PnL"].sum(), 2
            ),
            "Return_Percent": round(
                (capital / initial_capital - 1) * 100,
                2
            ),
            "Gross_Profit": round(gross_profit, 2),
            "Gross_Loss": round(gross_loss, 2),
            "Profit_Factor": (
                round(profit_factor, 2)
                if profit_factor is not None else None
            ),
            "Average_Win": round(average_win, 2),
            "Average_Loss": round(average_loss, 2),
            "Expectancy": round(expectancy, 2),
            "Max_Drawdown_Percent": round(
                max_drawdown, 2
            )
        }

    return trades_df, summary
