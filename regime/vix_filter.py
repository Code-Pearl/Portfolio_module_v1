# regime/vix_filter.py
import yfinance as yf

def get_vix_regime():
    vix = yf.download("^VIX", period="1y")["Close"]
    current = vix.iloc[-1]
    if current < 18:
        return "LOW_VOL"      # Green light for long momentum
    elif current > 30:
        return "HIGH_VOL"     # Only mean reversion or cash
    else:
        return "NORMAL"