# strategies/lowvol_rotation.py
# YOUR ORIGINAL STRATEGY — 100% PRESERVED LOGIC
# Only fixed: pandas deprecations + ambiguous truth errors

import pandas as pd
import numpy as np
import yfinance as yf

def run(opens, closes):
    prices = closes.copy()

    VOL_WINDOW    = 90
    MA_WINDOW     = 150
    MAX_POSITIONS = 5
    VIX_THRESHOLD = 25

    # === FIXED: avoid pct_change warning ===
    daily_returns = prices.pct_change(fill_method=None)
    annual_vol    = daily_returns.rolling(VOL_WINDOW).std() * np.sqrt(252)
    trend_ma      = prices.rolling(MA_WINDOW).mean()

    # === CLEAN VIX DOWNLOAD ===
    vix = yf.download(
        "^VIX",
        start=prices.index[0].strftime("%Y-%m-%d"),
        end=prices.index[-1].strftime("%Y-%m-%d"),
        progress=False,
        auto_adjust=False,
        threads=False
    )["Close"]
    vix = vix.reindex(prices.index).ffill()

    # === YOUR EXACT SELECTION FUNCTION ===
    def pick_low_volatility_assets(vol_row, price_row, ma_row, n=MAX_POSITIONS):
        in_uptrend = price_row > ma_row
        ranked_vol = vol_row.where(in_uptrend).rank(method="first")
        winners = ranked_vol.nsmallest(n).index
        return pd.Series(price_row.index.isin(winners), index=price_row.index)

    # === BUILD SIGNALS ===
    signals = pd.DataFrame([
        pick_low_volatility_assets(
            annual_vol.loc[date],
            prices.loc[date],
            trend_ma.loc[date]
        )
        for date in prices.index
    ], index=prices.index, columns=prices.columns).astype(bool)

    # === PORTFOLIO SIMULATION — FIXED TRUTH ERROR ===
    cash = 100000.0
    positions = {t: 0 for t in prices.columns}
    nav = pd.Series(index=prices.index, dtype=float)

    for date in prices.index:
        price_row = prices.loc[date]
        sig_row   = signals.loc[date]
        vix_today = vix.loc[date] if date in vix.index else 20  # fallback

        # Current portfolio value
        port_val = cash + sum(
            positions[t] * price_row[t]
            for t in positions
            if t in price_row.index and pd.notna(price_row[t])
        )
        nav.at[date] = port_val

        # Winners today
        winners = sig_row[sig_row].index.tolist()

        # === FIXED: vix_today is float, not Series ===
        vix_block = float(vix_today) > VIX_THRESHOLD

        # EXIT non-winners
        for t in list(positions.keys()):
            if positions[t] > 0 and t not in winners:
                cash += positions[t] * price_row[t]
                positions[t] = 0

        # ENTER new winners
        if not vix_block and len(winners) > 0:
            target_per_stock = port_val / MAX_POSITIONS
            for t in winners:
                if positions[t] == 0 and pd.notna(price_row[t]) and price_row[t] > 0:
                    shares = int(target_per_stock // price_row[t])
                    if shares > 0:
                        cost = shares * price_row[t]
                        if cost <= cash:
                            cash -= cost
                            positions[t] = shares

    return nav.ffill().fillna(100000), None