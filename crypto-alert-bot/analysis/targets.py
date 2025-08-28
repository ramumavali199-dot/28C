import pandas as pd
import numpy as np
from typing import Dict, Any

def true_range(df: pd.DataFrame) -> pd.Series:
    tr1 = df["high"] - df["low"]
    tr2 = (df["high"] - df["close"].shift(1)).abs()
    tr3 = (df["low"] - df["close"].shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr

def atr(df: pd.DataFrame, window: int = 14) -> pd.Series:
    tr = true_range(df)
    return tr.rolling(window=window, min_periods=1).mean()

def calculate_targets(df1h: pd.DataFrame, entry: float, direction: str) -> Dict[str, float]:
    """
    Calculate 3 targets and a suggested stoploss using ATR (1h timeframe recommended).
    T1 = entry +/- 1*ATR
    T2 = entry +/- 2*ATR
    T3 = entry +/- 3*ATR
    SL  = recent swing beyond ATR*0.8
    """
    out = {"T1": None, "T2": None, "T3": None, "SL": None}
    if df1h is None or len(df1h) < 5:
        return out
    a = atr(df1h, window=14).iloc[-1] or 0.0
    a = float(a)
    if a <= 0:
        return out

    if direction.upper() == "LONG":
        out["T1"] = round(entry + 1.0 * a, 6)
        out["T2"] = round(entry + 2.0 * a, 6)
        out["T3"] = round(entry + 3.0 * a, 6)
        # SL: below recent low - 0.8*ATR
        recent_low = float(df1h["low"].iloc[-5:].min())
        out["SL"] = round(recent_low - 0.8 * a, 6)
    else:
        out["T1"] = round(entry - 1.0 * a, 6)
        out["T2"] = round(entry - 2.0 * a, 6)
        out["T3"] = round(entry - 3.0 * a, 6)
        recent_high = float(df1h["high"].iloc[-5:].max())
        out["SL"] = round(recent_high + 0.8 * a, 6)

    return out
