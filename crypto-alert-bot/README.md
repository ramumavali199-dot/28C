# Crypto Alert Bot (Deribit + Binance + GPT + Telegram)

A deploy-ready bot that scans multiple crypto coins every 15 minutes, confirms on 1h timeframe, enriches with Deribit options chain and news sentiment, asks GPT for Entry/SL/Targets, and sends alerts to Telegram.

## Features
- Deribit public WebSocket/REST for options & spot proxy (BTC/ETH/SOL).
- Binance public REST for prices/klines (all coins).
- CryptoPanic sentiment + (placeholder) FRED macro score.
- Multi-timeframe pattern detection (15m cross, 1h confirm).
- Noise filters + 65% min confidence.
- Cost control: only high-probability signals go to GPT.
- Telegram alerts in Markdown.

## Coins
Major: BTC, ETH, SOL, XRP, MATIC  
Alts: DOGE, AVAX, SHIB, LINK, USDT

> Note: Deribit options currently reliable for BTC/ETH, SOL. If a coin lacks Deribit options, the bot skips option assist gracefully.

## Quick Start (Local)
1. Python 3.10+
2. `pip install -r requirements.txt`
3. Create `.env` (see below) and export it: `export $(grep -v '^#' .env | xargs)`
4. `python main.py`

## Railway Deploy
- Add a new project from your GitHub repo.
- Set **Environment Variables** from `.env` table below.
- Start command: `python main.py` (or add `Procfile: worker: python main.py`).

### Procfile (optional)
```
worker: python main.py
```

## Environment Variables (`.env` example)
```
# URLs
DERIBIT_WS_URL=wss://www.deribit.com/ws/api/v2
DERIBIT_REST_URL=https://www.deribit.com/api/v2
BINANCE_REST_URL=https://api.binance.com

# API Keys
OPENAI_API_KEY=sk-xxxx
OPENAI_MODEL=gpt-5
CRYPTOPANIC_API_KEY=your_cryptopanic_key
FRED_API_KEY=your_fred_key

# Telegram
TELEGRAM_BOT_TOKEN=123456:ABC-xyz
TELEGRAM_CHAT_ID=-1001234567890

# Scanning
SCAN_INTERVAL_MIN=15
MIN_SIGNAL_CONFIDENCE=0.65
MIN_VOLUME_USD=500000
MAX_GPT_CALLS_PER_SCAN=5
```

## Notes
- GPT calls are limited per scan to control billing.
- If `OPENAI_API_KEY` is missing, bot will still work, skipping GPT refinement.
- For Deribit options assist, only BTC/ETH/SOL are queried; others skip silently.

## Folder Structure
```
crypto-alert-bot/
  main.py
  config.py
  data_sources/
  analysis/
  ai/
  alerts/
```

## Disclaimer
For educational use only. Not financial advice.
