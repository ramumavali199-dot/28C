import os

# Load from environment variables
DERIBIT_WS_URL = os.getenv("DERIBIT_WS_URL", "wss://www.deribit.com/ws/api/v2")
DERIBIT_REST_URL = os.getenv("DERIBIT_REST_URL", "https://www.deribit.com/api/v2")

BINANCE_REST_URL = os.getenv("BINANCE_REST_URL", "https://api.binance.com")

CRYPTOPANIC_API_KEY = os.getenv("CRYPTOPANIC_API_KEY", "")
FRED_API_KEY = os.getenv("FRED_API_KEY", "")

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")  # single chat/channel to push alerts

# OpenAI / GPT-5
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5")  # override if needed

# Coins config
MAJOR_COINS = ["BTC", "ETH", "SOL", "XRP", "MATIC"]
ALT_COINS = ["DOGE", "AVAX", "SHIB", "LINK", "USDT"]

# Scanning settings
SCAN_INTERVAL_MIN = int(os.getenv("SCAN_INTERVAL_MIN", "15"))
MIN_SIGNAL_CONFIDENCE = float(os.getenv("MIN_SIGNAL_CONFIDENCE", "0.65"))
MIN_VOLUME_USD = float(os.getenv("MIN_VOLUME_USD", "500000"))  # filter illiquid moves

# Prompt cost control
ENABLE_GPT_FOR_CANDIDATES_ONLY = True
MAX_GPT_CALLS_PER_SCAN = int(os.getenv("MAX_GPT_CALLS_PER_SCAN", "5"))
