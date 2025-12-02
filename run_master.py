# run_master.py
import pandas as pd
import matplotlib.pyplot as plt

from data_manager import get_data
from regime.vix_filter import get_vix_regime
from strategies.lowvol_rotation import run as run_lowvol
from strategies.tlt_tom import run as run_tom

UNIVERSE = [
    'AAPL','MSFT','GOOGL','AMZN','META','NVDA','TSLA','NFLX','BRK-B','JPM',
    'JNJ','UNH','LLY','PG','WMT','COST','HD','MA','V','DIS',
    'XOM','CVX','LIN','HON','ACN','INTC','AMD','AVGO','ORCL','SPY','TLT'
]

print("Hedge-Fund Grade Regime-Switching System - FINAL")
print("="*60)

opens, closes = get_data(UNIVERSE, start="2015-01-01")

# Fixed: Use our clean regime function (no download, no warnings)
regime = get_vix_regime()
print(f"Current Market Regime -> {regime}")   # <-- Arrow replaced with "->"

nav_lowvol = None
nav_tom = None

if regime == "LOW_VOL":
    print("LOW VOL REGIME -> Running YOUR ORIGINAL Low-Volatility Rotation (5 slots)")
    nav_lowvol, _ = run_lowvol(opens, closes)

if regime in ["HIGH_VOL", "NEUTRAL"]:
    print("HIGH/NEUTRAL -> Running TLT Turn-of-Month (defensive)")
    nav_tom, _ = run_tom(opens, closes)

# Combine
combined = pd.Series(100000.0, index=closes.index)
if nav_lowvol is not None:
    combined = nav_lowvol
if nav_tom is not None:
    combined = nav_tom if nav_lowvol is None else (nav_lowvol + nav_tom) / 2

# SPY benchmark
spy_price = closes["SPY"]
first_valid = spy_price.first_valid_index()
spy = spy_price / spy_price.loc[first_valid] * 100000

# Plot
# Plot
plt.figure(figsize=(15, 8))
if nav_lowvol is not None:
    plt.plot(nav_lowvol.index, nav_lowvol, label="YOUR Low-Vol Rotation (5 slots)", linewidth=3, color="#00ff88")
if nav_tom is not None:
    plt.plot(nav_tom.index, nav_tom, label="TLT Turn-of-Month", color="#ff8800", linewidth=2)
plt.plot(combined.index, combined, label="COMBINED STRATEGY", linewidth=4, color="gold")
plt.plot(spy.index, spy, label="SPY Buy & Hold", color="gray", alpha=0.6, linewidth=2)
plt.plot(spy.index, spy, label="SPY Buy & Hold", color="gray", alpha=0.6, linewidth=2)

plt.title(f"Your Strategy + Regime Switching | Current Regime: {regime}", fontsize=16)
plt.legend(fontsize=12)
plt.grid(alpha=0.3)
plt.ylabel("Portfolio Value ($)")
plt.tight_layout()
plt.show()

print(f"\nFinal Portfolio Value: ${combined.iloc[-1]:,.0f}")
print(f"Total Return: {combined.iloc[-1]/100000 - 1:+.1%}")