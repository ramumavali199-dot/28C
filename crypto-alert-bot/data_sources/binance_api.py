import requests
from typing import List, Dict, Any, Optional
from config import BINANCE_REST_URL

def klines(symbol: str, interval: str = "15m", limit: int = 200) -> List[List[Any]]:
    """
    Fetch klines from Binance. symbol example: 'BTCUSDT'
    """
    url = f"{BINANCE_REST_URL}/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

def ticker_price(symbol: str) -> Optional[float]:
    try:
        url = f"{BINANCE_REST_URL}/api/v3/ticker/price"
        r = requests.get(url, params={"symbol": symbol}, timeout=10)
        r.raise_for_status()
        return float(r.json()["price"])
    except Exception:
        return None

def recent_24h(symbol: str) -> Dict[str, Any]:
    try:
        url = f"{BINANCE_REST_URL}/api/v3/ticker/24hr"
        r = requests.get(url, params={"symbol": symbol}, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception:
        return {}
