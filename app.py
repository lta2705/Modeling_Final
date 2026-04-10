"""
app.py — Streamlit Dashboard for LOB Simulation & Strategy Recommendation
==========================================================================
This file provides the interactive front-end for the simulation system.
Users can:
  1. Fetch real stock data via yfinance.
  2. Configure Monte Carlo parameters.
  3. Run the simulation and view results with plots, risk metrics,
     and an automated trading signal.

Requires: streamlit, numpy, matplotlib, yfinance, core_engine
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# Import our mathematical backend
from core_engine import run_monte_carlo

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="LOB Simulation & Strategy Engine",
    page_icon="📈",
    layout="wide",
)

st.title("📈 Limit Order Book Simulation & Strategy Engine")
st.markdown(
    "A university final project synthesizing **ODEs**, "
    "**Probability Distributions**, **Queueing Theory**, and "
    "**Monte Carlo Methods** to simulate market dynamics and generate "
    "trading signals."
)

# =============================================================================
# SIDEBAR — Inputs & Controls
# =============================================================================
st.sidebar.header("⚙️ Configuration")

# --- Stock Ticker ---
ticker_symbol = st.sidebar.text_input(
    "Stock Ticker Symbol",
    value="FPT.VN",
    help="Enter a valid Yahoo Finance ticker (e.g., AAPL, FPT.VN, MSFT)."
)

# --- Fetch Price Button ---
if st.sidebar.button("🔄 Fetch Last Close Price"):
    with st.sidebar:
        with st.spinner(f"Fetching data for **{ticker_symbol}**..."):
            try:
                import yfinance as yf

                ticker = yf.Ticker(ticker_symbol)
                hist = ticker.history(period="5d")

                if hist.empty:
                    st.error(
                        f"❌ No data returned for **{ticker_symbol}**. "
                        "Please check the ticker symbol and try again."
                    )
                else:
                    last_close = float(hist["Close"].iloc[-1])
                    st.session_state["start_price"] = last_close
                    st.session_state["ticker"] = ticker_symbol
                    st.success(
                        f"✅ **{ticker_symbol}** — Last Close: "
                        f"**{last_close:,.2f}**"
                    )
            except Exception as e:
                st.error(
                    f"❌ Failed to fetch data for **{ticker_symbol}**: {e}"
                )

# Display current price in session (if any)
if "start_price" in st.session_state:
    st.sidebar.info(
        f"📌 Using **{st.session_state.get('ticker', 'N/A')}** — "
        f"Start Price: **{st.session_state['start_price']:,.2f}**"
    )

st.sidebar.markdown("---")
st.sidebar.subheader("🎲 Monte Carlo Parameters")

# --- Monte Carlo Sliders ---
num_paths = st.sidebar.slider(
    "Number of Simulation Paths",
    min_value=10,
    max_value=500,
    value=100,
    step=10,
    help="More paths → more accurate risk estimates, but slower."
)

num_days = st.sidebar.slider(
    "Simulation Horizon (Days)",
    min_value=10,
    max_value=60,
    value=30,
    step=5,
    help="Number of trading days to simulate into the future."
)

st.sidebar.markdown("---")

# --- Run Simulation Button ---
run_clicked = st.sidebar.button("🚀 Run Simulation", type="primary")

# =============================================================================
# MAIN AREA — Simulation Results
# =============================================================================
if run_clicked:
    # Validate that we have a starting price
    if "start_price" not in st.session_state:
        st.error(
            "⚠️ Please fetch a stock price first using the sidebar button."
        )
        st.stop()

    start_price = st.session_state["start_price"]
    ticker = st.session_state.get("ticker", "N/A")

    # -----------------------------------------------------------------
    # Run the Monte Carlo simulation (core_engine.py)
    # (Monte Carlo Method — Ch 5)
    # -----------------------------------------------------------------
    with st.spinner(
        f"Running Monte Carlo simulation — {num_paths} paths × {num_days} days..."
    ):
        price_paths = run_monte_carlo(
            start_price=start_price,
            days=num_days,
            paths=num_paths
        )

    st.success("✅ Simulation complete!")

    # -----------------------------------------------------------------
    # Plotting — Matplotlib
    # -----------------------------------------------------------------
    st.subheader("📊 Monte Carlo Price Paths")

    fig, ax = plt.subplots(figsize=(12, 6))

    # Plot all individual Monte Carlo paths (semi-transparent blue)
    days_axis = np.arange(price_paths.shape[1])
    for i in range(price_paths.shape[0]):
        ax.plot(days_axis, price_paths[i, :], color="blue", alpha=0.1, linewidth=0.8)

    # Compute and plot the Mean Path (bold red line)
    mean_path = price_paths.mean(axis=0)
    ax.plot(days_axis, mean_path, color="red", linewidth=2.5, label="Mean Path")

    # Mark the starting price
    ax.axhline(y=start_price, color="green", linestyle="--", linewidth=1,
               label=f"Start Price ({start_price:,.2f})")

    ax.set_xlabel("Day", fontsize=12)
    ax.set_ylabel("Simulated Price", fontsize=12)
    ax.set_title(
        f"Monte Carlo Simulation — {ticker} | {num_paths} Paths × {num_days} Days",
        fontsize=14, fontweight="bold"
    )
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)

    st.pyplot(fig)

    # -----------------------------------------------------------------
    # Risk Analysis — Value at Risk (VaR)
    # (Monte Carlo Method — Ch 5)
    # -----------------------------------------------------------------
    st.subheader("📉 Risk Analysis — Value at Risk (VaR)")

    final_prices = price_paths[:, -1]             # All prices on the last day
    expected_price = float(np.mean(final_prices))  # Mean expected price
    var_95 = float(np.percentile(final_prices, 5)) # 5th percentile = 95% VaR

    # Display key metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        price_change = expected_price - start_price
        st.metric(
            label="📈 Expected Price (Mean)",
            value=f"{expected_price:,.2f}",
            delta=f"{price_change:+,.2f} ({price_change / start_price * 100:+.2f}%)"
        )

    with col2:
        var_change = var_95 - start_price
        st.metric(
            label="🛡️ 95% VaR (Worst-Case)",
            value=f"{var_95:,.2f}",
            delta=f"{var_change:+,.2f} ({var_change / start_price * 100:+.2f}%)"
        )

    with col3:
        st.metric(
            label="📊 Start Price",
            value=f"{start_price:,.2f}",
            delta="Baseline"
        )

    # -----------------------------------------------------------------
    # Strategy Engine — Trading Signal
    # -----------------------------------------------------------------
    st.subheader("🤖 Strategy Recommendation")

    # Decision Logic:
    # BUY  if mean price > start_price  AND  VaR > 90% of start_price
    # HOLD otherwise (significant downside risk)
    is_uptrend = expected_price > start_price
    is_low_risk = var_95 > start_price * 0.90

    if is_uptrend and is_low_risk:
        st.success(
            "### ✅ BUY SIGNAL: Low Risk, Upward ODE Trend\n"
            f"- **Expected Price** ({expected_price:,.2f}) > "
            f"**Start Price** ({start_price:,.2f}) → Uptrend ✓\n"
            f"- **95% VaR** ({var_95:,.2f}) > "
            f"**90% of Start** ({start_price * 0.90:,.2f}) → Low downside risk ✓\n\n"
            "_The ODE-driven price dynamics and Monte Carlo risk assessment both "
            "support a bullish outlook._"
        )
    else:
        reasons = []
        if not is_uptrend:
            reasons.append(
                f"- **Expected Price** ({expected_price:,.2f}) ≤ "
                f"**Start Price** ({start_price:,.2f}) → No uptrend ✗"
            )
        if not is_low_risk:
            reasons.append(
                f"- **95% VaR** ({var_95:,.2f}) ≤ "
                f"**90% of Start** ({start_price * 0.90:,.2f}) → High downside risk ✗"
            )

        st.warning(
            "### ⚠️ HOLD / STAY OUT: High Downside Risk\n"
            + "\n".join(reasons)
            + "\n\n_Insufficient confidence for a buy recommendation. "
            "Consider waiting for more favorable conditions._"
        )

    # -----------------------------------------------------------------
    # Distribution of Final Prices (bonus visualization)
    # -----------------------------------------------------------------
    st.subheader("📊 Distribution of Final-Day Prices")

    fig2, ax2 = plt.subplots(figsize=(10, 4))
    ax2.hist(final_prices, bins=40, color="steelblue", edgecolor="white", alpha=0.85)
    ax2.axvline(x=start_price, color="green", linestyle="--", linewidth=1.5,
                label=f"Start Price ({start_price:,.2f})")
    ax2.axvline(x=expected_price, color="red", linestyle="-", linewidth=1.5,
                label=f"Mean ({expected_price:,.2f})")
    ax2.axvline(x=var_95, color="orange", linestyle="-", linewidth=1.5,
                label=f"95% VaR ({var_95:,.2f})")
    ax2.set_xlabel("Price", fontsize=12)
    ax2.set_ylabel("Frequency", fontsize=12)
    ax2.set_title("Histogram of Simulated Final-Day Prices", fontsize=13, fontweight="bold")
    ax2.legend(fontsize=10)
    ax2.grid(True, alpha=0.3)

    st.pyplot(fig2)

else:
    # Default view when simulation hasn't been run yet
    st.info(
        "👈 **Get started:** Use the sidebar to fetch a stock price and "
        "configure the simulation parameters, then click **Run Simulation**."
    )

    # Show a brief explanation of the theories used
    with st.expander("📚 Mathematical Theories Used", expanded=True):
        st.markdown("""
        | # | Theory | Application in This System |
        |---|--------|---------------------------|
        | 1 | **System Dynamics & ODEs** | Price evolution: dP/dt = α × imbalance (solved with RK45) |
        | 2 | **Random Values & Distributions** | Order arrival (Exponential) and volume (Normal) generation |
        | 3 | **Queueing Theory (FIFO)** | Order Book with bid/ask queues — FIFO arrival & service |
        | 4 | **Monte Carlo Method** | Running many simulated paths to estimate risk (VaR) |
        """)
