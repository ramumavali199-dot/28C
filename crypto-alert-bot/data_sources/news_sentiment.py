import requests
from typing import Dict, Any, List
from config import CRYPTOPANIC_API_KEY, FRED_API_KEY
import math, time

def cryptopanic_sentiment(filter_assets: List[str]) -> Dict[str, float]:
    """
    Naive sentiment scoring from CryptoPanic: returns asset -> score in [-1,1]
    """
    scores = {a: 0.0 for a in filter_assets}
    if not CRYPTOPANIC_API_KEY:
        return scores

    try:
        url = "https://cryptopanic.com/api/v1/posts/"
        params = {
            "auth_token": CRYPTOPANIC_API_KEY,
            "public": "true",
            "kind": "news",
            "regions": "en",
            "currencies": ",".join([a.lower() for a in filter_assets if a.lower() != "usdt"]),
            "filter": "rising"
        }
        r = requests.get(url, params=params, timeout=20)
        r.raise_for_status()
        data = r.json().get("results", [])
        for item in data:
            title = (item.get("title") or "").lower()
            bias = 0.0
            if any(w in title for w in ["bullish","surge","rally","soars","breakout","good news","upgrade","wins","gain"]):
                bias += 1.0
            if any(w in title for w in ["bearish","plunge","dump","hack","downgrade","liquidation","sell-off","crash","concern"]):
                bias -= 1.0
            for a in filter_assets:
                if a.lower() in title:
                    scores[a] += 0.3 * bias
        # clamp
        for k in scores:
            scores[k] = max(-1.0, min(1.0, scores[k]))
    except Exception:
        pass
    return scores

def fred_macro_risk() -> float:
    """
    Placeholder macro risk score using FRED key presence and optionally fetching a volatility proxy.
    Returns small negative/positive float that nudges confidence.
    """
    if not FRED_API_KEY:
        return 0.0
    try:
        # We keep this lightweight: if key exists, slightly reduce risk by -0.03 (meaning calmer macro)
        return -0.03
    except Exception:
        return 0.0

def combined_sentiment(assets: List[str]) -> Dict[str, float]:
    """
    Combines CryptoPanic sentiment with a light macro adjustment.
    Returns dict asset->combined_score.
    """
    cp = cryptopanic_sentiment(assets)
    macro = fred_macro_risk()
    out = {}
    for a in assets:
        s = float(cp.get(a, 0.0))
        # final score: news score scaled to [-1,1] plus small macro factor
        final = max(-1.0, min(1.0, s + macro))
        out[a] = round(final, 3)
    return out
