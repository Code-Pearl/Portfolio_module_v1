# strategies/tlt_tom.py
import pandas as pd

def run(opens, closes):
    close = closes["TLT"] if "TLT" in closes.columns else closes.iloc[:,0]

    short_entries = (~close.index.to_period("M").duplicated())
    short_exits = short_entries.shift(5, freq="B").fillna(False)

    long_entries = short_entries.shift(-7, freq="B").fillna(False)
    long_exits = short_entries.shift(-1, freq="B").fillna(False)

    cash = 100000.0
    position = 0  # +1 long, -1 short, 0 cash
    nav = pd.Series(index=close.index)
    trades = []

    for date in close.index:
        price = opens.at[date, "TLT"] if "TLT" in opens.columns else close.at[date]

        # Exit first
        if position == -1 and date in short_exits.index and short_exits.at[date]:
            cash += (-position) * price
            trades.append((date, "COVER_SHORT", "TLT"))
            position = 0
        if position == 1 and date in long_exits.index and long_exits.at[date]:
            cash += position * price
            trades.append((date, "SELL_LONG", "TLT"))
            position = 0

        # Entry
        if position == 0:
            if date in short_entries.index and short_entries.at[date]:
                cash -= price * 100  # 100 shares short
                position = -1
                trades.append((date, "SHORT", "TLT"))
            elif date in long_entries.index and long_entries.at[date]:
                cash -= price * 100
                position = 1
                trades.append((date, "BUY_LONG", "TLT"))

        nav.at[date] = cash + (position * price * 100 if pd.notna(price) else 0)

    return nav.ffill().fillna(100000), trades