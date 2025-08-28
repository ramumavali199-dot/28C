import asyncio
import json
import websockets
from typing import Dict, Any, List, Optional
from config import DERIBIT_WS_URL

class DeribitWS:
    """
    Lightweight Deribit WebSocket client for public data (no auth).
    Subscribes to instruments' ticker/orderbook if needed.
    """
    def __init__(self, url: str = DERIBIT_WS_URL):
        self.url = url
        self.ws = None
        self._id = 0

    async def _rpc(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        self._id += 1
        payload = {"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}
        await self.ws.send(json.dumps(payload))
        while True:
            msg = json.loads(await self.ws.recv())
            if msg.get("id") == self._id:
                return msg

    async def __aenter__(self):
        self.ws = await websockets.connect(self.url, ping_interval=20, ping_timeout=20)
        return self

    async def __aexit__(self, exc_type, exc, tb):
        try:
            await self.ws.close()
        except Exception:
            pass

    async def get_book_summary_by_currency(self, currency: str, kind: str = "option") -> List[Dict[str, Any]]:
        """
        Returns a lightweight summary for all option instruments in a currency (e.g., BTC, ETH, SOL).
        Not all currencies exist; gracefully returns empty on error.
        """
        try:
            res = await self._rpc("public/get_book_summary_by_currency", {"currency": currency, "kind": kind})
            return res.get("result", []) or []
        except Exception:
            return []

    async def get_ticker(self, instrument_name: str) -> Dict[str, Any]:
        try:
            res = await self._rpc("public/ticker", {"instrument_name": instrument_name})
            return res.get("result", {}) or {}
        except Exception:
            return {}
