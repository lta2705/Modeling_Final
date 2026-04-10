"""
core_engine.py — Limit Order Book (LOB) Simulation & Strategy Recommendation System
====================================================================================
This module contains the pure mathematical logic for simulating a Limit Order Book.
It synthesizes four core theories:
  1. System Dynamics & ODEs          — Price evolution via dP/dt = α * imbalance
  2. Random Values & Distributions   — Order generation (Exponential + Normal)
  3. Queueing Theory (FIFO)          — Order Book management with deques
  4. Monte Carlo Method              — Risk evaluation (VaR) over many paths

No Streamlit dependencies — this file is purely computational.
"""

import numpy as np
from collections import deque
from scipy.integrate import solve_ivp


# =============================================================================
# 1. ORDER BOOK — Queueing Theory (FIFO)
# =============================================================================
class OrderBook:
    """
    Simulates a Limit Order Book using Queueing Theory.

    The order book is modelled as two FIFO queues (deques):
      - bid_queue: buy orders waiting to be matched (served)
      - ask_queue: sell orders waiting to be matched (served)

    Orders arrive at one end (right) and are served/matched from the other (left),
    exactly like a First-In-First-Out (FIFO) queue — Ch 6: Queueing Theory.
    """

    def __init__(self):
        # FIFO queues — new orders enqueue on the right, matching dequeues from the left
        self.bid_queue: deque = deque()   # Buy-side orders (volumes)
        self.ask_queue: deque = deque()   # Sell-side orders (volumes)

    def add_order(self, side: str, volume: float) -> None:
        """
        Add an order to the appropriate queue.
        (Queueing Theory — Arrival Process)

        Parameters
        ----------
        side : str
            'bid' for buy orders, 'ask' for sell orders.
        volume : float
            The volume (size) of the order. Must be positive.
        """
        if volume <= 0:
            return  # Edge case: ignore non-positive volumes

        if side == "bid":
            self.bid_queue.append(volume)
        elif side == "ask":
            self.ask_queue.append(volume)

    def get_imbalance(self) -> float:
        """
        Calculate the Order Book Imbalance.
        (System Dynamics — this value drives the ODE for price evolution)

        Imbalance = (Σ bids − Σ asks) / (Σ bids + Σ asks)

        Returns a value in [-1, 1]:
          +1 → all buy pressure  (price should go up)
          -1 → all sell pressure (price should go down)
           0 → perfectly balanced

        Returns 0.0 if the book is empty to avoid division by zero.
        """
        total_bids = sum(self.bid_queue)
        total_asks = sum(self.ask_queue)
        total = total_bids + total_asks

        # Edge case: avoid division by zero when the book is empty
        if total == 0:
            return 0.0

        return (total_bids - total_asks) / total

    def match_orders(self) -> None:
        """
        Simulate order matching (Service Process in Queueing Theory).

        The service mechanism removes one order from the front (left) of each
        queue, representing a trade execution. This is the "service rate"
        in queueing terminology — Ch 6: Queueing Theory.
        """
        if self.bid_queue:
            self.bid_queue.popleft()
        if self.ask_queue:
            self.ask_queue.popleft()


# =============================================================================
# 2. MARKET STEP — Random Values & ODEs
# =============================================================================
def simulate_market_step(current_price: float, order_book: OrderBook,
                         alpha: float = 5.0) -> float:
    """
    Simulate a single time step of the market.
    Combines:
      - Random Values & Probability Distributions (Ch 4) — order generation
      - Ordinary Differential Equations (Ch 3)            — price dynamics
      - Queueing Theory (Ch 6)                            — order matching

    Parameters
    ----------
    current_price : float
        The current asset price at the start of this step.
    order_book : OrderBook
        The current state of the limit order book.
    alpha : float, optional
        Scaling factor for the ODE price dynamics (default 5.0).

    Returns
    -------
    float
        The new price after this time step.
    """

    # -------------------------------------------------------------------------
    # Step A: Generate random incoming orders
    # (Random Values & Probability Distributions — Ch 4)
    # -------------------------------------------------------------------------
    # Arrival rate follows an Exponential distribution (Poisson process).
    # The number of arriving buy/sell orders per step is drawn from Exponential.
    # We use int(round(...)) to get a discrete count, with a minimum of 0.
    num_buy_orders = int(round(np.random.exponential(scale=3.0)))
    num_sell_orders = int(round(np.random.exponential(scale=3.0)))

    # Volume of each order follows a Normal distribution (µ=100, σ=30),
    # clipped to a minimum of 10 to avoid zero/negative volumes.
    for _ in range(num_buy_orders):
        volume = max(10.0, np.random.normal(loc=100.0, scale=30.0))
        order_book.add_order("bid", volume)

    for _ in range(num_sell_orders):
        volume = max(10.0, np.random.normal(loc=100.0, scale=30.0))
        order_book.add_order("ask", volume)

    # -------------------------------------------------------------------------
    # Step B: Compute order-book imbalance (drives the ODE)
    # -------------------------------------------------------------------------
    imbalance = order_book.get_imbalance()

    # -------------------------------------------------------------------------
    # Step C: Solve the price ODE using SciPy's solve_ivp
    # (System Dynamics & ODEs — Ch 3)
    #
    # The price P(t) evolves according to:
    #     dP/dt = α × imbalance
    #
    # A positive imbalance (more bids) pushes price up;
    # a negative imbalance (more asks) pushes price down.
    # We solve from t=0 to t=1 (one discrete time step) using RK45.
    # -------------------------------------------------------------------------
    def price_ode(t, P):
        """ODE: dP/dt = α * imbalance (constant over this micro-step)."""
        return alpha * imbalance

    solution = solve_ivp(
        fun=price_ode,
        t_span=(0, 1),          # Solve over one time step
        y0=[current_price],     # Initial condition P(0) = current_price
        method='RK45',          # 4th-order Runge-Kutta method
        dense_output=True
    )

    # Extract the final price P(1) from the solution
    new_price = solution.y[0, -1]

    # -------------------------------------------------------------------------
    # Step D: Order matching (Service rate in Queueing Theory — Ch 6)
    # Pop 1 order from the front of each queue (FIFO service).
    # -------------------------------------------------------------------------
    order_book.match_orders()

    return new_price


# =============================================================================
# 3. MONTE CARLO SIMULATION — Ch 5
# =============================================================================
def run_monte_carlo(start_price: float, days: int, paths: int,
                    alpha: float = 5.0) -> np.ndarray:
    """
    Run a full Monte Carlo simulation of price paths.
    (Monte Carlo Method — Ch 5)

    For each simulated path:
      1. Initialize a fresh OrderBook.
      2. Loop over `days` steps, calling simulate_market_step each day.
      3. Record the price at each step.

    Parameters
    ----------
    start_price : float
        The initial asset price (e.g., last close from yfinance).
    days : int
        Number of trading days to simulate per path.
    paths : int
        Number of Monte Carlo paths (scenarios) to generate.
    alpha : float, optional
        ODE scaling factor (default 5.0).

    Returns
    -------
    np.ndarray
        Array of shape (paths, days + 1) containing all simulated price paths.
        Column 0 is the start_price for every path.
    """
    # Pre-allocate the results array: rows = paths, columns = days + 1
    all_paths = np.zeros((paths, days + 1))

    for i in range(paths):
        # Each Monte Carlo path starts with a fresh, empty order book
        # (Queueing Theory — independent simulation runs)
        ob = OrderBook()
        price = start_price
        all_paths[i, 0] = price  # Day 0 = starting price

        for d in range(1, days + 1):
            # Advance one market step (combines Random, ODE, Queueing)
            price = simulate_market_step(price, ob, alpha=alpha)
            all_paths[i, d] = price

    return all_paths
