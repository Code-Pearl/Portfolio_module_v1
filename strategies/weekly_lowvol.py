# strategies/weekly_lowvol.py
import pandas as pd
import numpy as np

def run(opens, closes, n_select=3, max_rsi=50):
    def rsi(s): 
        delta = s.diff()
        up, down = delta.clip(lower=0), -delta.clip(upper=0)
        roll_up = up.rolling(3).mean()
        roll_down = down.rolling(3).mean()
        rs = roll_up / roll_down.replace(0, np.nan)
        return 100 - 100/(1+rs)

    rsi3 = closes.apply(rsi)
    mom200 = closes.apply(lambda s: s / s.shift(200) - 1)

    cash = 100000.0
    positions = {}
    nav = pd.Series(index=closes.index)
    trades = []

    for date in closes.index:
        # NAV
        val = cash
        for t, shares in positions.items():
            p = closes.at[date, t]
            if pd.notna(p): val += shares * p
        nav.at[date] = val

        if date.weekday() != 0: continue  # Monday only

        valid = [c for c in closes.columns if c != "SPY"]
        mom = mom200.loc[date, valid].dropna()
        r = rsi3.loc[date, valid].dropna()

        candidates = mom.nlargest(20).index
        lookback = date - pd.Timedelta(days=140)
        if lookback not in closes.index: continue

        vol = closes.loc[lookback:date, candidates].pct_change().std() * np.sqrt(252)
        selected = []
        for t in vol.sort_values().index:
            if r.get(t, 100) < max_rsi:
                selected.append(t)
            if len(selected) >= n_select: break

        target_per_stock = val / n_select

        # Exit
        for t in list(positions):
            if t not in selected:
                price = opens.at[date, t]
                if pd.notna(price):
                    cash += positions[t] * price
                    trades.append((date, "SELL", t))
                del positions[t]

        # Enter
        for t in selected:
            price = opens.at[date, t]
            if pd.isna(price): continue
            target_shares = int(target_per_stock // price)
            cur = positions.get(t, 0)
            if target_shares > cur:
                delta = target_shares - cur
                cash -= delta * price
                positions[t] = target_shares
                trades.append((date, "BUY", t))

    return nav.ffill(), trades