"""Central configuration for Market13."""
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


class Config:
    HOST = os.getenv("HOST", "127.0.0.1")
    PORT = int(os.getenv("PORT", "8000"))

    # Optional LLM. If absent, an offline data-driven writer is used.
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
    ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

    # ---- Live market universe (Yahoo Finance symbols) ----
    INDICES = {
        "NIFTY 50": "^NSEI",
        "SENSEX": "^BSESN",
        "BANK NIFTY": "^NSEBANK",
        "NIFTY IT": "^CNXIT",
        "NIFTY MIDCAP 50": "^NSEMDCP50",
    }

    VIX = "^INDIAVIX"

    # Indices that get an intraday chart.
    CHART = {
        "NIFTY 50": "^NSEI",
        "BANK NIFTY": "^NSEBANK",
        "SENSEX": "^BSESN",
    }

    # Default watchlist seed (user can edit live in the UI).
    WATCHLIST_DEFAULT = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "TATAMOTORS"]

    MACRO = {
        "USD/INR": "INR=X",
        "Brent ($/bbl)": "BZ=F",
        "Gold ($/oz)": "GC=F",
        "Dow Jones": "^DJI",
        "Nasdaq": "^IXIC",
    }

    # Sector performance is computed from representative constituents (robust).
    SECTORS = {
        "IT": ["TCS.NS", "INFY.NS", "WIPRO.NS", "HCLTECH.NS", "TECHM.NS"],
        "Bank": ["HDFCBANK.NS", "ICICIBANK.NS", "SBIN.NS", "AXISBANK.NS", "KOTAKBANK.NS"],
        "Auto": ["MARUTI.NS", "M&M.NS", "TATAMOTORS.NS", "BAJAJ-AUTO.NS", "EICHERMOT.NS"],
        "Pharma": ["SUNPHARMA.NS", "DRREDDY.NS", "CIPLA.NS", "DIVISLAB.NS", "APOLLOHOSP.NS"],
        "FMCG": ["HINDUNILVR.NS", "ITC.NS", "NESTLEIND.NS", "BRITANNIA.NS", "TATACONSUM.NS"],
        "Metal": ["TATASTEEL.NS", "JSWSTEEL.NS", "HINDALCO.NS", "COALINDIA.NS", "JINDALSTEL.NS"],
        "Energy": ["RELIANCE.NS", "ONGC.NS", "NTPC.NS", "POWERGRID.NS", "BPCL.NS"],
        "Realty": ["DLF.NS", "GODREJPROP.NS", "OBEROIRLTY.NS", "PRESTIGE.NS", "PHOENIXLTD.NS"],
    }

    # Universe for movers + breadth (Nifty 50 constituents).
    NIFTY50 = [t + ".NS" for t in [
        "RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "INFY", "HINDUNILVR", "ITC", "SBIN",
        "BHARTIARTL", "BAJFINANCE", "KOTAKBANK", "LT", "AXISBANK", "ASIANPAINT", "MARUTI",
        "SUNPHARMA", "TITAN", "ULTRACEMCO", "WIPRO", "NESTLEIND", "ONGC", "NTPC", "POWERGRID",
        "TATAMOTORS", "HCLTECH", "TECHM", "ADANIENT", "ADANIPORTS", "JSWSTEEL", "TATASTEEL",
        "HINDALCO", "COALINDIA", "DRREDDY", "CIPLA", "DIVISLAB", "APOLLOHOSP", "BAJAJ-AUTO",
        "EICHERMOT", "HEROMOTOCO", "BRITANNIA", "TATACONSUM", "GRASIM", "BPCL", "INDUSINDBK",
        "SBILIFE", "HDFCLIFE", "BAJAJFINSV", "LTIM", "SHRIRAMFIN", "M&M",
    ]]

    NEWS_FEEDS = [
        ("Economic Times", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms"),
        ("Moneycontrol", "https://www.moneycontrol.com/rss/marketreports.xml"),
        ("LiveMint", "https://www.livemint.com/rss/markets"),
        ("Business Standard", "https://www.business-standard.com/rss/markets-106.rss"),
    ]


config = Config()
