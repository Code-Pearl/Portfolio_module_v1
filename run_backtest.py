# run_backtest.py
from data_manager import get_data
from strategies.weekly_rotation import run_weekly_lowvol
from regime.vix_filter import get_vix_regime
import matplotlib.pyplot as plt

# Your universe
UNIVERSE = ["AAPL","MSFT","NVDA","GOOGL","AMZN","META","TSLA","BRK.B","JNJ","V","JPM","PG","HD"] + ["SPY"]

print("Starting modular backtest system...")

# 1. Get data (cached)
opens, closes = get_data(UNIVERSE, start="2018-01-01")

# 2. Check market regime
regime = get_vix_regime()
print(f"Current VIX regime: {regime}")

if regime == "HIGH_VOL":
    print("High volatility → skipping momentum strategy")
    exit()

# 3. Run strategy
print("Running Low-Vol Weekly Rotation (3 assets)...")
nav, trades = run_weekly_lowvol(opens, closes, n_select=3)

# 4. Plot
spy = closes["SPY"] / closes["SPY"].iloc[0]
strategy_norm = nav / nav.iloc[nav.first_valid_index()]

plt.figure(figsize=(12,7))
plt.plot(strategy_norm.index, strategy_norm, label="3 Least Volatile Momentum", linewidth=2)
plt.plot(spy.index, spy, label="SPY Buy & Hold", alpha=0.7)
plt.title("Modular Strategy: Weekly Low-Vol Momentum")
plt.legend()
plt.grid(alpha=0.3)
plt.show()

print(f"Final value: ${nav.iloc[-1]:,.0f}")
print(f"Total trades: {len(trades)}")