# SYSTEM INSTRUCTIONS
Act as an Expert Quantitative Finance Engineer and Senior Python Developer. Your task is to write the complete, production-ready source code for a university final project in a "Modeling and Simulation" course.

# PROJECT OVERVIEW
Build a "Limit Order Book (LOB) Simulation & Strategy Recommendation System" MVP. The system must synthesize five core mathematical theories: 
1. System Dynamics & Ordinary Differential Equations (ODEs) to model price changes.
2. Random Values & Probability Distributions to generate market orders.
3. Queueing Theory (FIFO) to manage the Order Book.
4. Monte Carlo Method to evaluate risk (VaR).
The app will be served via Streamlit.

# FILE STRUCTURE
You must output the code for exactly 3 files:
1. `core_engine.py` (The mathematical backend)
2. `app.py` (The Streamlit frontend)
3. `requirements.txt` (Dependencies)

# DETAILED REQUIREMENTS

## File 1: core_engine.py
This file must contain the pure mathematical logic without any Streamlit dependencies. 
- Import `numpy`, `collections.deque`, and `scipy.integrate.solve_ivp`.
- **Class OrderBook (Queueing Theory):** Create a class using two `deque` objects for `bid_queue` and `ask_queue`. Implement `add_order(side, volume)` (appending to the right) and a method `get_imbalance()` calculated as `(sum(bids) - sum(asks)) / (sum(bids) + sum(asks))`. Avoid division by zero.
- **Function simulate_market_step (Random Values & ODEs):** - Takes `current_price` and an `OrderBook` instance.
  - Generate random incoming buy/sell orders. Use Exponential distribution for the number of orders (arrival rate) and Normal distribution for the volume of each order. Add them to the OrderBook.
  - Calculate the current `imbalance`.
  - Define an ODE: `dP/dt = alpha * imbalance` (where alpha is a scaling factor, e.g., 5.0).
  - Use SciPy's `solve_ivp` (method='RK45') to solve this ODE over a small time step (t=0 to t=1) to find the new price.
  - Simulate order matching (Service rate) by popping 1 order from the left of both the bid and ask queues.
  - Return the new price.
- **Function run_monte_carlo (Monte Carlo Method):**
  - Takes `start_price`, `days`, and `paths`.
  - Run a nested loop: for each path, initialize a fresh `OrderBook`, and loop over the number of `days` calling `simulate_market_step` to generate a price path.
  - Return a NumPy array of shape `(paths, days + 1)` containing all simulated price paths.

## File 2: app.py
This is the Streamlit dashboard.
- **Sidebar:**
  - Input field for Stock Ticker (default: 'FPT.VN').
  - Button to fetch historical data using `yfinance` to get the last close price (store in `st.session_state`).
  - Sliders for Monte Carlo parameters: Number of Paths (10-500) and Days (10-60).
  - A "Run Simulation" button.
- **Main Area (Upon running simulation):**
  - Call `run_monte_carlo` from `core_engine.py` with a loading spinner.
  - **Plotting:** Use `matplotlib` to plot all Monte Carlo paths (set alpha=0.1, color='blue') and plot the Mean Path in red with a thicker line.
  - **Risk Analysis:** Calculate the 95% Value at Risk (VaR) by taking the 5th percentile of the final day's prices across all paths.
  - **Strategy Engine:** Display metrics using `st.metric` (Expected Price, 95% VaR). Add an if/else logic block to output a trading signal: 
    - If mean price > start price AND VaR > start_price * 0.90 -> Output "BUY SIGNAL: Low Risk, Upward ODE Trend" (in success green).
    - Else -> Output "HOLD/STAY OUT: High Downside Risk" (in warning yellow).

## File 3: requirements.txt
List the required packages: streamlit, numpy, scipy, pandas, matplotlib, yfinance.

# OUTPUT FORMAT
Provide the complete code for all three files. Use clear, educational Python comments explaining which mathematical theory (e.g., "Queueing Theory (Ch 6)", "ODE (Ch 3)") is being applied at each step. Ensure the code is bug-free and handles edge cases (like yfinance fetch failures).