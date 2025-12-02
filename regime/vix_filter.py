# regime/vix_filter.py
import yfinance as yf

def get_vix_regime():
    try:
        data = yf.download("^VIX", period="6mo", progress=False, auto_adjust=False, threads=False)
        current_vix = data["Close"].iloc[-1].item()  # <-- fixed deprecation
        if current_vix < 18:
            return "LOW_VOL"
        elif current_vix > 30:
            return "HIGH_VOL"
        else:
            return "NEUTRAL"
    except:
        return "NEUTRAL"