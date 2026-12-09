
import streamlit as st
import pandas as pd

from config import (
    APP_NAME,
    APP_TAGLINE,
    INITIAL_CAPITAL,
    MAX_PORTFOLIO_EXPOSURE
)

from data.market_data import download_history
from data.stock_universe import NIFTY_50
from engine.indicators import add_indicators
from engine.scanner import scan_market
from engine.backtester import run_backtest

# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title=APP_NAME,
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------------------------------
# CUSTOM DESIGN
# -------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #080B12;
    color: #F2F4F8;
}

section[data-testid="stSidebar"] {
    background-color: #101521;
}

h1, h2, h3 {
    color: #F5F7FA;
}

div[data-testid="stMetric"] {
    background-color: #141B29;
    border: 1px solid #283247;
    padding: 18px;
    border-radius: 12px;
}

div[data-testid="stMetricValue"] {
    color: #FACC15;
}

.stButton > button {
    background-color: #FACC15;
    color: #080B12;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# SIDEBAR
# -------------------------------------------------

st.sidebar.title("⚡ VoltEdge")
st.sidebar.caption(APP_TAGLINE)

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Overview",
        "Market Scanner",
        "Stock Analysis",
        "Backtesting"
    ]
)

st.sidebar.divider()

st.sidebar.metric(
    "Research Capital",
    f"₹{INITIAL_CAPITAL:,.0f}"
)

st.sidebar.caption("Research only • No live order execution")

# -------------------------------------------------
# OVERVIEW
# -------------------------------------------------

if page == "Overview":

    st.title("⚡ VoltEdge Terminal")
    st.caption("Your intelligent market research workspace")

    st.info(
        "Market data is sourced from Yahoo Finance. "
        "Quotes may be delayed and are not guaranteed to be real-time."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Starting Capital", f"₹{INITIAL_CAPITAL:,.0f}")
    col2.metric("Maximum Exposure", f"{MAX_PORTFOLIO_EXPOSURE:.0f}%")
    col3.metric("Market", "NSE")

    st.divider()

    st.subheader("Welcome to VoltEdge")

    st.write(
        "Use the navigation panel to scan stocks, "
        "analyse technical indicators and evaluate "
        "historical trading strategies."
    )

    st.warning(
        "Backtested results are hypothetical and do not "
        "guarantee future performance."
    )

# -------------------------------------------------
# MARKET SCANNER
# -------------------------------------------------

elif page == "Market Scanner":

    st.title("Market Scanner")
    st.write("Scan the configured stock universe using VoltEdge rules.")

    scan_count = st.selectbox(
        "Number of stocks to scan",
        [5, 10, 20, len(NIFTY_50)],
        index=0
    )

    if st.button("⚡ Run Market Scan"):

        with st.spinner("Scanning stocks..."):

            try:
                results = scan_market(NIFTY_50[:scan_count])

                if results:
                    results_df = pd.DataFrame(results)

                    st.success(
                        f"Scan completed: {len(results_df)} stocks analysed."
                    )

                    st.dataframe(
                        results_df,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.warning("No results returned.")

            except Exception as error:
                st.error(f"Scanner error: {error}")

# -------------------------------------------------
# STOCK ANALYSIS
# -------------------------------------------------

elif page == "Stock Analysis":

    st.title("Stock Analysis")

    symbol = st.selectbox(
        "Select NSE stock",
        NIFTY_50,
        index=NIFTY_50.index("RELIANCE")
    )

    if st.button("Analyse Stock"):

        with st.spinner(f"Analysing {symbol}..."):

            try:
                data = download_history(symbol, period="1y")
                analysed = add_indicators(data).dropna()

                latest = analysed.iloc[-1]

                st.subheader(symbol)

                col1, col2, col3 = st.columns(3)

                col1.metric("Latest Close", f"₹{latest['Close']:.2f}")
                col2.metric("RSI (14)", f"{latest['RSI_14']:.2f}")
                col3.metric("ATR (14)", f"₹{latest['ATR_14']:.2f}")

                st.subheader("Price and Moving Averages")

                chart_data = analysed[
                    ["Close", "SMA_20", "SMA_50"]
                ]

                st.line_chart(chart_data)

                st.subheader("Recent Market Data")

                st.dataframe(
                    analysed.tail(10),
                    use_container_width=True
                )

            except Exception as error:
                st.error(f"Analysis error: {error}")

# -------------------------------------------------
# BACKTESTING
# -------------------------------------------------

elif page == "Backtesting":

    st.title("Strategy Backtesting")

    symbol = st.selectbox(
        "Select stock for backtesting",
        NIFTY_50,
        index=NIFTY_50.index("RELIANCE"),
        key="backtest_symbol"
    )

    capital = st.number_input(
        "Initial capital (₹)",
        min_value=1000,
        value=INITIAL_CAPITAL,
        step=1000
    )

    if st.button("Run Backtest"):

        with st.spinner("Running historical simulation..."):

            try:
                data = download_history(
                    symbol,
                    period="2y",
                    interval="1d"
                )

                trades, summary = run_backtest(
                    data,
                    initial_capital=capital
                )

                st.subheader("Performance Summary")

                metrics = st.columns(4)

                metrics[0].metric(
                    "Final Capital",
                    f"₹{summary['Final_Capital']:,.2f}"
                )

                metrics[1].metric(
                    "Net P&L",
                    f"₹{summary['Net_PnL']:,.2f}"
                )

                metrics[2].metric(
                    "Win Rate",
                    f"{summary['Win_Rate']:.2f}%"
                )

                metrics[3].metric(
                    "Profit Factor",
                    (
                        f"{summary['Profit_Factor']:.2f}"
                        if summary.get("Profit_Factor") is not None
                        else "N/A"
                    )
                )

                st.json(summary)

                st.subheader("Trade History")

                if not trades.empty:
                    st.dataframe(
                        trades,
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.warning("No trades generated for this period.")

                st.warning(
                    "This is a historical simulation, not a live "
                    "trading recommendation."
                )

            except Exception as error:
                st.error(f"Backtest error: {error}")
