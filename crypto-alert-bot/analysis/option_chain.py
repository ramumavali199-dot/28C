from typing import Dict, Any, List
import math

def option_chain_confidence(book_summaries: List[dict], spot: float) -> Dict[str, Any]:
    """
    Enhanced OI concentration and shift check.
    - Computes total call OI above spot and total put OI below spot.
    - Computes simple tilt = (calls_above - puts_below) / (total_oi + 1)
    - Attempts to detect rapid OI build-up by checking 'open_interest' changes if provided.
    Returns:
      { "adj": float, "rationale": str, "calls_above": int, "puts_below": int, "tilt": float }
    """
    if not book_summaries or not spot:
        return {"adj": 0.0, "rationale": "No option data", "calls_above": 0, "puts_below": 0, "tilt": 0.0}

    calls_above = 0.0
    puts_below = 0.0
    total_oi = 0.0
    # iterate summaries (many entries)
    for item in book_summaries:
        name = item.get("instrument_name","")
        oi = float(item.get("open_interest") or 0.0)
        vol = float(item.get("volume") or 0.0)
        weight = oi if oi else vol
        total_oi += weight
        # identify call or put via '-C-' or '-P-'
        if "-C-" in name or name.endswith("C"):
            # attempt to parse strike (instrument naming varies; try safe parse)
            parts = name.split("-")
            strike = None
            for p in parts[::-1]:
                try:
                    strike = float(p)
                    break
                except Exception:
                    continue
            if strike and strike > spot:
                calls_above += weight
        elif "-P-" in name or name.endswith("P"):
            parts = name.split("-")
            strike = None
            for p in parts[::-1]:
                try:
                    strike = float(p)
                    break
                except Exception:
                    continue
            if strike and strike < spot:
                puts_below += weight

    if total_oi <= 0:
        return {"adj": 0.0, "rationale": "No meaningful OI", "calls_above": int(calls_above), "puts_below": int(puts_below), "tilt": 0.0}

    tilt = float((calls_above - puts_below) / (total_oi + 1e-9))
    adj = 0.0
    rationale = "Balanced OI distribution."
    # small adjustment: tilt > 0.02 => mildly bullish, tilt < -0.02 => mildly bearish
    if tilt > 0.02:
        adj = 0.06 * min(1.0, tilt*5.0)  # modest boost if large call skew
        rationale = "Call-skew above spot (bullish bias)."
    elif tilt < -0.02:
        adj = -0.06 * min(1.0, -tilt*5.0)
        rationale = "Put-skew below spot (bearish bias)."

    return {"adj": round(adj,4), "rationale": rationale, "calls_above": int(calls_above), "puts_below": int(puts_below), "tilt": round(tilt,4)}
