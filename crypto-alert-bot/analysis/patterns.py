import pandas as pd
import numpy as np
import math
from typing import Dict, Any
from ta.momentum import RSIIndicator
from ta.trend import EMAIndicator, MACD
from ta.volume import OnBalanceVolumeIndicator

def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    df columns: open, high, low, close, volume
    """
    out = df.copy()
    out["ema9"] = EMAIndicator(out["close"], window=9).ema_indicator()
    out["ema20"] = EMAIndicator(out["close"], window=20).ema_indicator()
    macd = MACD(out["close"])
    out["macd"] = macd.macd()
    out["macd_signal"] = macd.macd_signal()
    out["rsi"] = RSIIndicator(out["close"], window=14).rsi()
    obv = OnBalanceVolumeIndicator(out["close"], out["volume"])
    out["obv"] = obv.on_balance_volume()
    return out

def detect_signal(df15: pd.DataFrame, df1h: pd.DataFrame) -> Dict[str, Any]:
    """
    Multi-timeframe logic:
    - 15m: ema9 cross ema20 + MACD cross
    - 1h: trend filter (price above/below ema20) + RSI regime
    Returns dict with direction, confidence, reason or empty if none.
    """
    if len(df15) < 50 or len(df1h) < 50:
        return {}

    d15 = compute_indicators(df15).iloc[-3:]  # last few for cross robustness
    d1h = compute_indicators(df1h).iloc[-1]

    last = d15.iloc[-1]
    prev = d15.iloc[-2]

    long_cross = prev["ema9"] <= prev["ema20"] and last["ema9"] > last["ema20"] and last["macd"] > last["macd_signal"]
    short_cross = prev["ema9"] >= prev["ema20"] and last["ema9"] < last["ema20"] and last["macd"] < last["macd_signal"]

    direction = None
    if long_cross and d1h["close"] > d1h["ema20"] and d1h["rsi"] > 50:
        direction = "LONG"
    if short_cross and d1h["close"] < d1h["ema20"] and d1h["rsi"] < 50:
        direction = "SHORT"

    if not direction:
        return {}

    # Confidence heuristic
    ema_distance = abs((last["ema9"] - last["ema20"]) / last["ema20"])
    rsi_edge = abs(d1h["rsi"] - 50) / 50.0
    macd_slope = abs(last["macd"] - prev["macd"])
    confidence = float(min(0.95, 0.4 + 2.0*ema_distance + 0.3*rsi_edge + 0.2*macd_slope))

    reason = f"{direction} | 15m EMA9/20 + MACD cross; 1h trend confirm (ema20 + RSI)."
    return {"direction": direction, "confidence": confidence, "reason": reason}
