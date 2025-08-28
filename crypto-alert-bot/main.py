import time
import math
import pandas as pd
from typing import List, Dict, Any
from config import MAJOR_COINS, ALT_COINS, SCAN_INTERVAL_MIN, MIN_SIGNAL_CONFIDENCE, MIN_VOLUME_USD, MAX_GPT_CALLS_PER_SCAN
from data_sources.binance_api import klines, recent_24h
from data_sources.deribit_ws import DeribitWS

from data_sources.news_sentiment import combined_sentiment, fred_macro_risk
from analysis.option_chain import option_chain_confidence
from analysis.targets import calculate_targets

from analysis.patterns import detect_signal
from analysis.option_chain import option_chain_confidence
from analysis.filters import apply_noise_filters
from ai.gpt_assist import refine_with_gpt
from alerts.telegram_bot import send_alert, format_signal_message

def binance_df(symbol: str, interval: str) -> pd.DataFrame:
    raw = klines(symbol, interval=interval, limit=200)
    cols = ["open_time","open","high","low","close","volume","close_time","qav","trades","taker_base","taker_quote","ignore"]
    df = pd.DataFrame(raw, columns=cols)
    df[["open","high","low","close","volume"]] = df[["open","high","low","close","volume"]].astype(float)
    return df[["open","high","low","close","volume"]]

def scan_once():
    coins = list(dict.fromkeys(MAJOR_COINS + ALT_COINS))  # dedupe
    sentiment = combined_sentiment(coins)
    macro = fred_macro_risk()

    candidates: List[Dict[str, Any]] = []

    for coin in coins:
        symbol = f"{coin}USDT"
        try:
            df15 = binance_df(symbol, "15m")
            df1h = binance_df(symbol, "1h")
        except Exception as e:
            continue

        # 24h volume filter (USD)
        stats = recent_24h(symbol)
        try:
            vol_quote = float(stats.get("quoteVolume", 0.0))
        except Exception:
            vol_quote = 0.0
        if vol_quote < MIN_VOLUME_USD:
            continue

        sig = detect_signal(df15, df1h)
        if not sig:
            continue

        sig["symbol"] = coin
        # Option chain assist for subset using Deribit
        # Pre-calculate multi-targets using ATR (helps GPT and gives quick reference)
            try:
                with_deribit = False
                import asyncio
                async def fetch_opts():
                    async with DeribitWS() as d:
                        # book summaries
                        bs = await d.get_book_summary_by_currency(coin, kind="option")
                        # try spot via perpetual ticker as proxy
                        ticker = await d.get_ticker(f"{coin}-PERPETUAL")
                        spot = float(ticker.get("last_price", 0.0) or ticker.get("index_price", 0.0) or 0.0)
                        return bs, spot
                bs, spot = asyncio.get_event_loop().run_until_complete(fetch_opts())
                oc = option_chain_confidence(bs, spot)
                sig["confidence"] = float(min(0.99, max(0.0, sig["confidence"] + oc.get("adj", 0.0))))
                sig["option_rationale"] = oc.get("rationale")
                sig["option_calls_above"] = oc.get("calls_above")
                sig["option_puts_below"] = oc.get("puts_below")
                sig["option_tilt"] = oc.get("tilt")
                # pre-calc targets using 1h df and last close as entry (GPT will refine)
                try:
                    last_close = float(df15['close'].iloc[-1])
                    t = calculate_targets(df1h, last_close, sig.get('direction','LONG'))
                    sig['pre_targets'] = t
                except Exception:
                    sig['pre_targets'] = {}
                with_deribit = True
            except Exception:
                pass

        # sentiment + macro
        s_score = float(sentiment.get(coin, 0.0))
        sig["sentiment"] = s_score
        sig = apply_noise_filters(sig, s_score, macro, MIN_SIGNAL_CONFIDENCE)
        if not sig:
            continue

        candidates.append(sig)

    # Budgeted GPT refinement
    candidates.sort(key=lambda x: x["confidence"], reverse=True)
    refined = []
    for i, c in enumerate(candidates[:MAX_GPT_CALLS_PER_SCAN]):
        refined.append(refine_with_gpt(c))
    refined += candidates[MAX_GPT_CALLS_PER_SCAN:]

    # Send alerts
    for sig in refined:
        msg = format_signal_message(sig)
        send_alert(msg)

def main_loop():
    print("Crypto Alert Bot started. Scanning...")
    while True:
        try:
            scan_once()
        except Exception as e:
            print("Scan error:", e)
        time.sleep(SCAN_INTERVAL_MIN * 60)

if __name__ == "__main__":
    main_loop()
