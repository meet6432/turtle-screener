import yfinance as yf
import pandas as pd
import numpy as np
from ta.momentum import RSIIndicator
from ta.trend import EMAIndicator

# === SETTINGS ===
STOP_PCT = 0.04  # 4% stop loss
TARGETS = [0.10, 0.15, 0.20]
DAYS = [20, 40, 55]

# NSE F&O stocks (you can add more)
STOCKS = [
    "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "SBIN.NS", "LT.NS", "TITAN.NS", "ITC.NS"
]

# === STRATEGY FUNCTION ===
def analyze(symbol):
    try:
        df = yf.download(symbol, period="6mo", interval="1d", progress=False)
        if df.empty:
            return None

        # Indicators
        df["RSI"] = RSIIndicator(df["Close"], 14).rsi()
        df["EMA50"] = EMAIndicator(df["Close"], 50).ema_indicator()
        df["VolAvg20"] = df["Volume"].rolling(20).mean()

        latest = df.iloc[-1]
        results = []

        for d in DAYS:
            high_d = df["High"].rolling(d).max().iloc[-2]
            if (
                latest["Close"] > high_d
                and latest["Close"] > latest["Open"]
                and 55 <= latest["RSI"] <= 70
                and latest["Close"] > latest["EMA50"]
                and latest["Volume"] > 1.3 * latest["VolAvg20"]
                and 100 < latest["Close"] < 5000
            ):
                stop = latest["Close"] * (1 - STOP_PCT)
                t1, t2, t3 = [latest["Close"] * (1 + x) for x in TARGETS]
                results.append({
                    "Symbol": symbol,
                    "Breakout": f"{d}-day",
                    "Entry": round(latest["Close"], 2),
                    "StopLoss": round(stop, 2),
                    "T1": round(t1, 2),
                    "T2": round(t2, 2),
                    "T3": round(t3, 2),
                    "RSI": round(latest["RSI"], 2),
                    "EMA50": round(latest["EMA50"], 2),
                    "Volume": int(latest["Volume"]),
                    "Valid": "✅ VALID TRADE"
                })
        return results or None
    except Exception as e:
        print(f"Error for {symbol}: {e}")
        return None

# === RUN SCAN ===
all_results = []
for s in STOCKS:
    r = analyze(s)
    if r:
        all_results.extend(r)

df_out = pd.DataFrame(all_results)
print(df_out if not df_out.empty else "No valid trades today 🚫")

if not df_out.empty:
    df_out.to_csv("turtle_breakouts.csv", index=False)
    print("\n✅ Results saved to turtle_breakouts.csv")
